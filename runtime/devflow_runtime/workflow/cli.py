"""Workflow CLI: route, delta-preview, init-work, next, close-check, archive-check, set-omission, set-delta."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import time

from ..common import resolve_feature_workspace
from ..context.sources import read_source
from ..errors import EXIT_ERROR, classify_error, log_telemetry, status_exit_code
from .helpers import archive_check, archive_work, close_check, init_work, next_step, resume, set_delta, set_omission, workspace_status
from .living_specs import apply_delta, preview as delta_preview
from .router import INTENTS, RISKS, SIGNALS, route
from .overview import inventory


def main(argv=None) -> int:
    started = time.monotonic()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=(
        'baseline', 'inventory', 'resume', 'route', 'delta-preview', 'apply-delta', 'init-work', 'next', 'close-check', 'archive-check', 'archive', 'set-omission', 'set-delta', 'status',
    ))
    parser.add_argument('--implementation', action='append', default=[])
    parser.add_argument('--project', default='.')
    parser.add_argument('--engineering', action='store_true', help='Review a single work item against declared criteria')
    parser.add_argument('--release', help='Include pre-release evidence for the named release folder')
    parser.add_argument('--module', help='Project-relative directory for targeted inventory')
    parser.add_argument('--work-id')
    parser.add_argument('--intent', choices=tuple(INTENTS))
    parser.add_argument('--signal', action='append', default=[], choices=tuple(SIGNALS))
    parser.add_argument('--risk', choices=tuple(RISKS),
                        action='append', default=[])
    parser.add_argument('--expected-target')
    parser.add_argument('--type', dest='work_type', choices=('FEAT', 'BUG', 'EN'))
    parser.add_argument('--slug')
    parser.add_argument('--from-incident', help='Optional project-relative incident report to seed draft requirements.md')
    parser.add_argument('--quick', action='store_true', help='Fast-track init-work: pre-seed requirements.md with technical-design.md omission')
    parser.add_argument('--actor', help='Human actor identity for apply-delta or archive')
    parser.add_argument('--note', default='', help='Optional audit note for apply-delta')
    parser.add_argument('--apply', action='store_true', help='Apply eligible archive move')
    parser.add_argument('--stage')
    parser.add_argument('--reason')
    parser.add_argument('--source-ref', action='append', default=[])
    parser.add_argument('--delta-file')
    parser.add_argument('--format', choices=('json', 'slim'), default='json')
    parser.add_argument('--human', action='store_true')
    args = parser.parse_args(argv)
    try:
        op = args.operation
        if args.engineering and (op not in ('status', 'close-check') or not args.work_id):
            raise ValueError('--engineering requires status or close-check --work-id ID')
        if args.release is not None and (op != 'status' or not args.engineering or not args.release):
            raise ValueError('--release requires --engineering and a release directory name')
        if args.module is not None and (op != 'inventory' or not args.module):
            raise ValueError('--module requires inventory and a directory')
        if args.implementation and op != 'baseline':
            raise ValueError('--implementation requires baseline')
        if (args.intent or args.signal or args.risk) and op != 'route':
            raise ValueError('--intent, --signal and --risk require route')
        if op == 'route':
            result = route(risk_flags=args.risk, signals=args.signal, intent=args.intent)
        elif op == 'inventory':
            result = inventory(args.project, args.module)
        elif op == 'status':
            result = workspace_status(args.project, args.work_id, engineering=args.engineering, release=args.release)
        elif op == 'init-work':
            if not args.work_type or not args.slug:
                raise ValueError('workflow init-work requires --type FEAT|BUG|EN and --slug NAME')
            result = init_work(args.project, args.work_type, args.slug, from_incident=args.from_incident, quick=args.quick)
        else:
            if not args.work_id:
                raise ValueError('--work-id required')
            if op == 'baseline':
                from .baseline import preview
                result = preview(args.project, args.work_id, args.implementation)
            elif op == 'resume':
                result = resume(args.project, args.work_id)
            elif op == 'delta-preview':
                work = resolve_feature_workspace(args.project, args.work_id)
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
        if op in ('status', 'resume') and args.format == 'slim':
            lines = [f'# workflow-status | active={result["work_count"]}']
            for item in result.get('items', []):
                st = item['stages']
                flags = ''.join(k[0].upper() if st.get(k) else '-' for k in ('requirements', 'design', 'tests', 'verification'))
                ts = item.get('tasks') or {}
                tstr = f'tasks={ts.get("implemented", 0)}/{ts.get("total", 0)}' if ts else 'tasks=none'
                lines.append(f'{item["work_id"]} | stages={flags} | {tstr} | stale={len(item.get("stale_tasks", []))} | {item["delivery_status"]} | {item["reason"]}')
                lines.append(f"verified={ts.get('verified_passed', 0) if ts else 'see report'} | "
                             f"blocked={ts.get('blocked', 0) if ts else len(item['blockers'])} | "
                             f"manual={item['recommended_next_manual_skill']} | approval=NOT_EVALUATED")
                if 'parallel' in item:
                    parallel = item['parallel']
                    lines.append(f"mapped_ac_verified={ts['mapped_acs_verified']}/{ts['mapped_acs']} | "
                                 f"plan={ts['plan_approval']} | eligible_pending={parallel['eligible_pending']} | "
                                 f"overlaps={len(parallel['conflicts'])} | next={item['recommended_next_manual_skill']}")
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
                if op == 'resume':
                    lines.append(f"git={result['git']['working_tree']} | revision={result['git']['revision']}")
                    lines.append(f"delta={item.get('delta', 'UNKNOWN')} | next={item.get('action_task_id')}")
                    for key in ('ready_tasks', 'blocked_tasks', 'recorded_checks', 'start_receipts',
                                'task_issues', 'recovery', 'blockers', 'expected'):
                        if item.get(key):
                            lines.append(key + '=' + json.dumps(item[key], separators=(',', ':')))
            rendered = '\n'.join(lines)
            if op == 'resume' and len(rendered.encode()) > 8192:
                result['status'] = 'REVIEW_REQUIRED'
                rendered = 'REVIEW_REQUIRED: resume exceeds slim limit; request JSON before continuing'
        else:
            rendered = json.dumps(result, indent=2 if args.human else None,
                                  separators=None if args.human else (',', ':'), ensure_ascii=False)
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
