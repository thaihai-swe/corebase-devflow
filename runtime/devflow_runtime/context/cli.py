"""Clean 4-verb Context CLI (get, assemble, handoff, metrics)."""
from __future__ import annotations

import argparse
import sys
import time

from ..common import bounded_json, kit_root, runtime_project_root
from ..errors import EXIT_ERROR, classify_error, log_telemetry, status_exit_code
from ..limits import CONTEXT_LIMIT_BOUNDS, DEFAULT_CONTEXT_LIMITS, MAX_EXCERPT_BYTES
from ..validators.artifacts import check_work_artifacts
from ..validators.contracts import load_contract
from .assembly import assemble_context, material_plan, save_seen
from .handoff import compact_summary, create_handoff, embed_context_record, resume_record
from .metrics import context_metrics
from .retrieval import direct_sources, retrieve_sources
from .formatters import present
from .planning import BUDGETS, operation_budget
from .sources import git_diff_context, inspect_excerpt, limits, outline_source, redact
from .tasks_proj import evidence_context, task_context


def emit(rendered: str) -> int:
    payload = (rendered + '\n').encode('utf-8')
    if hasattr(sys.stdout, 'buffer'):
        sys.stdout.buffer.write(payload)
        sys.stdout.buffer.flush()
    else:
        print(rendered, flush=True)
    return len(payload)


def _reuse_options(args):
    """Normalize current and legacy inputs without changing their reuse scope."""
    if args.reuse_session is not None:
        if not args.reuse_session or args.session_id is not None or args.delta or args.shared_delta:
            raise ValueError('Use --reuse-session ID alone, without legacy delta options')
        return args.reuse_session, True, True
    session = args.session_id if args.delta else None
    if args.shared_delta and not session:
        raise ValueError('--shared-delta requires --delta and --session-id')
    return session, args.shared_delta, args.delta


