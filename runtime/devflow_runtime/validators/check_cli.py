"""Unified `corebase-devflow check` command replacing fragmented validation/preflight/converge/consistency commands (8.1)."""
from __future__ import annotations

import argparse
import json
import re
import time
from pathlib import Path

from ..common import bounded_json, valid_identifier
from ..context.sources import git_snapshot, read_source, safe_file
from ..errors import (
    EXIT_ERROR,
    EXIT_OK,
    EXIT_REVIEW,
    MUST_BLOCK,
    SHOULD_WARN,
    classify_error,
    log_telemetry,
)
from ..workflow.impact import analyze as impact_analyze
from ..workflow.living_specs import preview as delta_preview
from .artifacts import check_docs, check_work_artifacts


def run_check_docs(project: Path | str, *, strict: bool = False, check_okf: bool = False) -> dict:
    base = Path(project).resolve()
    findings = check_docs(base, check_okf=check_okf)
    must_blocks = [f for f in findings if f['severity'] == MUST_BLOCK]
    warns = [f for f in findings if f['severity'] == SHOULD_WARN]
    blocked = bool(must_blocks) or (strict and bool(warns))
    return {
        'schema': 'devflow-check-v2',
        'scope': 'docs',
        'status': 'REVIEW_REQUIRED' if blocked else 'STRUCTURALLY_CHECKED',
        'project_snapshot': git_snapshot(base),
        'counts': {MUST_BLOCK: len(must_blocks), SHOULD_WARN: len(warns),
                   'INFO': sum(f['severity'] == 'INFO' for f in findings)},
        'findings': findings,
        'approval': 'NOT_EVALUATED', 'tests_executed': False, 'state_mutated': False,
        'next_skill_auto_invoked': False,
    }


def run_check(project: Path | str, work_id: str, *, strict: bool = False,
              milestone_id: str | None = None, include_impact: bool = False,
              include_delta: bool = False, expected_sources: dict | None = None,
              changed_files=(), changed_ids=(), base_revision: str | None = None) -> dict:
    if not valid_identifier(work_id):
        raise ValueError('Invalid work identifier')
    base = Path(project).resolve()
    findings = check_work_artifacts(base, work_id, milestone_id)
    source_checks = []
    if expected_sources:
        for locator, expected in sorted(expected_sources.items()):
            if not isinstance(locator, str) or not isinstance(expected, str) or not re.fullmatch(r'sha256:[a-f0-9]{64}', expected):
                raise ValueError('Expected sources require relative paths and sha256:<64 hex> digests')
            p = safe_file(base, locator, False)
            if not p.is_file():
                state, obs = 'MISSING', None
            else:
                try:
                    _, obs = read_source(base, locator)
                    state = 'CURRENT_AS_CHECKED' if obs == expected else 'CHANGED'
                except (ValueError, OSError):
                    state, obs = 'UNKNOWN', None
            source_checks.append({'path': locator, 'expected_digest': expected, 'observed_digest': obs, 'state': state})
            if state != 'CURRENT_AS_CHECKED':
                findings.append({'severity': MUST_BLOCK, 'code': 'SOURCE_STALE', 'path': locator,
                                 'message': f'Source requires reassessment ({state})'})
    impact = None
    if include_impact or changed_files or changed_ids or base_revision:
        impact = impact_analyze(base, work_id, list(changed_files), list(changed_ids), base_revision)
        if impact['affected'] or impact['unknown_boundaries']:
            findings.append({'severity': SHOULD_WARN, 'code': 'IMPACT_REVIEW', 'path': 'artifacts/',
                             'message': 'Declared change impact requires engineering review'})
    delta = None
    if include_delta:
        from ..common import resolve_feature_workspace
        work = resolve_feature_workspace(base, work_id)
        req_file = work / 'requirements.md'
        if req_file.is_file():
            delta = delta_preview(base, work_id, req_file.read_text(encoding='utf-8'))
            if delta.get('status') not in ('NOT_DECLARED', 'PREVIEW_ONLY', 'MATCHES_PREVIEW_AS_CHECKED'):
                findings.append({'severity': MUST_BLOCK, 'code': 'DELTA_REVIEW', 'path': req_file.relative_to(base).as_posix(),
                                 'message': 'Requirement delta requires review: ' + str(delta.get('status'))})
    must_blocks = [f for f in findings if f['severity'] == MUST_BLOCK]
    warns = [f for f in findings if f['severity'] == SHOULD_WARN]
    blocked = bool(must_blocks) or (strict and bool(warns))
    result = {
        'schema': 'devflow-check-v2',
        'status': 'REVIEW_REQUIRED' if blocked else 'STRUCTURALLY_CHECKED',
        'work_id': work_id,
        'project_snapshot': git_snapshot(base),
        'counts': {MUST_BLOCK: len(must_blocks), SHOULD_WARN: len(warns),
                   'INFO': sum(f['severity'] == 'INFO' for f in findings)},
        'findings': findings,
        'approval': 'NOT_EVALUATED', 'tests_executed': False, 'state_mutated': False,
        'next_skill_auto_invoked': False,
    }
    if source_checks:
        result['source_checks'] = source_checks
    if impact is not None:
        result['impact'] = impact
    if delta is not None:
        result['delta'] = delta
    return result


