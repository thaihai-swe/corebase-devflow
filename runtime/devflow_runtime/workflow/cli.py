"""Inspect work, propose manual activities and manage explicit workflow records."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import time

from ..context.sources import read_source, redact
from ..errors import EXIT_ERROR, classify_error, log_telemetry, status_exit_code
from .lifecycle import archive_check, archive_work, close_check
from .readiness import next_step
from .status import continuation_prompt, resume, workspace_status
from .workspace import WORK_TYPES, init_work, resolve_work, set_delta, set_omission
from .living_specs import apply_delta, preview as delta_preview
from .router import INTENTS, RISKS, SIGNALS, plan, route
from .overview import improvements, inventory


RESUME_LIMIT = 8192
DASHBOARD_LIMIT = 8192


def _append_recorded_changes(summary, changes):
    """Spend only the remaining slim budget on optional ledger paths."""
    if not changes:
        return summary
    remaining = RESUME_LIMIT - len(summary.encode())
    full = '\nrecorded_changes=' + json.dumps(changes, separators=(',', ':'))
    if len(full.encode()) <= remaining:
        return summary + full
    count = sum(len(paths) for paths in changes.values())
    notice = f'\nRecorded changes: {count} file entries across {len(changes)} tasks; full list: --format json'
    remaining -= len(notice.encode())
    if remaining < 0:
        return summary
    preview = []
    for task, paths in changes.items():
        for path in paths:
            line = f'\n{task}: {json.dumps(path)}'
            remaining -= len(line.encode())
            if remaining < 0:
                return summary + notice + ''.join(preview)
            preview.append(line)
    return summary + notice + ''.join(preview)


def _parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.set_defaults(engineering=False, prompt=False)
    operations = parser.add_subparsers(dest='operation', required=True)
    for name in ('baseline', 'inventory', 'resume', 'route', 'delta-preview', 'apply-delta', 'init-work',
                 'next', 'close-check', 'archive-check', 'archive', 'set-omission', 'set-delta', 'status', 'improvements', 'plan'):
        cmd = operations.add_parser(name, allow_abbrev=False)
        cmd.add_argument('--project', default='.')
        cmd.add_argument('--human', action='store_true')
        if name not in ('inventory', 'init-work'):
            cmd.add_argument('--work-id')
        if name in ('status', 'resume', 'route'):
            cmd.add_argument('--format', choices=('slim', 'json'), default='slim', help='Slim by default; JSON for automation')
        if name in ('status', 'close-check'):
            cmd.add_argument('--engineering', action='store_true')
        if name in ('apply-delta', 'delta-preview'):
            cmd.add_argument('--expected-target')
        if name in ('apply-delta', 'archive'):
            cmd.add_argument('--actor')
        if name in ('route', 'plan'):
            cmd.add_argument('--intent', choices=tuple(INTENTS))
            cmd.add_argument('--signal', action='append', default=[], choices=tuple(SIGNALS))
            cmd.add_argument('--risk', action='append', default=[], choices=tuple(RISKS))
        elif name == 'status':
            cmd.add_argument('--release')
        elif name == 'inventory':
            cmd.add_argument('--module')
        elif name == 'baseline':
            cmd.add_argument('--implementation', action='append', default=[])
        elif name == 'resume':
            cmd.add_argument('--prompt', action='store_true')
        elif name == 'init-work':
            cmd.add_argument('--type', dest='work_type', choices=WORK_TYPES)
            cmd.add_argument('--slug')
            cmd.add_argument('--from-incident')
        elif name == 'apply-delta':
            cmd.add_argument('--note', default='')
        elif name == 'archive':
            cmd.add_argument('--apply', action='store_true')
        elif name == 'set-omission':
            cmd.add_argument('--stage', action='append')
            cmd.add_argument('--reason')
            cmd.add_argument('--source-ref', action='append', default=[])
        elif name == 'set-delta':
            cmd.add_argument('--delta-file')
    return parser.parse_args(argv)


def _execute(args) -> dict:
    op = args.operation
    if op in ('plan', 'improvements') and args.work_id == '':
        raise ValueError('Expected a nonempty work ID')
    if args.engineering and not args.work_id:
        raise ValueError('--engineering requires status or close-check --work-id ID')
    if op == 'status' and args.release is not None and (not args.engineering or not args.release):
        raise ValueError('--release requires --engineering and a release directory name')
    if op == 'inventory' and args.module == '':
        raise ValueError('--module requires a directory')
    if op == 'route':
        result = route(risk_flags=args.risk, signals=args.signal, intent=args.intent,
                       project=args.project, work_id=args.work_id)
    elif op == 'inventory':
        result = inventory(args.project, args.module)
    elif op == 'plan':
        result = plan(args.project, args.work_id, args.intent, args.signal, args.risk)
    elif op == 'improvements':
        result = improvements(workspace_status(args.project, args.work_id))
    elif op == 'status':
        result = workspace_status(args.project, args.work_id, engineering=args.engineering, release=args.release)
    elif op == 'init-work':
        if not args.work_type or not args.slug:
            raise ValueError('workflow init-work requires --type FEAT|BUG|EN and --slug NAME')
        result = init_work(args.project, args.work_type, args.slug, from_incident=args.from_incident)
    else:
        if not args.work_id:
            raise ValueError('--work-id required')
        if op == 'baseline':
            from .baseline import preview
            result = preview(args.project, args.work_id, args.implementation)
        elif op == 'resume':
            result = resume(args.project, args.work_id)
        elif op == 'delta-preview':
            work = resolve_work(args.project, args.work_id)
            rel = (work / 'requirements.md').relative_to(Path(args.project).resolve()).as_posix()
            text, _ = read_source(args.project, rel)
            result = delta_preview(args.project, args.work_id, text, args.expected_target)
            result.pop('_revised_text', None)
        elif op == 'apply-delta':
            if not args.actor:
                raise ValueError('workflow apply-delta requires --actor NAME')
            result = apply_delta(args.project, args.work_id, args.actor, note=args.note, expected_target=args.expected_target)
        elif op == 'next':
            result = next_step(args.project, args.work_id)
        elif op == 'close-check':
            result = close_check(args.project, args.work_id, engineering=args.engineering)
        elif op == 'archive-check':
            result = archive_check(args.project, args.work_id)
        elif op == 'archive':
            if not args.actor:
                raise ValueError('workflow archive requires --actor NAME')
            result = archive_work(args.project, args.work_id, args.actor, apply=args.apply)
        elif op == 'set-omission':
            if not args.stage or not args.reason or not args.source_ref:
                raise ValueError('workflow set-omission requires --stage, --reason, and at least one --source-ref')
            result = set_omission(args.project, args.work_id, args.stage, args.reason, args.source_ref)
        else:
            if not args.delta_file:
                raise ValueError('workflow set-delta requires --delta-file PATH')
            result = set_delta(args.project, args.work_id, args.delta_file)
    return result


def _item_lines(item, git=None):
    lines = []
    ts = item.get('tasks') or {}
    lines.append(f"{item['work_id']} | {item['delivery_status']} | {item['reason']}")
    if 'total' in ts:
        lines.append(f"Implemented {ts['implemented']}/{ts['total']} | "
                     f"Verified {ts['verified_passed']}/{ts['total']} | "
                     f"Needs recheck {ts['stale']} | Blocked tasks {ts['blocked']}")
    if item['blockers']:
        lines.extend('Needs attention: ' + (issue if isinstance(issue, str) else json.dumps(issue, ensure_ascii=False))
                     for issue in item['blockers'] if issue != item['reason'])
    lines.append('Continuation: ' + item['continuation_status'])
    if item.get('action_task_id'):
        lines.append('Task: ' + item['action_task_id'])
    for key in ('task_issues', 'recovery'):
        if item.get(key):
            lines.append(key + '=' + json.dumps(item[key], separators=(',', ':')))
    if 'parallel' in item:
        parallel = item['parallel']
        lines.append(f"mapped_ac_verified={ts['mapped_acs_verified']}/{ts['mapped_acs']} | "
                     f"plan={ts['plan_approval']} | eligible_pending={parallel['eligible_pending']} | "
                     f"overlaps={len(parallel['conflicts'])}")
    if 'engineering' in item:
        report = item['engineering']
        spec = report['specification']
        total = len(spec['criteria'])
        lines.extend([
            f"spec: requirements={len(spec['requirements'])} criteria={total} "
            f"decisions={len(spec['open_decisions'])} planned={report['planned']}/{total}",
            'verification: ' + ' '.join(f'{k}={len(v)}' for k, v in report['verification'].items()),
            f"project_knowledge: changed={len(report['project_knowledge']['changed'])} "
            f"findings={len(report['project_knowledge']['findings'])}",
            f"knowledge_reconciliation={report['reconciliation']['status']}",
            f"release={report['release']['status']} | next_action={report['next_action']}",
        ])
    if git is not None:
        lines.append(f"git={git['working_tree']} | revision={git['revision']}")
        lines.append(f"delta={item.get('delta', 'UNKNOWN')}")
        for key in ('ready_tasks', 'blocked_tasks', 'recorded_checks', 'stale_tasks',
                    'recorded_blockers', 'start_receipts', 'expected'):
            if item.get(key):
                lines.append(key + '=' + json.dumps(item[key], separators=(',', ':')))
    return lines


def _dashboard(lines, items):
    """Budget complete rows after redaction. The full JSON order is unchanged."""
    ordered = sorted(items, key=lambda i: (i['delivery_status'] != 'INCONSISTENT',
                                           i['continuation_status'] != 'REVIEW_REQUIRED'))
    summary = '\n'.join(lines)
    used = len(summary.encode()) + 1  # CLI trailing newline
    rows = []
    for index, item in enumerate(ordered):
        row = redact('\n'.join(_item_lines(item)))
        notice = f'{len(items) - index} work items omitted; use --format json or --work-id ID for details.'
        used += len(row.encode()) + 1
        if used + len(notice.encode()) + 1 > DASHBOARD_LIMIT:
            rows.append(notice)
            break
        rows.append(row)
    return '\n'.join([summary, *rows])


def _render(args, result: dict) -> str:
    op = args.operation
    if args.prompt:
        rendered, overflow = continuation_prompt(result)
        if overflow:
            result['status'] = 'REVIEW_REQUIRED'
    elif op == 'route' and args.format == 'slim':
        lines = [result['starting_prompt'], *result['considerations'], *result['safeguards'].values(),
                 'Advisory only. No approval or stage omission granted.']
        rendered = redact('\n'.join(lines))
    elif op in ('status', 'resume') and args.format == 'slim':
        lines = [f'# workflow-status | active={result["work_count"]}',
                 'No action taken. Approval has not been checked.']
        if op == 'status' and not args.work_id and result['work_count']:
            summary = result['factory']
            tasks = summary['tasks']
            count = summary['active']
            stale = tasks['stale'] if tasks else 0
            lines.append(f"Work needing review: {summary['review_required']}/{count} | Stale tasks: {stale} | "
                         f"Readable ledgers: {summary['readable_ledgers']}/{count}")
            if tasks:
                lines.append(f"Verified tasks in readable ledgers: {tasks['verified_passed']}/{tasks['total']}")
                if tasks['mapped_acs']:
                    lines.append(f"Verified ledger-mapped criteria: {tasks['mapped_acs_verified']}/{tasks['mapped_acs']}")
            if summary['attention']:
                lines.append('Attention (items, overlapping): ' + ' '.join(
                    f'{key}={len(ids)}' for key, ids in summary['attention'].items()))
        items = result.get('items', [])
        dashboard = op == 'status' and not args.work_id
        if dashboard:
            return _dashboard(lines, items)
        for item in items:
            lines.extend(_item_lines(item, result.get('git')))
        rendered = redact('\n'.join(lines))
        if op == 'resume':
            rendered = _append_recorded_changes(rendered, result['items'][0].get('recorded_changes'))
        if op == 'resume' and len(rendered.encode()) > RESUME_LIMIT:
            result['status'] = 'REVIEW_REQUIRED'
            rendered = 'REVIEW_REQUIRED: resume exceeds 8 KiB; review the full continuation record before proceeding'
    else:
        rendered = json.dumps(result, indent=2 if args.human else None,
                              separators=None if args.human else (',', ':'), ensure_ascii=False)
    return rendered


def main(argv=None) -> int:
    started = time.monotonic()
    args = _parse_args(argv)
    try:
        op = args.operation
        result = _execute(args)
        rendered = _render(args, result)
        print(rendered)
        rc = status_exit_code(result)
        log_telemetry(args.project, 'workflow ' + op, rc, started, len(rendered.encode('utf-8')))
        return rc
    except (OSError, ValueError, TypeError, KeyError) as exc:
        payload = classify_error(exc, 'workflow')
        rendered = json.dumps(payload, ensure_ascii=False, separators=(',', ':'))
        print(rendered)
        log_telemetry(args.project, 'workflow ' + getattr(args, 'operation', 'unknown'), EXIT_ERROR, started, len(rendered.encode('utf-8')))
        return EXIT_ERROR


if __name__ == '__main__':
    raise SystemExit(main())
