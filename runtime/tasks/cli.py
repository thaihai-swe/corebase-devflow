"""Task CLI. JSON stdout; validation/conflict errors exit 1; usage errors exit 2."""
import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from tasks.lifecycle import (VERIFY, authorize, execution_update, freshness,
                             invalidate, receipt, revise, selected, verify)
from tasks.migration import migrate
from tasks.schema import EXECUTION, local, parse
from tasks.store import load, mutate


def workspace(project, work_id):
    # Reuse the existing canonical workspace resolver in source and installed kits.
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'validators'))
    from validate_artifacts import resolve_feature_workspace
    return resolve_feature_workspace(project, work_id)


def view(data, task, token, work, project, deps=False, history=False):
    execution = dict(task['execution'])
    verification = dict(task['verification'])
    if not freshness(task, work, project, _state=(data, work)):
        verification['status'] = 'stale'
    if not history:
        execution.pop('history', None)
        verification.pop('history', None)
    result = {'work_id': data['work_id'], 'plan_revision': data['plan']['revision'],
              'approval': data['plan']['approval'], 'expected': token,
              'task_id': task['id'], 'title': task['title'], 'spec': task['spec'],
              'sources': data['plan']['sources'], 'execution': execution, 'verification': verification}
    if deps:
        result['dependencies'] = [{'id': dependency['id'], 'status': dependency['execution']['status'],
                                   'verification': dependency['verification']['status'] if freshness(dependency, work, project, _state=(data, work)) else 'stale'}
                                  for dependency in (selected(data, i) for i in task['spec']['depends_on'])]
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    for name in ('show', 'list', 'validate', 'start', 'progress', 'check', 'finish', 'block', 'verify', 'refresh', 'approve', 'revise', 'migrate'):
        p = sub.add_parser(name)
        p.add_argument('--project', default=str(Path.cwd()), help='Project root; defaults to current directory')
        p.add_argument('--work-id', required=True)
        p.add_argument('--human', action='store_true', help='Indented JSON instead of compact JSON')
        if name in ('show', 'start', 'progress', 'check', 'finish', 'block', 'verify'):
            p.add_argument('task_id')
        if name in ('start', 'progress', 'check', 'finish', 'block', 'verify', 'refresh', 'approve', 'revise'):
            p.add_argument('--expected', required=True, help='SHA-256 returned by show/list/validate; prevents lost updates')
            p.add_argument('--authorization', required=True, help='Project-relative host/reviewer authorization JSON')
        if name == 'show':
            p.add_argument('--with-deps', action='store_true')
            p.add_argument('--history', action='store_true')
        if name == 'list':
            p.add_argument('--status', choices=EXECUTION)
            p.add_argument('--verification-pending', action='store_true')
        if name == 'progress':
            p.add_argument('--changed-file', action='append', required=True)
        if name in ('check', 'verify'):
            p.add_argument('--receipt', required=True, help='Project-relative execution check or independent evaluation JSON')
        if name == 'finish':
            p.add_argument('--revision', required=True, help='Exact source revision including dirty-state digest where applicable')
        if name == 'block':
            p.add_argument('--reason', required=True)
        if name == 'revise':
            p.add_argument('--proposal', required=True, help='Project-relative proposed YAML; runtime validates field ownership')
        if name == 'migrate':
            mode = p.add_mutually_exclusive_group(required=True)
            mode.add_argument('--dry-run', action='store_true')
            mode.add_argument('--apply', action='store_true')
            p.add_argument('--reviewed-plan', help='Project-relative reviewed YAML mapping for ambiguous legacy data')
    args = parser.parse_args(argv)
    try:
        project = Path(args.project).resolve()
        work = workspace(project, args.work_id)
        path = local(work, 'implementation-tasks.yaml')
        if args.action == 'migrate':
            result = migrate(work, project, args.work_id, args.apply, args.reviewed_plan)
        else:
            data, token = load(path, project)
            if data['work_id'] != args.work_id:
                raise ValueError('Task file work_id differs from selected work')
            if args.action in ('show', 'list', 'validate'):
                if args.action == 'show':
                    result = view(data, selected(data, args.task_id), token, work, project, args.with_deps, args.history)
                elif args.action == 'list':
                    result = {'work_id': data['work_id'], 'expected': token, 'tasks': []}
                    for task in data['tasks']:
                        state = task['verification']['status'] if freshness(task, work, project, _state=(data, work)) else 'stale'
                        if args.status and task['execution']['status'] != args.status:
                            continue
                        if args.verification_pending and (task['execution']['status'] != 'implemented' or state == 'passed'):
                            continue
                        result['tasks'].append({'id': task['id'], 'title': task['title'],
                                                'execution': task['execution']['status'], 'verification': state})
                else:
                    result = {'status': 'VALID', 'expected': token, 'work_id': data['work_id']}
            else:
                def operation(current):
                    if args.action == 'verify':
                        verify(current, args.task_id, project, work, args.authorization, args.receipt)
                    elif args.action == 'approve':
                        for task in current['tasks']:
                            authorize(current, task['id'], project, args.authorization, 'approve', 'reviewer')
                        current['plan'].update(approval='APPROVED', approval_ref=args.authorization)
                    elif args.action == 'revise':
                        proposal = parse(local(project, args.proposal, True).read_bytes())
                        revise(current, proposal, project, work, args.authorization)
                    elif args.action == 'refresh':
                        authorize(current, '*', project, args.authorization, 'refresh', VERIFY)
                        for task in current['tasks']:
                            if not freshness(task, work, project, _state=(current, work)):
                                invalidate(task)
                    else:
                        values = {}
                        if args.action == 'check':
                            values['check'] = receipt(project, args.receipt)
                        elif args.action == 'progress':
                            values['changed_files'] = args.changed_file
                        elif args.action == 'finish':
                            values['revision'] = args.revision
                        elif args.action == 'block':
                            values['reason'] = args.reason
                        execution_update(current, args.task_id, args.action, project, work, args.authorization, **values)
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
                if hasattr(args, 'task_id'):
                    result['task'] = view(data, selected(data, args.task_id), token, work, project)
        print(json.dumps(result, indent=2 if args.human else None,
                         separators=None if args.human else (',', ':'), ensure_ascii=False))
        return 0
    except (ValueError, OSError, KeyError, TypeError, RecursionError) as exc:
        parser.exit(1, 'Task operation failed: ' + str(exc) + '\n')


if __name__ == '__main__':
    raise SystemExit(main())
