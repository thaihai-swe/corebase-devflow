"""Task CLI. JSON stdout; exit 0=OK, 1=ERROR, 2=USAGE, 3=REVIEW_REQUIRED."""
from __future__ import annotations

import argparse
import json
import sys
import time
import uuid
from pathlib import Path

from ..common import bounded_read, resolve_feature_workspace, resolve_task_file
from ..errors import EXIT_ERROR, EXIT_OK, DevFlowError, classify_error, log_telemetry
from ..limits import MAX_EVIDENCE_BYTES, MAX_FRESHNESS_ENTRIES, MAX_FRESHNESS_TOTAL_BYTES, MAX_TASK_BYTES
from .lifecycle import (
    VERIFY,
    authorize,
    execution_update,
    file_digest,
    freshness_details,
    invalidate,
    next_ready_task,
    read_evidence,
    receipt,
    revise,
    run_check_command,
    selected,
    task_graph,
    verify,
)
from .schema import EXECUTION, local, parse
from .store import atomic, digest, load, mutate


def view(data: dict, task: dict, token: str, work: Path, project: Path,
         deps: bool = False, history: bool = False) -> dict:
    execution = dict(task['execution'])
    verification = dict(task['verification'])
    is_fresh, stale_reasons = freshness_details(task, work, project, _state=(data, work))
    if not is_fresh:
        verification['status'] = 'stale'
        verification['stale_reasons'] = stale_reasons
    if not history:
        execution.pop('history', None)
        verification.pop('history', None)
    result = {
        'work_id': data['work_id'], 'plan_revision': data['plan']['revision'],
        'approval': data['plan']['approval'], 'expected': token,
        'task_id': task['id'], 'title': task['title'], 'spec': task['spec'],
        'sources': data['plan']['sources'], 'execution': execution, 'verification': verification,
    }
    if deps:
        result['dependencies'] = []
        for dep in (selected(data, i) for i in task['spec']['depends_on']):
            dep_fresh, _ = freshness_details(dep, work, project, _state=(data, work))
            result['dependencies'].append({
                'id': dep['id'], 'status': dep['execution']['status'],
                'verification': dep['verification']['status'] if dep_fresh else 'stale',
            })
    return result


