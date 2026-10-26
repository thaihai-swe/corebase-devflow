from pathlib import Path
import json, time
from .engine import init,add_task,add_source,run_check,gate,link,invalidate
from .context_engine import assemble

def smoke(root:Path,python_executable:str)->dict:
    root.mkdir(parents=True,exist_ok=True)
    init(root)
    path=root/'requirements.md';path.write_text('M04-S01: Tool registration requires unique IDs and authorization.\n')
    add_task(root,'M04-S01',checks=['unit'])
    add_source(root,'requirements.md','authoritative_project',['M04-S01'])
    context=assemble(root,'M04-S01','devflow-engineering-specify')
    run=run_check(root,'M04-S01','unit',[python_executable,'-c','assert 1+1==2'])
    before=gate(root,'M04-S01')
    link(root,'REQ-001','M04-S01');impact=invalidate(root,'REQ-001')
    after=gate(root,'M04-S01')
    return {'context':context['status'],'test':run['status'],'before_invalidation':before['status'],'affected':impact['affected'],'after_invalidation':after['status']}