def main(argv=None) -> int:
    started = time.monotonic()
    ap = argparse.ArgumentParser(
        description='CoreBase DevFlow context harness. Verbs: get, assemble, handoff, metrics.',
    )
    ap.add_argument('--kit', default=str(kit_root()))
    sub = ap.add_subparsers(dest='command', required=True)
    commands = {}
    for name in ('get', 'assemble', 'handoff', 'metrics'):
        p = sub.add_parser(name)
        commands[name] = p
        p.add_argument('--project', default=str(runtime_project_root()))
        p.add_argument('--human', action='store_true', help='Indented JSON')
        p.add_argument('--max-response-bytes', type=int, default=None)
        if name in ('get', 'assemble'):
            p.add_argument('--budget', choices=['auto', *BUDGETS], help='Select a bounded operation profile')
            p.add_argument('--format', choices=('slim', 'json'), help='Slim by default; JSON for automation')
            p.add_argument('--full-hash', action='store_true', help='Display full 64-char SHA-256 digest in slim output')
            p.add_argument('--max-lines', type=int, default=None)
            p.add_argument('--max-sources', type=int, default=None)
            p.add_argument('--max-context-bytes', type=int, default=None)
            p.add_argument('--retrieval-depth', type=int, default=None)

    # 1. get
    g = commands['get']
    g.add_argument('--file', help='Project-relative file')
    g.add_argument('--policy', action='append', default=[], help='Shared policy filename (repeatable)')
    g.add_argument('--section', action='append', default=[], help='Multi-file selector path.md#Heading (repeatable)')
    g.add_argument('--id', action='append', default=[], help='Exact reference ID (repeatable)')
    g.add_argument('--heading', action='append', default=[], help='Exact Markdown heading (repeatable)')
    g.add_argument('--symbol', action='append', default=[], help='Code symbol (repeatable)')
    g.add_argument('--outline', action='store_true', help='Level 1.5 headings/symbols outline only')
    g.add_argument('--with-imports', action='store_true', help='Include 1-hop static local imports for --symbol')
    g.add_argument('--git-diff', dest='git_diff', help='Bounded git diff against BASE revision')
    g.add_argument('--start-line', type=int, default=1)
    g.add_argument('--lines', type=int, default=None)
    g.add_argument('--work-id', help='Work ID for task/evidence retrieval')
    g.add_argument('--task-id', help='Task ID for task/evidence retrieval')
    g.add_argument('--skill', help='Optional skill for task contract role overlay')
    g.add_argument('--evidence', action='store_true', help='Retrieve Level 3 execution evidence')
    g.add_argument('--check-id', help='Specific check ID for --evidence')
    g.add_argument('--failed-only', action='store_true')
    g.add_argument('--history', action='store_true')
    g.add_argument('--request', help='Batch source request JSON file')

    # 2. assemble
    a = commands['assemble']
    a.add_argument('--work-id', required=True)
    a.add_argument('--skill', required=True)
    a.add_argument('--task-id')
    a.add_argument('--from-skill', help='Previous producing skill; omit for fresh contract resolution')
    for flag in ('not-applicable', 'source', 'heading', 'reference', 'symbol'):
        a.add_argument('--' + flag, action='append', default=[])
    a.add_argument('--host-context-asserted', action='store_true')
    a.add_argument('--reuse-session', help='Reuse unchanged selectors only in this intact continuing session')
    # Deprecated spelling; preserve skill-scoped delta behavior for existing callers.
    a.add_argument('--delta', action='store_true', help=argparse.SUPPRESS)
    a.add_argument('--shared-delta', action='store_true', help=argparse.SUPPRESS)
    a.add_argument('--session-id', help=argparse.SUPPRESS)
    a.add_argument('--check', action='store_true', help='Also run the structural work check and include its findings')
    a.add_argument('--source-plan-only', action='store_true', help='Return references instead of excerpts (JSON)')
    a.add_argument('--objective', help='Explicit current user intent; not authorization')

    # 3. handoff
    h = commands['handoff']
    h.add_argument('--format', choices=('slim', 'json'), help='Create/resume default to slim')
    h.add_argument('--create', action='store_true', help='Create derived handoff receipt')
    h.add_argument('--validate', action='store_true', help='Combine artifact validation with --create in one call')
    h.add_argument('--compact-summary', action='store_true', help=argparse.SUPPRESS)
    h.add_argument('--prompt', action='store_true', help='With --compact-summary, emit a copy-pasteable fresh-session continuation prompt')
    h.add_argument('--resume', action='store_true', help='Check freshness of --record')
    h.add_argument('--embed', help='Artifact path to embed validated devflow-context-json fence from --record')
    h.add_argument('--record', help='Handoff or context JSON file')
    h.add_argument('--work-id')
    h.add_argument('--skill')
    h.add_argument('--artifact', action='append', default=[])
    h.add_argument('--source-plan')
    h.add_argument('--no-write', action='store_true')

    # 4. metrics
    commands['metrics'].add_argument('--selection', required=True)

    args = ap.parse_args(argv)
    project_arg = getattr(args, 'project', None)
    maximum = DEFAULT_CONTEXT_LIMITS['max_response_bytes']
    try:
        session = None
        delivered = {}
        overrides = {}
        options = limits({'max_response_bytes': args.max_response_bytes} if args.max_response_bytes is not None else None)
        maximum = options['max_response_bytes']
        if args.command in ('get', 'assemble'):
            overrides = {k: v for k, v in {
                'max_excerpt_lines': args.max_lines, 'max_sources': args.max_sources,
                'retrieval_depth': args.retrieval_depth, 'max_context_bytes': args.max_context_bytes,
                'max_response_bytes': args.max_response_bytes,
            }.items() if v is not None}
            overrides = {**operation_budget(args), **overrides}
            options = limits(dict(options, **overrides))
            maximum = options['max_response_bytes']

        if args.command == 'get':
            if args.git_diff:
                result = git_diff_context(args.project, args.git_diff, args.lines or options['max_excerpt_lines'])
            elif args.outline:
                if not args.file:
                    raise ValueError('context get --outline requires --file PATH')
                result = outline_source(args.project, args.file)
            elif args.request:
                request = bounded_json(args.request)
                if not isinstance(request, dict) or set(request) - {'sources', 'limits'}:
                    raise ValueError('Source request requires sources and optional limits')
                options = limits(dict(limits(request.get('limits')), **overrides))
                maximum = options['max_response_bytes']
                result = retrieve_sources(args.project, request.get('sources'), options, with_imports=args.with_imports)
            elif args.work_id or args.task_id or args.evidence:
                if not args.work_id or not args.task_id:
                    raise ValueError('Task/evidence retrieval requires both --work-id and --task-id')
                if args.evidence or args.check_id or args.failed_only or args.history:
                    result = evidence_context(args.project, args.work_id, args.task_id, args.failed_only,
                                              args.check_id, args.start_line, options, args.history)
                else:
                    result = task_context(args.project, args.work_id, args.task_id, options)
                    if args.skill:
                        contract = load_contract(args.kit, args.skill)
                        result['selected_skill'] = args.skill
                        result['required_source_roles'] = [i['id'] for i in contract['inputs'] if i['necessity'] == 'required']
                        result['conditional_source_roles'] = [i['id'] for i in contract['inputs'] if i['necessity'] == 'conditional']
            elif args.file and not (args.id or args.heading or args.symbol or args.policy or args.section):
                line_count = args.lines if args.lines is not None else options['max_excerpt_lines']
                result = inspect_excerpt(args.project, args.file, args.start_line, line_count)
            else:
                # A single Python definition has an AST end, not a heuristic window.
                # Spend the available excerpt budget only when no tighter limit applies.
                if (args.file and args.file.lower().endswith('.py') and len(args.symbol or ()) == 1
                        and not (args.id or args.heading or args.section or args.policy)
                        and args.max_lines is None and args.lines is None
                        and options['max_context_bytes'] >= MAX_EXCERPT_BYTES
                        and maximum >= 2 * MAX_EXCERPT_BYTES):
                    options['max_excerpt_lines'] = CONTEXT_LIMIT_BOUNDS['max_excerpt_lines'][1]
                result = direct_sources(args.kit, args.project, args.file, args.policy,
                                        args.id, args.heading, options, symbols=args.symbol,
                                        sections=args.section, with_imports=args.with_imports)
        elif args.command == 'assemble':
            session, shared, reuse_requested = _reuse_options(args)
            result = assemble_context(
                args.kit, args.project, args.work_id, args.skill, args.from_skill,
                args.not_applicable, args.source,
                [(kind, item) for kind in ('heading', 'reference', 'symbol') for item in getattr(args, kind)],
                options, True if args.host_context_asserted else None, args.objective, args.task_id,
                session=session, delivered=delivered, shared_delta=shared,
            )
            if args.source_plan_only:
                if args.check or reuse_requested or args.format not in (None, 'json'):
                    raise ValueError('Source plan requires fresh JSON assembly without --check')
                args.format = 'json'
                result = material_plan(result)
            if args.check:
                findings = check_work_artifacts(args.project, args.work_id)
                result['check'] = {'counts': {sev: sum(f['severity'] == sev for f in findings)
                                              for sev in ('MUST_BLOCK', 'SHOULD_WARN', 'INFO')},
                                   'findings': findings}
        elif args.command == 'handoff':
            if sum(bool(v) for v in (args.create, args.resume, args.embed, args.compact_summary)) != 1:
                raise ValueError('Choose exactly one handoff operation')
            if args.format is None and (args.create or args.resume):
                args.format = 'slim'
            if args.format == 'slim' and not (args.create or args.resume):
                raise ValueError('Slim handoff requires --create or --resume')
            if args.compact_summary:
                if not args.work_id:
                    raise ValueError('context handoff --compact-summary requires --work-id')
                result = compact_summary(args.project, args.work_id, as_prompt=args.prompt)
                if args.prompt:
                    prompt_text = redact(result['continuation_prompt'])
                    if len(prompt_text.encode('utf-8')) + 1 <= options['max_response_bytes']:
                        size = emit(prompt_text)
                        rc = status_exit_code(result)
                        log_telemetry(project_arg, 'context handoff', rc, started, size)
                        return rc
                    result = {'status': 'PARTIAL', 'mandatory_context_complete': False,
                              'blockers': ['Continuation prompt exceeds response limit; request a larger byte limit']}
            elif args.embed:
                if not args.work_id or not args.record:
                    raise ValueError('context handoff --embed PATH requires --work-id and --record FILE')
                result = embed_context_record(args.project, args.work_id, args.embed, bounded_json(args.record))
            elif args.create:
                if not args.work_id or not args.skill:
                    raise ValueError('context handoff --create requires --work-id and --skill')
                result = create_handoff(args.kit, args.project, args.skill, args.work_id,
                                        args.artifact, bounded_json(args.source_plan) if args.source_plan else None,
                                        not args.no_write)
                if args.format == 'slim':
                    result['persisted'] = not args.no_write
                if args.validate:
                    findings = check_work_artifacts(args.project, args.work_id)
                    result['validation_findings'] = findings
                    if any(f['severity'] == 'MUST_BLOCK' for f in findings):
                        result['status'] = 'REVIEW_REQUIRED'
            elif args.resume:
                if not args.record:
                    raise ValueError('context handoff --resume requires --record FILE')
                record = bounded_json(args.record)
                if not isinstance(record, dict) or (args.work_id and record.get('work_id') != args.work_id) or (
                        args.skill and record.get('producing_skill', record.get('selected_skill')) != args.skill):
                    raise ValueError('Handoff identity mismatch')
                result = resume_record(args.project, record, args.kit)
            else:
                raise ValueError('Choose one of --create, --compact-summary, --resume --record FILE, or --embed PATH')
        else:
            result = context_metrics(args.project, bounded_json(args.selection))

        fmt = getattr(args, 'format', None) or ('slim' if args.command in ('get', 'assemble') else 'json')
        short_hash = fmt == 'slim' and not getattr(args, 'full_hash', False)
        output, rendered = present(result, options['max_response_bytes'] - 1, args.human, fmt=fmt, short_hash=short_hash)
        rc = status_exit_code(output)
        size = emit(rendered)
        if session and delivered and output.get('schema') != 'devflow-context-continuation':
            try:
                save_seen(args.project, args.work_id, session, delivered)
            except (ValueError, OSError):
                pass
        log_telemetry(project_arg, 'context ' + args.command, rc, started, size)
        return rc
    except (OSError, ValueError, KeyError, TypeError, RecursionError) as exc:
        payload = classify_error(exc, 'context')
        _, rendered = present(payload, maximum - 1)
        size = emit(rendered)
        log_telemetry(project_arg, 'context ' + getattr(args, 'command', 'unknown'), EXIT_ERROR, started, size)
        return EXIT_ERROR


if __name__ == '__main__':
    raise SystemExit(main())
