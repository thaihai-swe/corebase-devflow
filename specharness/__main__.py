import argparse,json,sys
from pathlib import Path
from .engine import init, add_source, add_task, context, evidence, gate, accept, demo, link, invalidate, acknowledge_change, run_check, ContractError
from .host import DEFAULT_HOST_ROOT

def _context_result(root,args):
    if args.conversation:
        from .session import compile_delta
        return compile_delta(root,args.task,args.skill,args.budget,conversation=args.conversation,
                             reset=args.reset_context,budget_unit=args.budget_unit,intent=args.intent)
    from .context_engine import assemble
    return assemble(root,args.task,args.skill,args.budget,budget_unit=args.budget_unit,intent=args.intent)


def main():
    p=argparse.ArgumentParser(description='CoreBase DevFlow local reference engine')
    sub=p.add_subparsers(dest='action',required=True)
    for name in ['init','source','task','context','evidence','gate','accept','demo','link','invalidate','acknowledge','run-check','compile','transition','remember','recall','approve','audit','delta','migration-scan','host-plan','require-reviews','workspace-plan','workspace-apply','workspace-validate','artifact-register','artifact-show','artifact-status','workflow-plan','context-explain','confirm-check','checks','skill-begin','skill-finish','install-plan','install-apply','install-validate','install-uninstall','provider-list','provider-check','provider-run','context-ack','session-status','session-checkpoint','trace-register','coverage','provider-inputs','bench']:
        q=sub.add_parser(name);q.add_argument('--root',default='.')
        if name=='bench':
            q.add_argument('--export-web',action='store_true')
            q.add_argument('--json',action='store_true')
        if name in {'context','compile','context-explain','delta','skill-begin'}:
            q.add_argument('--budget-unit',choices=['bytes','characters'],default='bytes')
            q.add_argument('--intent',default='')
            q.add_argument('--conversation')
            q.add_argument('--reset-context',action='store_true')
        if name in {'context-ack','session-status','session-checkpoint'}:
            q.add_argument('--task',required=True);q.add_argument('--conversation',required=True)
        if name=='context-ack':q.add_argument('--pack',required=True)
        if name=='session-checkpoint':
            q.add_argument('--objective',default='');q.add_argument('--progress',default='')
            q.add_argument('--blocker',action='append',default=[]);q.add_argument('--decision',action='append',default=[])
            q.add_argument('--next-action',default='')
        if name=='trace-register':
            q.add_argument('--id',required=True);q.add_argument('--kind',required=True)
            q.add_argument('--work-item',required=True);q.add_argument('--source',required=True)
            q.add_argument('--anchor',required=True);q.add_argument('--check',default='')
        if name=='coverage':
            q.add_argument('--id',required=True);q.add_argument('--format',choices=['json','markdown'],default='json')
        if name=='provider-inputs':
            q.add_argument('--id',required=True);q.add_argument('--provider',required=True)
            q.add_argument('--action',dest='provider_action',required=True)
            q.add_argument('--input',action='append',required=True);q.add_argument('--exclude-input',action='append',default=[])
        if name=='artifact-register':
            q.add_argument('--work-item',default='');q.add_argument('--path',default='')
        if name=='skill-begin':
            q.add_argument('--budget',type=int,default=20000);q.add_argument('--profile',default='standard')
        if name=='skill-finish':q.add_argument('--handoff',default='')
        if name=='confirm-check':
            q.add_argument('--input',action='append',default=[]);q.add_argument('--exclude-input',action='append',default=[])
        if name=='task':q.add_argument('--profile',default='standard')
        if name=='approve':q.add_argument('--artifact',action='append',default=[])
        if name=='remember':
            q.add_argument('--tag',action='append',default=[]);q.add_argument('--work-item',action='append',default=[])
        if name in {'provider-check','provider-run'}:
            q.add_argument('--provider',required=True)
        if name=='provider-run':
            q.add_argument('--action','--provider-action',dest='provider_action',required=True)
            q.add_argument('--task',help='Record this run as evidence for a task-declared provider check')
            q.add_argument('--timeout',type=int,default=60)
            q.add_argument('argv',nargs=argparse.REMAINDER)
        if name in {'artifact-register','artifact-show','artifact-status'}:
            q.add_argument('--kind',default='');q.add_argument('--id',required=True);q.add_argument('--parent',default='');q.add_argument('--status',default='NOT_STARTED')
        if name.startswith('install-'):
            q.add_argument('--host',default=DEFAULT_HOST_ROOT)
        if name=='skill-begin':
            q.add_argument('--skill',required=True);q.add_argument('--id',required=True);q.add_argument('--actor',default='developer')
        if name=='skill-finish':
            q.add_argument('--invocation',required=True);q.add_argument('--status',required=True);q.add_argument('--artifact',action='append',default=[]);q.add_argument('--notes',default='')
        if name=='confirm-check':
            q.add_argument('--name',required=True);q.add_argument('--actor',required=True);q.add_argument('argv',nargs=argparse.REMAINDER)
        if name=='workflow-plan':
            q.add_argument('--workflow',default='feature_first');q.add_argument('--profile',default='standard');q.add_argument('--id',default='FEAT-001')
        if name=='context-explain':
            q.add_argument('--task',required=True);q.add_argument('--skill',required=True);q.add_argument('--budget',type=int,default=20000)
        if name=='source':
            q.add_argument('--path',required=True);q.add_argument('--trust',required=True);q.add_argument('--required-for',action='append',default=[])
        if name=='task':
            q.add_argument('--id',required=True);q.add_argument('--scope',default='step');q.add_argument('--prerequisite',action='append',default=[]);q.add_argument('--check',action='append',default=[]);q.add_argument('--provider-check',action='append',default=[],metavar='PROVIDER:ACTION')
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
        if name=='host-plan':q.add_argument('--host',default=DEFAULT_HOST_ROOT)
        if name=='require-reviews':q.add_argument('--id',required=True);q.add_argument('--stage',action='append',required=True)
        if name in ['gate','accept']: q.add_argument('--id',required=True);q.add_argument('--scope',default='step')
    a=p.parse_args();r=Path(a.root)
    try:
        if a.action in {'context-ack','session-status','session-checkpoint'}:
            from .session import acknowledge, status, checkpoint
            if a.action=='context-ack':result=acknowledge(r,a.task,a.conversation,a.pack)
            elif a.action=='session-status':result=status(r,a.task,a.conversation)
            else:result=checkpoint(r,a.task,a.conversation,a.objective,a.progress,a.blocker,a.decision,a.next_action)
        elif a.action=='trace-register':
            from .coverage import register
            result=register(r,a.id,a.kind,a.work_item,a.source,a.anchor,a.check)
        elif a.action=='coverage':
            from .coverage import report
            result=report(r,a.id)
            if a.format=='markdown':print(result['text']);return 0
        elif a.action=='provider-inputs':
            from .verification_config import provider_inputs
            result=provider_inputs(r,a.id,a.provider,a.provider_action,a.input,a.exclude_input)
        elif a.action.startswith('install-'):
            from . import installation
            source=Path(__file__).resolve().parent.parent
            result={'install-plan':lambda:installation.plan(source,r,a.host),
                    'install-apply':lambda:installation.apply(source,r,a.host),
                    'install-validate':lambda:installation.validate(r,a.host),
                    'install-uninstall':lambda:installation.uninstall(r,a.host)}[a.action]()
        elif a.action=='skill-begin':
            from .skill_lifecycle import begin
            result=begin(r,a.skill,a.id,a.actor,conversation=a.conversation,reset=a.reset_context,budget_chars=a.budget,budget_unit=a.budget_unit,intent=a.intent,profile=a.profile)
        elif a.action=='skill-finish':
            from .skill_lifecycle import finish
            result=finish(r,a.invocation,a.status,a.artifact,a.notes,a.handoff)
        elif a.action=='confirm-check':
            from .verification_config import confirm
            result=confirm(r,a.name,a.argv[1:] if a.argv[:1]==['--'] else a.argv,a.actor,a.input,a.exclude_input)
        elif a.action=='checks':
            from .verification_config import inspect
            result=inspect(r)
        elif a.action=='workspace-plan':
            from .workspace import plan
            result=plan(r)
        elif a.action=='workspace-apply':
            from .workspace import apply
            result=apply(r)
        elif a.action=='workspace-validate':
            from .workspace import validate
            result=validate(r)
        elif a.action=='artifact-register':
            from .artifacts import register
            result=register(r,a.kind,a.id,a.parent,a.status,a.path,a.work_item)
        elif a.action=='artifact-show':
            from .artifacts import inspect
            result=inspect(r,a.id)
        elif a.action=='artifact-status':
            from .artifacts import update_status
            result=update_status(r,a.id,a.status)
        elif a.action=='workflow-plan':
            from .workflow_profiles import plan
            from .state import load
            task=load(r).get('tasks',{}).get(a.id) if (r/'.devflow/project.json').is_file() else None
            result=plan(a.workflow,a.profile,a.id,task.get('acceptance_policy','legacy') if task else 'strict_v1')
        elif a.action=='context-explain':
            from .context_engine import assemble
            c=assemble(r,a.task,a.skill,a.budget,budget_unit=a.budget_unit,intent=a.intent)
            result={k:v for k,v in c.items() if k!='sources'}
            result['selection']=[{'path':x['path'],'required':x['required'],'score':x['score'],'trust':x['trust'],'size_chars':x['size_chars']} for x in c['sources']]
        elif a.action=='init': result=init(r) or {'status':'initialized'}
        elif a.action=='source': result=add_source(r,a.path,a.trust,a.required_for) or {'status':'added'}
        elif a.action=='task': result=add_task(r,a.id,a.scope,a.prerequisite,a.check,a.provider_check,a.profile) or {'status':'added'}
        elif a.action=='context': result=_context_result(r,a)
        elif a.action=='evidence': result=evidence(r,a.id,a.check,a.status,a.command,a.exit_code,revision=a.revision) or {'status':'recorded'}
        elif a.action=='gate': result=gate(r,a.id)
        elif a.action=='accept': result=accept(r,a.id)
        elif a.action=='link': result=link(r,a.parent,a.child,a.kind)
        elif a.action=='invalidate': result=invalidate(r,a.source)
        elif a.action=='acknowledge': result=acknowledge_change(r,a.id) or {'status':'acknowledged'}
        elif a.action=='run-check':result=run_check(r,a.id,a.check,a.argv[1:] if a.argv[:1]==['--'] else a.argv,a.timeout)
        elif a.action=='compile':
            from .context_engine import assemble
            result=_context_result(r,a)
        elif a.action=='transition':
            from .workflow import transition
            result=transition(r,a.id,a.to,a.actor,a.rationale)
        elif a.action=='remember':
            from .knowledge_engine import remember
            result=remember(r,a.key,a.source,a.finding,a.actor,a.tag,a.work_item)
        elif a.action=='recall':
            from .knowledge_engine import recall
            result=recall(r,a.key)
        elif a.action=='approve':
            from .assurance import approve
            result=approve(r,a.id,a.stage,a.actor,a.role,a.rationale,a.artifact)
        elif a.action=='audit':
            from .assurance import audit
            result=audit(r)
        elif a.action=='delta':
            from .session import compile_delta
            result=compile_delta(r,a.task,a.skill,a.budget,conversation=a.conversation,reset=a.reset_context,budget_unit=a.budget_unit,intent=a.intent)
        elif a.action=='migration-scan':
            from .assurance import migration_scan
            result=migration_scan(r)
        elif a.action=='require-reviews':
            from .governance import require_reviews
            result=require_reviews(r,a.id,a.stage)
        elif a.action=='host-plan':
            from .host import plan
            result=plan(r,a.host)
        elif a.action=='provider-list':
            from .providers import list_providers
            result=list_providers(r)
        elif a.action=='provider-check':
            from .providers import check_provider
            result=check_provider(r,a.provider)
        elif a.action=='provider-run':
            from .providers import run_provider
            extra=a.argv[1:] if a.argv[:1]==['--'] else a.argv
            result=run_provider(r,a.provider,a.provider_action,extra,a.timeout,a.task)
        elif a.action=='bench':
            from .benchmarks.runner import run_benchmark
            result=run_benchmark(export_web=a.export_web,json_output=a.json)
        else: result=demo(r)
        print(json.dumps(result,indent=2));return 0 if result.get('status') not in {'BLOCKED','CONTEXT_INCOMPLETE'} else 2
    except (ContractError,OSError,ValueError) as e:
        print(json.dumps({'status':'ERROR','message':str(e)}));return 1
if __name__=='__main__':sys.exit(main())