def main(argv=None) -> int:
    started = time.monotonic()
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    actions = ('show', 'list', 'next', 'graph', 'validate', 'authorize', 'start', 'progress', 'check', 'finish', 'block', 'verify', 'refresh', 'approve', 'revise')
    for name in actions:
        p = sub.add_parser(name)
        p.add_argument('--project', default=str(Path.cwd()), help='Project root; defaults to current directory')
        p.add_argument('--work-id', required=True)
        p.add_argument('--human', action='store_true', help='Indented JSON instead of compact JSON')
        if name == 'graph':
            p.add_argument('--format', choices=('json', 'ascii', 'mermaid'), default='json')
        elif name in ('show', 'list'):
            p.add_argument('--format', choices=('json', 'slim'), default='json')
        if name in ('show', 'start', 'progress', 'check', 'finish', 'block', 'verify'):
            p.add_argument('task_id')
        if name in ('start', 'progress', 'check', 'finish', 'block', 'verify', 'refresh', 'approve', 'revise'):
            p.add_argument('--expected', required=True, help='SHA-256 returned by show/list/validate; prevents lost updates')
            p.add_argument('--authorization', required=(name != 'approve'), help='Project-relative host/reviewer authorization JSON')
        if name == 'authorize':
            p.add_argument('--skill', required=True,
                           choices=('devflow-development-implement', 'devflow-quality-verify', 'devflow-development-tasks', 'reviewer'))
            p.add_argument('--actor', required=True, help='Human authorizer or reviewer identity')
            p.add_argument('--note', required=True, help='Explicit authorization note')
            p.add_argument('--task-id', action='append', default=[], help='Specific task ID(s); defaults to all tasks in plan')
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
            p.add_argument('--result', choices=('passed', 'failed', 'blocked'), default='passed')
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
        if args.action in ('show', 'list', 'next', 'graph', 'validate'):
            if args.action == 'show':
                result = view(data, selected(data, args.task_id), token, work, project, args.with_deps, args.history)
            elif args.action == 'next':
                result = next_ready_task(data, work, project, token)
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
            skill_ops = {
                'devflow-development-implement': ['start', 'progress', 'check', 'finish', 'block'],
                'devflow-quality-verify': ['verify', 'refresh'],
                'devflow-development-tasks': ['revise'],
                'reviewer': ['approve'],
            }
            target_tasks = list(args.task_id) if args.task_id else [t['id'] for t in data['tasks']]
            known_ids = {t['id'] for t in data['tasks']}
            for tid in target_tasks:
                if tid not in known_ids:
                    raise ValueError('Unknown task_id for authorization: ' + tid)
            if not args.task_id and args.skill in ('devflow-development-tasks', 'devflow-quality-verify'):
                target_tasks.append('*')
            ev_dir = work / 'evidence'
            if ev_dir.is_symlink():
                raise ValueError('Unsafe evidence directory symlink')
            ev_dir.mkdir(parents=True, exist_ok=True)
            tag = uuid.uuid4().hex[:8]
            note_path = ev_dir / f'auth-note-{tag}.txt'
            atomic(note_path, f'actor: {args.actor}\nskill: {args.skill}\nnote: {args.note}\n'.encode('utf-8'))
            auth_obj = {
                'work_id': args.work_id,
                'plan_revision': data['plan']['revision'],
                'tasks': target_tasks,
                'skill': args.skill,
                'operations': skill_ops[args.skill],
                'authority': f'explicit user authorization ({args.skill})',
                'actor': args.actor,
                'evidence': note_path.relative_to(project).as_posix(),
            }
            if args.pr_url:
                auth_obj['pr_url'] = args.pr_url
            if args.git_ref:
                auth_obj['git_ref'] = args.git_ref
            auth_path = ev_dir / f'auth-{args.skill.split("-")[-1]}-{tag}.json'
            atomic(auth_path, (json.dumps(auth_obj, indent=2) + '\n').encode('utf-8'))
            result = {
                'status': 'AUTHORIZED',
                'work_id': args.work_id,
                'skill': args.skill,
                'tasks': target_tasks,
                'expected': token,
                'authorization_path': auth_path.relative_to(project).as_posix(),
                'evidence_path': note_path.relative_to(project).as_posix(),
            }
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
                if not args.actor or not args.note:
                    raise ValueError('task approve requires --authorization FILE or both --actor and --note')
                ev_dir = work / 'evidence'
                if ev_dir.is_symlink():
                    raise ValueError('Unsafe evidence directory symlink')
                ev_dir.mkdir(parents=True, exist_ok=True)
                tag = uuid.uuid4().hex[:8]
                dec_path = ev_dir / f'approval-decision-{tag}.txt'
                atomic(dec_path, f'actor: {args.actor}\nnote: {args.note}\n'.encode('utf-8'))
                auth_obj = {
                    'work_id': args.work_id, 'plan_revision': data['plan']['revision'],
                    'tasks': [t['id'] for t in data['tasks']], 'skill': 'reviewer',
                    'operations': ['approve'], 'authority': 'recorded reviewer decision',
                    'actor': args.actor, 'evidence': dec_path.relative_to(project).as_posix(),
                }
                if args.pr_url:
                    auth_obj['pr_url'] = args.pr_url
                if args.git_ref:
                    auth_obj['git_ref'] = args.git_ref
                auth_path = ev_dir / f'approval-{tag}.json'
                atomic(auth_path, (json.dumps(auth_obj, indent=2) + '\n').encode('utf-8'))
                auth_ref = auth_path.relative_to(project).as_posix()

            eval_ref = getattr(args, 'receipt', None)
            if args.action == 'verify' and getattr(args, 'from_report', False):
                task_cur = selected(data, args.task_id)
                auth_obj = authorize(data, args.task_id, project, auth_ref, 'verify', VERIFY)
                report_path = local(work, 'verification-report.md', True)
                if args.result == 'passed':
                    from ..validators.artifacts import check_work_artifacts
                    rep_blocks = [
                        f for f in check_work_artifacts(project, args.work_id)
                        if f['severity'] == 'MUST_BLOCK' and f['path'].endswith('/verification-report.md')
                    ]
                    if rep_blocks:
                        raise ValueError('Cannot verify passed: ' + '; '.join(f['message'] for f in rep_blocks))
                ev_list = []
                if not 1 <= len(args.evidence) <= MAX_FRESHNESS_ENTRIES:
                    raise ValueError('Provide bounded independent evidence paths')
                report_bytes = read_evidence(report_path)
                remaining = MAX_FRESHNESS_TOTAL_BYTES - len(report_bytes)
                for ev_rel in args.evidence:
                    ev_file = local(work, ev_rel, True)
                    observed, size = file_digest(ev_file, min(remaining, MAX_EVIDENCE_BYTES))
                    remaining -= size
                    ev_list.append({'path': ev_rel, 'sha256': observed})
                ac_status = 'PASS' if args.result == 'passed' else 'FAIL' if args.result == 'failed' else 'BLOCKED'
                eval_obj = {
                    'work_id': args.work_id, 'task_id': args.task_id,
                    'revision': task_cur['execution']['revision'],
                    'actor': auth_obj['actor'], 'independent_from': task_cur['execution'].get('actor'),
                    'result': args.result, 'report': 'verification-report.md',
                    'report_sha256': digest(report_bytes),
                    'evidence': ev_list,
                    'ac': {ac_id: ac_status for ac_id in task_cur['spec']['ac']},
                    'findings': args.findings or 'Independent verification evaluated against verification-report.md.',
                }
                ev_dir = work / 'evidence'
                if ev_dir.is_symlink():
                    raise ValueError('Unsafe evidence directory symlink')
                ev_dir.mkdir(parents=True, exist_ok=True)
                eval_path = ev_dir / f'evaluation-auto-{uuid.uuid4().hex[:8]}.json'
                atomic(eval_path, (json.dumps(eval_obj, indent=2) + '\n').encode('utf-8'))
                eval_ref = eval_path.relative_to(project).as_posix()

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
                run_receipt = run_check_command(project, work, task_cur, cmd, args.run_id, args.timeout)

            def operation(current):
                if args.action == 'verify':
                    if not eval_ref:
                        raise ValueError('task verify requires --receipt FILE or --from-report')
                    verify(current, args.task_id, project, work, auth_ref, eval_ref)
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
                result['task'] = view(data, selected(data, args.task_id), token, work, project)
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
                rendered = '\n'.join(lines)
        else:
            rendered = json.dumps(result, indent=2 if args.human else None,
                                  separators=None if args.human else (',', ':'), ensure_ascii=False)
        print(rendered)
        log_telemetry(project_arg, 'task ' + args.action, EXIT_OK, started, len(rendered.encode('utf-8')))
        return EXIT_OK
    except (ValueError, OSError, KeyError, TypeError, RecursionError) as exc:
        payload = classify_error(exc)
        rendered = json.dumps(payload, ensure_ascii=False, separators=(',', ':'))
        print(rendered)
        log_telemetry(project_arg, 'task ' + getattr(args, 'action', 'unknown'), EXIT_ERROR, started, len(rendered.encode('utf-8')))
        return EXIT_ERROR


if __name__ == '__main__':
    raise SystemExit(main())
