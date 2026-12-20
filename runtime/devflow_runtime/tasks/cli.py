"""Task CLI. JSON stdout; exit 0=OK, 1=ERROR, 2=USAGE, 3=REVIEW_REQUIRED."""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from ..common import bounded_read, resolve_feature_workspace, resolve_task_file
from ..errors import EXIT_ERROR, EXIT_OK, EXIT_REVIEW, DevFlowError, classify_error, log_telemetry
from ..limits import MAX_TASK_BYTES
from .lifecycle import (
    VERIFY,
    execution_update,
    freshness_details,
    invalidate,
    revise,
    require_dependencies,
    run_check_command,
    selected,
    verify,
)
from .schema import EXECUTION, local, parse
from .store import load, mutate
from .authorization import authorize, issue_authorization, receipt
from .projections import mutation_summary, next_ready_task, parallel_ready, task_graph, view

TASK_UPDATES = ('start', 'progress', 'check', 'finish', 'block', 'verify')


def main(argv=None) -> int:
    started = time.monotonic()
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    actions = ('show', 'list', 'next', 'parallel-ready', 'graph', 'validate', 'authorize', 'start', 'progress', 'check', 'finish', 'block', 'verify', 'refresh', 'approve', 'revise')
    for name in actions:
        p = sub.add_parser(name)
        p.add_argument('--project', default=str(Path.cwd()), help='Project root; defaults to current directory')
        p.add_argument('--work-id', required=True)
        p.add_argument('--human', action='store_true', help='Indented JSON instead of compact JSON')
        if name == 'graph':
            p.add_argument('--format', choices=('json', 'ascii', 'mermaid'), default='json')
        elif name in ('show', 'list', *TASK_UPDATES):
            p.add_argument('--format', choices=('slim', 'json'), default='slim', help='Slim by default; JSON for automation')
        if name in ('show', *TASK_UPDATES):
            p.add_argument('task_id')
        if name in (*TASK_UPDATES, 'refresh', 'approve', 'revise'):
            p.add_argument('--expected', required=True, help='SHA-256 returned by show/list/validate; prevents lost updates')
            p.add_argument('--authorization', required=(name != 'approve'), help='Project-relative host/reviewer authorization JSON')
        if name == 'authorize':
            p.add_argument('--skill', required=True,
                           choices=('devflow-development-implement', 'devflow-quality-verify', 'devflow-development-tasks', 'reviewer'))
            p.add_argument('--actor', required=True, help='Human authorizer or reviewer identity')
            p.add_argument('--note', required=True, help='Explicit authorization note')
            scope = p.add_mutually_exclusive_group()
            scope.add_argument('--task-id', action='append', default=[], help='Explicit task scope; repeat for multiple tasks')
            scope.add_argument('--all-tasks', action='store_true', help='Explicit whole-plan scope')
            p.add_argument('--rework', action='store_true', help='Authorize reopening named implemented tasks')
            p.add_argument('--pr-url', help='Optional immutable HTTPS PR review URL')
            p.add_argument('--git-ref', help='Optional git:<ref> provenance binding')
        if name == 'show':
            p.add_argument('--with-deps', action='store_true')
            p.add_argument('--history', action='store_true')
        if name == 'list':
            p.add_argument('--status', choices=EXECUTION)
            p.add_argument('--verification-pending', action='store_true')
        if name == 'progress':
            p.add_argument('--changed-file', action='append', required=True)
        if name == 'check':
            p.add_argument('--receipt', help='Project-relative execution check JSON')
            p.add_argument('--run', action='store_true', help='Execute authorized test command and record check atomically')
            p.add_argument('--run-id', help='Optional explicit check ID for --run')
            p.add_argument('--timeout', type=int, default=120, help='Command timeout in seconds for --run (1..600)')
        if name == 'verify':
            p.add_argument('--receipt', help='Project-relative independent evaluation JSON')
            p.add_argument('--from-report', action='store_true', help='Auto-hash verification-report.md and evidence files')
            p.add_argument('--result', choices=('passed', 'failed', 'blocked'), default=None)
            p.add_argument('--evidence', action='append', default=[], help='Work-relative evidence file(s) for --from-report')
            p.add_argument('--findings', help='Independent findings summary for --from-report')
        if name == 'approve':
            p.add_argument('--actor', help='Human reviewer identity for direct approval shorthand')
            p.add_argument('--note', help='Approval decision note for direct approval shorthand')
            p.add_argument('--pr-url', help='Optional immutable HTTPS PR review URL')
            p.add_argument('--git-ref', help='Optional git:<ref> provenance binding')
        if name == 'finish':
            p.add_argument('--revision', required=True, help='Exact source revision including dirty-state digest')
        if name == 'block':
            p.add_argument('--reason', required=True)
        if name == 'revise':
            p.add_argument('--proposal', required=True, help='Project-relative proposed JSON plan')
    raw_argv = list(sys.argv[1:] if argv is None else argv)
    run_cmd: list[str] = []
    if '--' in raw_argv:
        split_idx = raw_argv.index('--')
        run_cmd = raw_argv[split_idx + 1:]
        raw_argv = raw_argv[:split_idx]
    args = parser.parse_args(raw_argv)
    project_arg = getattr(args, 'project', None)
    try:
        project = Path(args.project).resolve()
        work = resolve_feature_workspace(project, args.work_id)
        path = resolve_task_file(work)
        data, token = load(path, project)
        if data['work_id'] != args.work_id:
            raise ValueError('Task file work_id differs from selected work')
        if args.action in ('show', 'list', 'next', 'parallel-ready', 'graph', 'validate'):
            if args.action == 'show':
                result = view(data, selected(data, args.task_id), token, work, project, args.with_deps, args.history)
            elif args.action == 'next':
                result = next_ready_task(data, work, project, token)
            elif args.action == 'parallel-ready':
                result = parallel_ready(data, work, project, token)
            elif args.action == 'graph':
                result = task_graph(data, work, project)
                if args.format in ('ascii', 'mermaid'):
                    text_out = result[args.format]
                    print(text_out)
                    log_telemetry(project_arg, 'task graph', EXIT_OK, started, len(text_out.encode('utf-8')))
                    return EXIT_OK
            elif args.action == 'list':
                result = {'work_id': data['work_id'], 'expected': token, 'tasks': []}
                for task in data['tasks']:
                    is_fresh, _ = freshness_details(task, work, project, _state=(data, work))
                    state = task['verification']['status'] if is_fresh else 'stale'
                    if args.status and task['execution']['status'] != args.status:
                        continue
                    if args.verification_pending and (task['execution']['status'] != 'implemented' or state == 'passed'):
                        continue
                    result['tasks'].append({'id': task['id'], 'title': task['title'],
                                            'execution': task['execution']['status'], 'verification': state})
            else:
                result = {'status': 'VALID', 'expected': token, 'work_id': data['work_id']}
        elif args.action == 'authorize':
            result = issue_authorization(data, token, project, work, skill=args.skill, actor=args.actor,
                                         note=args.note, task_ids=args.task_id, all_tasks=args.all_tasks,
                                         rework=args.rework, pr_url=args.pr_url, git_ref=args.git_ref)
        else:
            if args.expected != token:
                raise DevFlowError(
                    'DF_ERR_STALE_DIGEST',
                    'Concurrent update conflict: reload task and retry with current --expected digest',
                    remediation='Retry with --expected ' + token,
                    details={'current_expected': token, 'supplied_expected': args.expected},
                )
            auth_ref = args.authorization
            if args.action == 'approve' and not auth_ref:
                grant = issue_authorization(data, token, project, work, skill='reviewer', actor=args.actor,
                                            note=args.note, all_tasks=True, pr_url=args.pr_url, git_ref=args.git_ref)
                auth_ref = grant['authorization_path']

            if args.action == 'verify':
                if bool(args.receipt) == args.from_report or (args.receipt and (args.result or args.evidence or args.findings)):
                    raise ValueError('Choose either --receipt FILE or --from-report with explicit outcome and evidence')

            run_receipt = None
            if args.action == 'check' and getattr(args, 'run', False):
                cmd = list(run_cmd)
                task_cur = selected(data, args.task_id)
                if data['plan']['approval'] != 'APPROVED':
                    raise ValueError('Plan must be APPROVED before running task checks')
                if task_cur['execution']['status'] != 'in_progress':
                    raise ValueError('Task must be in_progress before running checks')
                auth = authorize(data, args.task_id, project, auth_ref, 'check', 'devflow-development-implement')
                authorize(data, args.task_id, project, data['plan']['approval_ref'], 'approve', 'reviewer')
                if task_cur['execution'].get('actor') != auth['actor'] or task_cur['execution'].get('plan_revision') != data['plan']['revision']:
                    raise ValueError('Execution actor or plan revision changed; resume with start')
                if args.run_id and any(check['id'] == args.run_id for check in task_cur['execution']['checks']):
                    raise ValueError('Check ID already exists; use a new run ID')
                require_dependencies(task_cur, data, work, project)
                run_receipt = run_check_command(project, work, task_cur, cmd, args.run_id, args.timeout)

            recorded_check = None

            def operation(current):
                nonlocal recorded_check
                if args.action == 'verify':
                    verify(current, args.task_id, project, work, auth_ref, args.receipt,
                           result=args.result, paths=args.evidence, findings=args.findings)
                elif args.action == 'approve':
                    for task in current['tasks']:
                        authorize(current, task['id'], project, auth_ref, 'approve', 'reviewer')
                    current['plan'].update(approval='APPROVED', approval_ref=auth_ref)
                elif args.action == 'revise':
                    proposal = parse(bounded_read(local(project, args.proposal, True), MAX_TASK_BYTES + 1))
                    revise(current, proposal, project, work, auth_ref)
                elif args.action == 'refresh':
                    authorize(current, '*', project, auth_ref, 'refresh', VERIFY)
                    for task in current['tasks']:
                        is_fresh, _ = freshness_details(task, work, project, _state=(current, work))
                        if not is_fresh:
                            invalidate(task)
                else:
                    values = {}
                    if args.action == 'check':
                        if run_receipt is not None:
                            values['check'] = run_receipt
                        elif args.receipt:
                            values['check'] = receipt(project, args.receipt)
                        else:
                            raise ValueError('task check requires --receipt FILE or --run -- <cmd>')
                        recorded_check = values['check']
                    elif args.action == 'progress':
                        values['changed_files'] = args.changed_file
                    elif args.action == 'finish':
                        values['revision'] = args.revision
                    elif args.action == 'block':
                        values['reason'] = args.reason
                    execution_update(current, args.task_id, args.action, project, work, auth_ref, **values)
                    if args.action in ('start', 'progress'):
                        affected = {args.task_id}
                        while True:
                            expanded = affected | {t['id'] for t in current['tasks']
                                                   if affected.intersection(t['spec']['depends_on'])}
                            if expanded == affected:
                                break
                            affected = expanded
                        for task in current['tasks']:
                            if task['id'] in affected - {args.task_id}:
                                invalidate(task)

            data, token = mutate(path, project, args.expected, operation)
            result = {'status': 'UPDATED', 'work_id': data['work_id'], 'expected': token}
            if run_receipt is not None:
                result['check'] = run_receipt
            if hasattr(args, 'task_id'):
                detail = view(data, selected(data, args.task_id), token, work, project)
                if args.format == 'slim':
                    result = mutation_summary(detail, args.action, recorded_check)
                else:
                    result['task'] = detail
        if getattr(args, 'format', 'json') == 'slim' and args.action in ('show', 'list'):
            if args.action == 'list':
                lines = [f'# tasks | work={result["work_id"]} | expected={result["expected"]}']
                for t in result['tasks']:
                    lines.append(f'{t["id"]} | exec={t["execution"]} | verify={t["verification"]} | {t["title"]}')
                rendered = '\n'.join(lines)
            else:
                spec = result['spec']
                lines = [
                    f'# task {result["task_id"]} | work={result["work_id"]} | expected={result["expected"]}',
                    f'title: {result["title"]}',
                    f'status: exec={result["execution"]["status"]} | verify={result["verification"]["status"]} | plan={result["approval"]}',
                    f'objective: {spec["objective"]}',
                    f'ac: {", ".join(spec["ac"])} | tests: {", ".join(spec["tests"])}',
                    f'targets: {", ".join(spec["targets"])}',
                ]
                if spec.get('depends_on'):
                    lines.append(f'depends_on: {", ".join(spec["depends_on"])}')
                for blocker in result['execution']['blockers']:
                    lines.append('blocker: ' + blocker)
                for reason in result['verification'].get('stale_reasons', []):
                    lines.append(f"stale: {reason['path']} | {reason['reason']}")
                for dep in result.get('dependencies', []):
                    lines.append(f"{dep['id']} | exec={dep['status']} | verify={dep['verification']}")
                if args.history:
                    for field in ('execution', 'verification'):
                        for record in result[field].get('history', []):
                            if not isinstance(record, dict) or not isinstance(record.get('status'), str):
                                raise ValueError(f'Invalid {field} history record')
                            lines.append(f"{field} history: {record['status']} | revision={record.get('revision')}")
                rendered = '\n'.join(lines)
        else:
            rendered = json.dumps(result, indent=2 if args.human else None,
                                  separators=None if args.human else (',', ':'), ensure_ascii=False)
        print(rendered)
        rc = EXIT_REVIEW if args.action == 'parallel-ready' and result['status'] == 'REVIEW_REQUIRED' else EXIT_OK
        log_telemetry(project_arg, 'task ' + args.action, rc, started, len(rendered.encode('utf-8')))
        return rc
    except (ValueError, OSError, KeyError, TypeError, RecursionError) as exc:
        payload = classify_error(exc, 'task')
        rendered = json.dumps(payload, ensure_ascii=False, separators=(',', ':'))
        print(rendered)
        log_telemetry(project_arg, 'task ' + getattr(args, 'action', 'unknown'), EXIT_ERROR, started, len(rendered.encode('utf-8')))
        return EXIT_ERROR


if __name__ == '__main__':
    raise SystemExit(main())
