from __future__ import annotations
from pathlib import Path
from .engine import gate
from .state import ContractError,load,locked,save
STATES=('SELECTED','SPECIFYING','SPEC_REVIEW','SPEC_APPROVED','DESIGNING','DESIGN_REVIEW','DESIGN_APPROVED','TEST_PLANNED','TASKS_READY','IMPLEMENTING','VERIFYING','ACCEPTED','BLOCKED')
NEXT={'SELECTED':{'SPECIFYING','BLOCKED'},'SPECIFYING':{'SPEC_REVIEW','BLOCKED'},'SPEC_REVIEW':{'SPEC_APPROVED','SPECIFYING','BLOCKED'},'SPEC_APPROVED':{'DESIGNING','BLOCKED'},'DESIGNING':{'DESIGN_REVIEW','BLOCKED'},'DESIGN_REVIEW':{'DESIGN_APPROVED','DESIGNING','BLOCKED'},'DESIGN_APPROVED':{'TEST_PLANNED','BLOCKED'},'TEST_PLANNED':{'TASKS_READY','BLOCKED'},'TASKS_READY':{'IMPLEMENTING','BLOCKED'},'IMPLEMENTING':{'VERIFYING','BLOCKED'},'VERIFYING':{'ACCEPTED','IMPLEMENTING','BLOCKED'},'ACCEPTED':{'BLOCKED'},'BLOCKED':{'SPECIFYING'}}
APPROVAL_STATES={'SPEC_APPROVED','DESIGN_APPROVED'}
def transition(root:Path,target:str,next_state:str,actor:str='',rationale:str='')->dict:
    with locked(root):
        db=load(root)
        if target not in db['tasks']:raise ContractError('Unknown work item')
        item=db['tasks'][target];old=item['state']
        if next_state not in NEXT.get(old,set()):raise ContractError(f'Illegal transition: {old} -> {next_state}')
        if next_state in APPROVAL_STATES and (not actor or not rationale):raise ContractError('Approval needs named actor and rationale')
        if next_state in APPROVAL_STATES:
            stage='spec' if next_state=='SPEC_APPROVED' else 'design'
            ap=db.get('approvals',{}).get(target,{}).get(stage)
            if not ap: raise ContractError('Missing recorded '+stage+' review')
            from .state import digest,within
            for rel,sha in ap.get('source_snapshot',{}).items():
                if not within(root,rel).is_file() or digest(within(root,rel).read_bytes())!=sha: raise ContractError('Stale '+stage+' review')
        if next_state=='ACCEPTED':
            # Acceptance uses the existing evidence gate, never LLM statements.
            decision=gate(root,target)
            if decision['status']!='PASS':raise ContractError('Gate blocked: '+', '.join(decision['problems']))
            item['accepted']=True
        if next_state=='BLOCKED':item['accepted']=False
        item['state']=next_state
        db.setdefault('history',[]).append({'target':target,'from':old,'to':next_state,'actor':actor or 'unspecified','rationale':rationale})
        save(root,db)
        return {'target':target,'from':old,'to':next_state,'status':'OK'}
