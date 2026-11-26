"""Argument parsing and dispatch for context commands.

Keep domain decisions in cli.py and specialized context modules. This interface
module deliberately holds no artifact authority or mutable workflow state.
"""
import argparse
from cli import (kit_root, runtime_project_root, limits, bounded_json,
    plan, create_handoff, prompt_layout, auto_reuse, assemble_context, reuse_plan,
    task_context, load_contract, direct_sources, retrieve_sources, index_sources,
    reference, evidence_context, resume, inspect_symbol, inspect_excerpt,
    context_metrics, assure_plan, handoff_preflight, present)

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--kit', default=str(kit_root()))
    sub = ap.add_subparsers(dest='command', required=True)
    commands = {}
    for name in ('plan', 'inspect', 'symbol', 'assure', 'resume', 'handoff', 'metrics', 'index', 'task', 'sources', 'reference', 'evidence', 'reuse', 'handoff-create', 'reuse-auto', 'assemble', 'prompt-layout'):
        p = sub.add_parser(name)
        commands[name] = p
        p.add_argument('--project', default=str(runtime_project_root()))
        p.add_argument('--human', action='store_true', help='Indented JSON; default is compact JSON')
        p.add_argument('--max-response-bytes', type=int, default=None)
        if name in ('plan', 'task', 'evidence', 'reuse', 'handoff-create', 'reuse-auto', 'assemble', 'prompt-layout'):
            p.add_argument('--work-id', required=True)
        if name in ('plan', 'task', 'reuse', 'handoff-create', 'reuse-auto', 'assemble', 'prompt-layout'):
            p.add_argument('--skill', required=name in ('plan', 'reuse', 'handoff-create', 'reuse-auto', 'assemble', 'prompt-layout'))
        if name in ('plan', 'task', 'evidence', 'reuse', 'handoff-create', 'reuse-auto', 'assemble', 'prompt-layout'):
            p.add_argument('--task-id', required=name not in ('plan', 'reuse', 'handoff-create', 'reuse-auto', 'assemble', 'prompt-layout'))
        if name in ('plan', 'sources', 'index', 'reuse'):
            p.add_argument('--request', required=name != 'sources')
        if name in ('assemble', 'sources', 'reference', 'task', 'evidence', 'inspect', 'symbol'):
            p.add_argument('--compact', action='store_true', help='Encode excerpt lines as [number,text] pairs; preserve all other fields')
        if name in ('assure', 'resume', 'handoff'):
            p.add_argument('--record', required=True)
        if name in ('inspect', 'symbol', 'reference'):
            p.add_argument('--file', required=True)
        if name in ('task', 'sources', 'reference', 'evidence', 'assemble'):
            p.add_argument('--max-lines', type=int, default=None)
            p.add_argument('--max-sources', type=int, default=None)
            p.add_argument('--max-context-bytes', type=int, default=None)
            p.add_argument('--retrieval-depth', type=int, default=None)
        if name in ('inspect', 'evidence'):
            p.add_argument('--start-line', type=int, default=1)
    commands['handoff-create'].add_argument('--artifact', action='append', default=[])
    commands['handoff-create'].add_argument('--source-plan')
    commands['handoff-create'].add_argument('--no-write', action='store_true')
    commands['reuse-auto'].add_argument('--from-skill', help='Previous producing skill; omit for fresh contract resolution')
    commands['reuse-auto'].add_argument('--not-applicable', action='append', default=[])
    commands['reuse-auto'].add_argument('--source', action='append', default=[])
    commands['reuse-auto'].add_argument('--host-context-asserted', action='store_true')
    commands['reuse-auto'].add_argument('--objective', help='Explicit current user intent; not authorization')
    for arg in ('from-skill',):
        commands['assemble'].add_argument('--' + arg, help='Previous producing skill; omit for fresh contract resolution')
    for arg in ('not-applicable', 'source', 'heading', 'reference', 'symbol'):
        commands['assemble'].add_argument('--' + arg, action='append', default=[])
    commands['assemble'].add_argument('--host-context-asserted', action='store_true')
    commands['assemble'].add_argument('--objective', help='Explicit current user intent; not authorization')
    commands['inspect'].add_argument('--lines', type=int, default=25)
    commands['symbol'].add_argument('--name', required=True)
    commands['symbol'].add_argument('--with-excerpt', action='store_true')
    commands['symbol'].add_argument('--lines', type=int, default=25)
    commands['reference'].add_argument('--id', required=True)
    commands['sources'].add_argument('--file', help='Project-relative document for direct selectors')
    commands['sources'].add_argument('--policy', help='Managed shared Markdown policy filename')
    commands['sources'].add_argument('--id', action='append', default=[], help='Exact reference ID; repeatable')
    commands['sources'].add_argument('--heading', action='append', default=[], help='Exact heading; repeatable')
    commands['sources'].add_argument('--symbol', action='append', default=[], help='Code symbol; repeatable')
    commands['evidence'].add_argument('--check-id')
    commands['evidence'].add_argument('--failed-only', action='store_true')
    commands['evidence'].add_argument('--history', action='store_true')
    commands['metrics'].add_argument('--selection', required=True)
    commands['index'].add_argument('--write-cache', action='store_true', help='Opt-in derived metadata cache under .corebase-devflow/cache')
    args = ap.parse_args(argv)
    try:
        options = limits({'max_response_bytes': args.max_response_bytes} if args.max_response_bytes is not None else None)
        if args.command in ('task', 'sources', 'reference', 'evidence', 'assemble'):
            overrides = {k:v for k,v in {'max_excerpt_lines':args.max_lines, 'max_sources':args.max_sources,
                                        'retrieval_depth':args.retrieval_depth, 'max_context_bytes':args.max_context_bytes, 'max_response_bytes':args.max_response_bytes}.items() if v is not None}
            options = limits(dict(options, **overrides))
        if args.command == 'plan':
            request = bounded_json(args.request)
            if args.task_id:
                if request.get('task_id') not in (None, args.task_id):
                    raise ValueError('Conflicting task IDs')
                request['task_id'] = args.task_id
            if args.max_response_bytes is not None:
                request['limits'] = dict(request.get('limits', {}), max_response_bytes=args.max_response_bytes)
            options = limits(request.get('limits'))
            result = plan(args.kit, args.project, args.skill, args.work_id, request)
        elif args.command == 'handoff-create':
            result = create_handoff(args.kit, args.project, args.skill, args.work_id,
                                    args.artifact, bounded_json(args.source_plan) if args.source_plan else None,
                                    not args.no_write)
        elif args.command == 'prompt-layout':
            result = prompt_layout(args.kit, args.project, args.skill, args.work_id)
        elif args.command == 'reuse-auto':
            result = auto_reuse(args.kit, args.project, args.work_id, args.skill, args.from_skill,
                                args.not_applicable, args.source,
                                True if args.host_context_asserted else None, args.objective)
        elif args.command == 'assemble':
            result = assemble_context(args.kit, args.project, args.work_id, args.skill, args.from_skill,
                                      args.not_applicable, args.source,
                                      [(kind, item) for kind in ('heading','reference','symbol') for item in getattr(args, kind)], options,
                                      True if args.host_context_asserted else None, args.objective, args.task_id)
        elif args.command == 'reuse':
            result = reuse_plan(args.kit, args.project, args.skill, args.work_id, bounded_json(args.request))
        elif args.command == 'task':
            result = task_context(args.project, args.work_id, args.task_id, options)
            if args.skill:
                contract = load_contract(args.kit, args.skill)
                result['selected_skill'] = args.skill
                result['required_source_roles'] = [i['id'] for i in contract['inputs'] if i['necessity'] == 'required']
                result['conditional_source_roles'] = [i['id'] for i in contract['inputs'] if i['necessity'] == 'conditional']
        elif args.command == 'sources':
            if args.request:
                if args.file or args.policy or args.id or args.heading or args.symbol:
                    raise ValueError('Choose request JSON or direct selectors, not both')
                request = bounded_json(args.request)
                if not isinstance(request, dict) or set(request) - {'sources', 'limits'}:
                    raise ValueError('Source request requires sources and optional limits')
                options = limits(dict(limits(request.get('limits')), **overrides))
                result = retrieve_sources(args.project, request.get('sources'), options)
            else:
                result = direct_sources(args.kit, args.project, args.file, args.policy,
                                        args.id, args.heading, options, symbols=args.symbol)
        elif args.command == 'index':
            request = bounded_json(args.request)
            if not isinstance(request, dict) or set(request) != {'paths'}:
                raise ValueError('Index request requires exactly paths')
            result = index_sources(args.project, request['paths'], args.write_cache)
        elif args.command == 'reference':
            result = reference(args.project, args.file, args.id, options['max_excerpt_lines'])
        elif args.command == 'evidence':
            result = evidence_context(args.project, args.work_id, args.task_id, args.failed_only,
                                      args.check_id, args.start_line, options, args.history)
        elif args.command == 'resume':
            result = resume(args.project, bounded_json(args.record), args.kit)
        elif args.command == 'symbol':
            if args.with_excerpt:
                result = retrieve_sources(args.project, [{'path': args.file, 'symbol': args.name,
                    'lines': args.lines, 'reason': 'Explicit selected symbol inspection'}], dict(options, max_excerpt_lines=args.lines))
            else:
                result = inspect_symbol(args.project, args.file, args.name)
        elif args.command == 'inspect':
            result = inspect_excerpt(args.project, args.file, args.start_line, args.lines)
        elif args.command == 'metrics':
            result = context_metrics(args.project, bounded_json(args.selection))
        elif args.command == 'assure':
            result = assure_plan(args.project, bounded_json(args.record))
        else:
            result = handoff_preflight(args.project, bounded_json(args.record))
        output, rendered = present(result, options['max_response_bytes'], args.human, getattr(args, 'compact', False))
        status = 2 if output.get('status') in ('PARTIAL', 'MISSING', 'AMBIGUOUS', 'REVIEW_REQUIRED', 'BLOCKED', 'STALE', 'UNSUPPORTED') else 0
        print(rendered)
        return status
    except (OSError, ValueError, KeyError, TypeError, RecursionError) as exc:
        _, rendered = present({'status': 'ERROR', 'error_kind': type(exc).__name__, 'message': str(exc)})
        print(rendered)
        return 1

