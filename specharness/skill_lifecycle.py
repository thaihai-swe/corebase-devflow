"""Skill input, output, and handoff contracts. The host executes the skill."""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from .state import ContractError, digest, load, locked, save, within


def begin(root:Path,skill:str,target:str,actor:str='developer',*,conversation=None,reset=False,
          budget_chars=20000,budget_unit='bytes',intent='',profile='standard')->dict:
    from .context_engine import assemble
    from .policy import DELIVERY, strict, evidence_snapshot
    from .routes import contract
    from .session import prepare
    from .workflow import apply_transition
    route=contract(skill)
    with locked(root):
        db=load(root)
        if target not in db.get('tasks',{}) and target not in db.get('artifacts',{}):
            raise ContractError('Unknown work item / artifact')
        task=db.get('tasks',{}).get(target,{})
        strict_task=strict(task)
        context=None
        if strict_task:
            if profile=='lightweight':raise ContractError('Strict tasks require all six delivery stages')
            if profile not in {'standard','comprehensive'}:raise ContractError('Unknown profile')
            context=assemble(root,target,skill,budget_chars,budget_unit=budget_unit,intent=intent)
            if context['status']!='READY':raise ContractError('Skill inputs blocked: '+'; '.join(context['missing_required']+context['stale_required']))
            if route['name'] in DELIVERY:
                if any(r['target']==target and r['status']=='STARTED' and r['skill'].removeprefix('devflow-') in DELIVERY for r in db.get('skill_invocations',[])):
                    raise ContractError('Delivery skill already active for this work item')
                if task['state'] not in route['start']:raise ContractError('Skill cannot start in state: '+task['state'])
                index=DELIVERY.index(route['name'])
                if any(stage not in task.get('completed_stages',[]) for stage in DELIVERY[:index]):
                    raise ContractError('Earlier delivery stages are incomplete')
                task['completed_stages']=[stage for stage in task.get('completed_stages',[]) if stage in DELIVERY[:index]]
                task['stage_snapshots']={stage:snapshot for stage,snapshot in task.get('stage_snapshots',{}).items() if stage in DELIVERY[:index]}
                if task['state']!=route['entry']:apply_transition(root,db,target,route['entry'],actor,'Skill entry')
        records=db.setdefault('skill_invocations',[])
        invocation='INV-'+str(len(records)+1).zfill(5)
        item={'id':invocation,'target':target,'skill':skill,'status':'STARTED','actor':actor,'started_at':datetime.now(timezone.utc).isoformat()}
        if context is not None:
            item['input_snapshot']={s['path']:s['sha256'] for s in context['sources'] if s['required']}
            item['source_declarations']={rel:meta['sha256'] for rel,meta in db['sources'].items()
                                         if target in meta.get('required_for',[]) or '*' in meta.get('required_for',[])}
            if route['name']=='quality-verify':item['evidence_snapshot']=evidence_snapshot(db,target)
        records.append(item)
        result=dict(item)
        if context is not None:
            result['context']=prepare(context,db,conversation,reset)
            result['next_action']='Produce and register '+', '.join(route['outputs']) if route['outputs'] else 'Follow the skill procedure'
            if route['name']=='quality-verify':
                result['evidence_summary']=[{'check':check,'run_id':ev.get('run_id'),'status':ev.get('status'),'verified':ev.get('verified',False)}
                                            for check,ev in sorted(db['evidence'].get(target,{}).items())]
        save(root,db)
    return result


def finish(root:Path,invocation:str,status:str,artifacts:list[str]|None=None,notes:str='',handoff:str='')->dict:
    from .policy import DELIVERY, strict, evidence_snapshot
    from .routes import contract, HEADINGS, prerequisites
    from .text_sections import headings
    from .workflow import apply_transition
    if status not in {'DRAFT','READY','BLOCKED','FAILED'}:raise ContractError('Unsupported invocation outcome')
    with locked(root):
        db=load(root);items=[r for r in db.get('skill_invocations',[]) if r['id']==invocation]
        if not items:raise ContractError('Unknown invocation')
        item=items[0]
        if item['status']!='STARTED':raise ContractError('Invocation already closed')
        route=contract(item['skill']);target=item['target'];task=db.get('tasks',{}).get(target,{})
        for identifier in artifacts or []:
            if identifier not in db.get('artifacts',{}):raise ContractError('Unregistered output artifact: '+identifier)
        if strict(task) and status=='READY':
            if handoff and handoff not in route['handoffs']:raise ContractError('Undeclared skill handoff')
            for relative,sha in item.get('input_snapshot',{}).items():
                file=within(root,relative)
                if not file.is_file() or digest(file.read_bytes())!=sha:raise ContractError('Skill input changed during execution: '+relative)
            declarations={rel:meta['sha256'] for rel,meta in db['sources'].items()
                          if target in meta.get('required_for',[]) or '*' in meta.get('required_for',[])}
            if declarations!=item.get('source_declarations',{}):raise ContractError('Skill source declarations changed during execution')
            if route['name']=='quality-verify' and item.get('evidence_snapshot')!=evidence_snapshot(db,target):
                raise ContractError('Verification evidence changed during review; start a new invocation')
            problems=prerequisites(root,db,target,route)
            if problems:raise ContractError('Skill inputs changed: '+'; '.join(problems))
            outputs=[db['artifacts'][a] for a in artifacts or []]
            for output in outputs:
                if output.get('owner')!=item['skill'] or output.get('work_item',output.get('parent'))!=target:
                    raise ContractError('Output ownership does not match the invocation')
                if output['type'] not in route['outputs']:raise ContractError('Undeclared output artifact type')
            for kind in route['outputs']:
                matching=[r for r in outputs if r['type']==kind]
                if len(matching)!=1:raise ContractError('Expected one output artifact: '+kind)
                record=matching[0];file=within(root,record['path'])
                if not file.is_file():raise ContractError('Missing output file: '+record['path'])
                text=file.read_text(encoding='utf-8');titles={row[2] for row in headings(text)}
                if not text.strip() or any(title not in titles for title in HEADINGS.get(kind,())):
                    raise ContractError('Output is missing required sections: '+kind)
                sha=digest(file.read_bytes())
                if record.get('status')!='APPROVED' or record.get('sha256')!=sha:record['status']='DRAFT'
                record['sha256']=sha
            if route['name'] in DELIVERY:
                if task['state']!=route['entry']:raise ContractError('Workflow state changed during skill execution')
                completed=task.setdefault('completed_stages',[])
                if route['name'] not in completed:completed.append(route['name'])
                task.setdefault('stage_snapshots',{})[route['name']]={'inputs':item['input_snapshot'],
                    'source_declarations':item['source_declarations'],'outputs':{r['id']:r['sha256'] for r in outputs}}
                if route['name']=='quality-verify':task['stage_snapshots'][route['name']]['evidence']=item['evidence_snapshot']
                if task['state']!=route['exit']:apply_transition(root,db,target,route['exit'],item['actor'],'Skill output ready')
        item.update(status=status,artifacts=artifacts or [],notes=notes,handoff=handoff,finished_at=datetime.now(timezone.utc).isoformat())
        save(root,db)
    result=dict(item)
    if item['skill']=='devflow-quality-verify' and task:
        from .coverage import report
        result['coverage']=report(root,item['target'])
    return result
