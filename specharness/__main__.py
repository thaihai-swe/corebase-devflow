import argparse,json,sys
from pathlib import Path
from .engine import init, add_source, add_task, context, evidence, gate, accept, demo, link, invalidate, acknowledge_change, run_check, ContractError

def main():
    p=argparse.ArgumentParser(description='CoreBase SpecHarness local reference engine')
    sub=p.add_subparsers(dest='action',required=True)
    for name in ['init','source','task','context','evidence','gate','accept','demo','link','invalidate','acknowledge','run-check','skills','compile','transition','remember','recall','benchmark','approve','audit','delta','migration-scan','host-plan','require-reviews']:
        q=sub.add_parser(name);q.add_argument('--root',default='.')
        if name=='source':
            q.add_argument('--path',required=True);q.add_argument('--trust',required=True);q.add_argument('--required-for',action='append',default=[])
        if name=='task':
            q.add_argument('--id',required=True);q.add_argument('--scope',default='step');q.add_argument('--prerequisite',action='append',default=[]);q.add_argument('--check',action='append',default=[])
        if name=='context':
            q.add_argument('--task',required=True);q.add_argument('--skill',required=True);q.add_argument('--budget',type=int,default=15000)
        if name=='evidence':
            q.add_argument('--id',required=True);q.add_argument('--check',required=True);q.add_argument('--status',required=True);q.add_argument('--command',default='');q.add_argument('--exit-code',type=int);q.add_argument('--revision',default='')
        if name=='link':
            q.add_argument('--parent',required=True);q.add_argument('--child',required=True);q.add_argument('--kind',default='depends_on')
        if name=='invalidate': q.add_argument('--source',required=True)
        if name=='acknowledge': q.add_argument('--id',required=True)
        if name=='run-check':
            q.add_argument('--id',required=True);q.add_argument('--check',required=True);q.add_argument('--timeout',type=int,default=60);q.add_argument('argv',nargs=argparse.REMAINDER)
        if name=='compile':
            q.add_argument('--task',required=True);q.add_argument('--skill',required=True);q.add_argument('--budget',type=int,default=20000)
        if name=='transition':
            q.add_argument('--id',required=True);q.add_argument('--to',required=True);q.add_argument('--actor',default='');q.add_argument('--rationale',default='')
        if name=='remember':
            q.add_argument('--key',required=True);q.add_argument('--source',required=True);q.add_argument('--finding',required=True);q.add_argument('--actor',required=True)
        if name=='recall':q.add_argument('--key',required=True)
        if name=='approve':
            q.add_argument('--id',required=True);q.add_argument('--stage',required=True);q.add_argument('--actor',required=True);q.add_argument('--role',required=True);q.add_argument('--rationale',required=True)
        if name=='delta':
            q.add_argument('--task',required=True);q.add_argument('--skill',required=True);q.add_argument('--budget',type=int,default=20000)
        if name=='host-plan':q.add_argument('--host',required=True)
        if name=='require-reviews':q.add_argument('--id',required=True);q.add_argument('--stage',action='append',required=True)
        if name in ['gate','accept']: q.add_argument('--id',required=True);q.add_argument('--scope',default='step')
    a=p.parse_args();r=Path(a.root)
    try:
        if a.action=='init': result=init(r) or {'status':'initialized'}
        elif a.action=='source': result=add_source(r,a.path,a.trust,a.required_for) or {'status':'added'}
        elif a.action=='task': result=add_task(r,a.id,a.scope,a.prerequisite,a.check) or {'status':'added'}
        elif a.action=='context': result=context(r,a.task,a.skill,a.budget)
        elif a.action=='evidence': result=evidence(r,a.id,a.check,a.status,a.command,a.exit_code,revision=a.revision) or {'status':'recorded'}
        elif a.action=='gate': result=gate(r,a.id)
        elif a.action=='accept': result=accept(r,a.id)
        elif a.action=='link': result=link(r,a.parent,a.child,a.kind)
        elif a.action=='invalidate': result=invalidate(r,a.source)
        elif a.action=='acknowledge': result=acknowledge_change(r,a.id) or {'status':'acknowledged'}
        elif a.action=='run-check':result=run_check(r,a.id,a.check,a.argv[1:] if a.argv[:1]==['--'] else a.argv,a.timeout)
        elif a.action=='skills':
            from .registry import list_skills
            result={'skills':list_skills(Path(__file__).resolve().parent.parent)}
        elif a.action=='compile':
            from .context_engine import assemble
            result=assemble(r,a.task,a.skill,a.budget)
        elif a.action=='transition':
            from .workflow import transition
            result=transition(r,a.id,a.to,a.actor,a.rationale)
        elif a.action=='remember':
            from .knowledge_engine import remember
            result=remember(r,a.key,a.source,a.finding,a.actor)
        elif a.action=='recall':
            from .knowledge_engine import recall
            result=recall(r,a.key)
        elif a.action=='approve':
            from .assurance import approve
            result=approve(r,a.id,a.stage,a.actor,a.role,a.rationale)
        elif a.action=='audit':
            from .assurance import audit
            result=audit(r)
        elif a.action=='delta':
            from .session import compile_delta
            result=compile_delta(r,a.task,a.skill,a.budget)
        elif a.action=='migration-scan':
            from .assurance import migration_scan
            result=migration_scan(r)
        elif a.action=='require-reviews':
            from .governance import require_reviews
            result=require_reviews(r,a.id,a.stage)
        elif a.action=='host-plan':
            from .host import plan
            result=plan(r,a.host)
        elif a.action=='benchmark':
            from .benchmark import smoke
            import tempfile
            with tempfile.TemporaryDirectory() as directory:result=smoke(Path(directory),sys.executable)
        else: result=demo(r)
        print(json.dumps(result,indent=2));return 0 if result.get('status') not in {'BLOCKED','CONTEXT_INCOMPLETE'} else 2
    except (ContractError,OSError,ValueError) as e:
        print(json.dumps({'status':'ERROR','message':str(e)}));return 1
if __name__=='__main__':sys.exit(main())
