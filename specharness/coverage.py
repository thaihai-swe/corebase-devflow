"""Advisory requirement and execution coverage."""
from __future__ import annotations

import re

from .check_inputs import stale_reason
from .state import ContractError, digest, load, locked, save, within
from .text_sections import headings

KINDS={'requirement','acceptance_criterion','implementation_task','test_case'}


def register(root,identifier,kind,work_item,source,anchor,check=''):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{1,100}',identifier) or kind not in KINDS:
        raise ContractError('Invalid trace identifier or kind')
    if not anchor or not isinstance(anchor,str):raise ContractError('Source anchor required')
    path=within(root,source)
    if not path.is_file():raise ContractError('Trace source is missing')
    text=path.read_text(encoding='utf-8')
    if anchor not in {title for line,depth,title in headings(text)}:raise ContractError('Trace anchor must name an existing Markdown heading')
    with locked(root):
        db=load(root)
        if work_item not in db['tasks']:raise ContractError('Unknown work item')
        if identifier in db['tasks'] or identifier in db.get('artifacts',{}):raise ContractError('Trace identifier collides with another record')
        if check:
            task=db['tasks'][work_item]
            checks=task['checks']+['provider:'+c['provider']+':'+c['action'] for c in task.get('provider_checks',[])]
            if kind!='test_case' or check not in checks:raise ContractError('Test case must reference a declared check')
        record={'id':identifier,'kind':kind,'work_item':work_item,'source':source,'anchor':anchor,
                'sha256':digest(path.read_bytes()),'check':check}
        previous=db.get('traces',{}).get(identifier)
        if previous and any(previous[field]!=record[field] for field in ('kind','work_item','source','anchor')):
            raise ContractError('Trace identity cannot be reassigned')
        db.setdefault('traces',{})[identifier]={**(previous or {}),**record}
        save(root,db)
    return record


def report(root,work_item):
    db=load(root)
    if work_item not in db['tasks']:raise ContractError('Unknown work item')
    traces={key:value for key,value in db.get('traces',{}).items() if value['work_item']==work_item}
    findings=[];rows=[]
    def finding(identifier,code,message):
        findings.append({'id':identifier,'code':code,'message':message})
    def downstream(identifier,kind):
        reached=set();todo=[identifier]
        while todo:
            node=todo.pop()
            for edge in db.get('links',[]):
                if edge['parent']==node and edge['child'] not in reached:
                    reached.add(edge['child']);todo.append(edge['child'])
        return [key for key in sorted(reached) if key in traces and traces[key]['kind']==kind]
    if not traces:finding(work_item,'NO_TRACE_RECORDS','No requirements or acceptance criteria are registered')
    elif not any(r['kind']=='requirement' for r in traces.values()):
        finding(work_item,'NO_REQUIREMENTS','No requirements are registered')
    for identifier,record in sorted(traces.items()):
        file=within(root,record['source'])
        fresh=file.is_file() and digest(file.read_bytes())==record['sha256']
        if not fresh:finding(identifier,'STALE_DEFINITION','Source definition changed or is missing')
        if record['kind']=='requirement' and not downstream(identifier,'acceptance_criterion'):
            finding(identifier,'MISSING_CRITERIA','Requirement has no linked acceptance criteria')
        if record['kind']=='acceptance_criterion':
            if not any(identifier in downstream(key,'acceptance_criterion') for key,r in traces.items() if r['kind']=='requirement'):
                finding(identifier,'ORPHAN_CRITERION','Acceptance criterion has no linked requirement')
            tasks=downstream(identifier,'implementation_task');tests=downstream(identifier,'test_case')
            if not tasks:finding(identifier,'MISSING_IMPLEMENTATION','No linked implementation task')
            if not tests:finding(identifier,'MISSING_TESTS','No linked test case')
            rows.append({'id':identifier,'implementation_tasks':tasks,'test_cases':tests,'fresh':fresh})
        if record['kind']=='test_case':
            if not any(identifier in downstream(key,'test_case') for key,r in traces.items() if r['kind']=='acceptance_criterion'):
                finding(identifier,'ORPHAN_TEST','Test case has no linked acceptance criterion')
            evidence=db['evidence'].get(work_item,{}).get(record.get('check'))
            if not evidence or evidence.get('status')!='PASS' or not evidence.get('verified'):
                finding(identifier,'MISSING_EVIDENCE','No current passing execution evidence')
            else:
                reason=stale_reason(root,db,work_item,record['check'],evidence)
                if reason:finding(identifier,'STALE_EVIDENCE',reason)
        if record['kind']=='implementation_task' and not any(identifier in downstream(key,'implementation_task') for key,r in traces.items() if r['kind']=='acceptance_criterion'):
            finding(identifier,'ORPHAN_IMPLEMENTATION','Implementation task has no linked acceptance criterion')
    lines=['# Coverage: '+work_item,'','Advisory only. Coverage does not change acceptance.','']
    lines.extend('- '+f['id']+': '+f['message'] for f in findings)
    if not findings:lines.append('No gaps found in the registered trace records.')
    return {'status':'OK','advisory':True,'work_item':work_item,'criteria':rows,'findings':findings,'text':'\n'.join(lines)}