def main(argv=None) -> int:
    started = time.monotonic()
    parser = argparse.ArgumentParser(description='Unified DevFlow structural, freshness, impact, and delta check.')
    parser.add_argument('--project', default='.')
    parser.add_argument('--work-id')
    parser.add_argument('--docs', action='store_true', help='Check adopter docs/ frontmatter, acceptance hygiene, and internal links')
    parser.add_argument('--okf', action='store_true', help='Include Open Knowledge Format (OKF v0.3) conformance checks with --docs')
    parser.add_argument('--milestone-id')
    parser.add_argument('--strict', action='store_true', help='Fail on SHOULD_WARN findings too')
    parser.add_argument('--impact', action='store_true', help='Include declared dependency impact analysis')
    parser.add_argument('--delta', action='store_true', help='Include living-specification delta preview check')
    parser.add_argument('--expected-sources', help='JSON object mapping relative path -> sha256:digest')
    parser.add_argument('--changed-file', action='append', default=[])
    parser.add_argument('--changed-id', action='append', default=[])
    parser.add_argument('--base-revision')
    parser.add_argument('--format', choices=('json', 'slim'), default='json')
    parser.add_argument('--human', action='store_true')
    args = parser.parse_args(argv)
    try:
        if args.docs and not args.work_id:
            result = run_check_docs(args.project, strict=args.strict, check_okf=args.okf)
        elif args.work_id:
            expected = bounded_json(safe_file(args.project, args.expected_sources, True), 65_536) if args.expected_sources else None
            result = run_check(
                args.project, args.work_id, strict=args.strict, milestone_id=args.milestone_id,
                include_impact=args.impact, include_delta=args.delta, expected_sources=expected,
                changed_files=args.changed_file, changed_ids=args.changed_id, base_revision=args.base_revision,
            )
            if args.docs:
                doc_findings = check_docs(args.project, check_okf=args.okf)
                result['findings'].extend(doc_findings)
                must_blocks = [f for f in result['findings'] if f['severity'] == MUST_BLOCK]
                warns = [f for f in result['findings'] if f['severity'] == SHOULD_WARN]
                result['counts'] = {MUST_BLOCK: len(must_blocks), SHOULD_WARN: len(warns),
                                    'INFO': sum(f['severity'] == 'INFO' for f in result['findings'])}
                if must_blocks or (args.strict and warns):
                    result['status'] = 'REVIEW_REQUIRED'
        else:
            raise ValueError('Provide --work-id, --docs, or both')
        if args.format == 'slim':
            c = result['counts']
            lines = [f'# devflow-check-v2 | status={result["status"]} | blocks={c[MUST_BLOCK]} warns={c[SHOULD_WARN]} info={c["INFO"]}']
            for f in result['findings']:
                lines.append(f'{f["severity"]} | {f["code"]} | {f["path"]} | {f["message"]}')
            rendered = '\n'.join(lines)
        else:
            rendered = json.dumps(result, indent=2 if args.human else None,
                                  separators=None if args.human else (',', ':'), ensure_ascii=False)
        print(rendered)
        rc = EXIT_REVIEW if result['status'] != 'STRUCTURALLY_CHECKED' else EXIT_OK
        log_telemetry(args.project, 'check', rc, started, len(rendered.encode('utf-8')))
        return rc
    except (ValueError, OSError, KeyError, TypeError) as exc:
        payload = classify_error(exc)
        rendered = json.dumps(payload, ensure_ascii=False, separators=(',', ':'))
        print(rendered)
        log_telemetry(args.project, 'check', EXIT_ERROR, started, len(rendered.encode('utf-8')))
        return EXIT_ERROR


if __name__ == '__main__':
    raise SystemExit(main())
