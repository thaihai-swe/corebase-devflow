from __future__ import annotations
from pathlib import Path
from .engine import evaluate_gate
from .state import ContractError,load,locked,save
STATES=('SELECTED','SPECIFYING','SPEC_REVIEW','SPEC_APPROVED','DESIGNING','DESIGN_REVIEW','DESIGN_APPROVED','TEST_PLANNED','TASKS_READY','IMPLEMENTING','VERIFYING','ACCEPTED','BLOCKED')
NEXT={'SELECTED':{'SPECIFYING','BLOCKED'},'SPECIFYING':{'SPEC_REVIEW','BLOCKED'},'SPEC_REVIEW':{'SPEC_APPROVED','SPECIFYING','BLOCKED'},'SPEC_APPROVED':{'DESIGNING','BLOCKED'},'DESIGNING':{'DESIGN_REVIEW','BLOCKED'},'DESIGN_REVIEW':{'DESIGN_APPROVED','DESIGNING','BLOCKED'},'DESIGN_APPROVED':{'TEST_PLANNED','BLOCKED'},'TEST_PLANNED':{'TASKS_READY','BLOCKED'},'TASKS_READY':{'IMPLEMENTING','BLOCKED'},'IMPLEMENTING':{'VERIFYING','BLOCKED'},'VERIFYING':{'ACCEPTED','IMPLEMENTING','BLOCKED'},'ACCEPTED':{'BLOCKED'},'BLOCKED':{'SPECIFYING'}}
APPROVAL_STATES={'SPEC_APPROVED','DESIGN_APPROVED'}
def transition(root:Path,target:str,next_state:str,actor:str='',rationale:str='')->dict:
    with locked(root):
        db=load(root)
        result=apply_transition(root,db,target,next_state,actor,rationale)
        save(root,db)
        return result


def apply_transition(root,db,target,next_state,actor='',rationale=''):
    from .policy import strict, review_problems, DELIVERY
    if target not in db['tasks']:raise ContractError('Unknown work item')
    item=db['tasks'][target];old=item['state']
    if next_state not in NEXT.get(old,set()):raise ContractError(f'Illegal transition: {old} -> {next_state}')
    if strict(item):
        required={'SPEC_REVIEW':DELIVERY[0],'DESIGN_REVIEW':DELIVERY[1],'TEST_PLANNED':DELIVERY[2],
                  'TASKS_READY':DELIVERY[3],'VERIFYING':DELIVERY[4]}.get(next_state)
        if required and required not in item.get('completed_stages',[]):raise ContractError('Complete skill before transition: '+required)
    if next_state in APPROVAL_STATES:
        if not actor or not rationale:raise ContractError('Approval needs named actor and rationale')
        problems=review_problems(root,db,target,'spec' if next_state=='SPEC_APPROVED' else 'design')
        if problems:raise ContractError('; '.join(problems))
    if next_state=='ACCEPTED':
        decision=evaluate_gate(root,db,target)
        if decision['status']!='PASS':raise ContractError('Gate blocked: '+', '.join(decision['problems']))
        item['accepted']=True
    if next_state=='BLOCKED':item['accepted']=False
    item['state']=next_state
    db.setdefault('history',[]).append({'target':target,'from':old,'to':next_state,'actor':actor or 'unspecified','rationale':rationale})
    return {'target':target,'from':old,'to':next_state,'status':'OK'}
