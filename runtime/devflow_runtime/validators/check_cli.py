"""Structural work and documentation checks with optional diagnostic projections."""
from __future__ import annotations

import argparse
import json
import re
import time
from pathlib import Path

from ..workflow.workspace import resolve_work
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


def _check_result(base, findings, strict, **fields):
    counts = {MUST_BLOCK: 0, SHOULD_WARN: 0, 'INFO': 0}
    for finding in findings:
        counts[finding['severity']] += 1
    blocked = counts[MUST_BLOCK] or (strict and counts[SHOULD_WARN])
    return {
        'schema': 'devflow-check', **fields,
        'status': 'REVIEW_REQUIRED' if blocked else 'STRUCTURALLY_CHECKED',
        'project_snapshot': git_snapshot(base), 'counts': counts, 'findings': findings,
        'approval': 'NOT_EVALUATED', 'tests_executed': False, 'state_mutated': False,
        'next_skill_auto_invoked': False,
    }


def run_check_docs(project: Path | str, *, strict: bool = False, check_okf: bool = False, knowledge_map=False, scope=(), team=None) -> dict:
    base = Path(project).resolve()
    from ..knowledge import KnowledgeMap
    knowledge = KnowledgeMap(base, scope, team) if knowledge_map else None
    findings = check_docs(base, check_okf=check_okf, knowledge=knowledge)
    if knowledge:
        findings.extend(knowledge.findings)
    result = _check_result(base, findings, strict, scope='docs')
    if knowledge:
        result['knowledge_map'] = knowledge.result
    return result


def run_check(project: Path | str, work_id: str, *, strict: bool = False,
              include_docs: bool = False, check_okf: bool = False,
              milestone_id: str | None = None, include_impact: bool = False,
              include_delta: bool = False, include_trace: bool = False, include_spec: bool = False, expected_sources: dict | None = None,
              changed_files=(), changed_ids=(), base_revision: str | None = None) -> dict:
    if not valid_identifier(work_id):
        raise ValueError('Invalid work identifier')
    base = Path(project).resolve()
    trace = [] if include_trace else None
    review = {} if include_spec else None
    findings = check_work_artifacts(base, work_id, milestone_id, trace=trace, spec=include_spec, review=review)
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
        work = resolve_work(base, work_id)
        req_file = work / 'requirements.md'
        if req_file.is_file():
            delta = delta_preview(base, work_id, read_source(base, req_file.relative_to(base).as_posix())[0])
            if delta.get('status') not in ('NOT_DECLARED', 'PREVIEW_ONLY', 'MATCHES_PREVIEW_AS_CHECKED'):
                findings.append({'severity': MUST_BLOCK, 'code': 'DELTA_REVIEW', 'path': req_file.relative_to(base).as_posix(),
                                 'message': 'Requirement delta requires review: ' + str(delta.get('status'))})
    if include_docs:
        findings.extend(check_docs(base, check_okf=check_okf))
    result = _check_result(base, findings, strict, work_id=work_id)
    if review:
        result['specification'] = review
    if trace is not None:
        result['task_trace'] = trace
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
    parser.add_argument('--release', help='Review operational evidence in a release directory')
    parser.add_argument('--post-release', action='store_true', help='Also check observations after deployment')
    parser.add_argument('--docs', action='store_true', help='Check adopter docs/ frontmatter, acceptance hygiene, and internal links')
    parser.add_argument('--knowledge-map', action='store_true', help='Project local source drift, links and standards with --docs')
    parser.add_argument('--team', help='Show shared and selected team knowledge')
    parser.add_argument('--scope-path', action='append', default=[], help='Filter convention pointers by project path')
    parser.add_argument('--okf', action='store_true', help='Include Open Knowledge Format (OKF v0.3) conformance checks with --docs')
    parser.add_argument('--milestone-id')
    parser.add_argument('--strict', action='store_true', help='Fail on SHOULD_WARN findings too')
    parser.add_argument('--spec', action='store_true', help='Check specification readiness and declared coverage')
    parser.add_argument('--trace', action='store_true', help='Include task AC, test, change and evidence links in work JSON')
    parser.add_argument('--impact', action='store_true', help='Include declared dependency impact analysis')
    parser.add_argument('--delta', action='store_true', help='Include living-specification delta preview check')
    parser.add_argument('--expected-sources', help='JSON object mapping relative path -> sha256:digest')
    parser.add_argument('--changed-file', action='append', default=[])
    parser.add_argument('--changed-id', action='append', default=[])
    parser.add_argument('--base-revision')
    parser.add_argument('--format', choices=('slim', 'json'), help='Slim by default; JSON for automation')
    parser.add_argument('--human', action='store_true')
    args = parser.parse_args(argv)
    if args.format is None:
        args.format = 'json' if args.trace else 'slim'
    try:
        if args.team is not None and not args.knowledge_map:
            raise ValueError('--team requires --knowledge-map')
        if args.scope_path and not args.knowledge_map:
            raise ValueError('--scope-path requires --knowledge-map')
        if args.knowledge_map and (not args.docs or args.work_id):
            raise ValueError('--knowledge-map requires --docs without --work-id')
        if args.spec and not args.work_id:
            raise ValueError('--spec requires --work-id')
        if args.trace and (not args.work_id or args.format != 'json'):
            raise ValueError('--trace requires --work-id and JSON output')
        if args.post_release and not args.release:
            raise ValueError('--post-release requires --release')
        if args.release:
            from .release import check_release
            if any((args.work_id, args.docs, args.delta, args.impact, args.expected_sources, args.okf,
                    args.milestone_id, args.changed_file, args.changed_id, args.base_revision)):
                raise ValueError('Review release evidence separately from work and documentation')
            base = Path(args.project).resolve()
            findings, digest = check_release(base, args.release, args.post_release)
            result = _check_result(base, findings, args.strict, release=args.release, digest=digest,
                                   post_release=args.post_release, evidence_verified=False)
        elif args.docs and not args.work_id:
            result = run_check_docs(args.project, strict=args.strict, check_okf=args.okf,
                                    knowledge_map=args.knowledge_map, scope=args.scope_path, team=args.team)
        elif args.work_id:
            expected = bounded_json(safe_file(args.project, args.expected_sources, True), 65_536) if args.expected_sources else None
            result = run_check(
                args.project, args.work_id, strict=args.strict, milestone_id=args.milestone_id,
                include_docs=args.docs, check_okf=args.okf,
                include_impact=args.impact, include_trace=args.trace, include_spec=args.spec, include_delta=args.delta, expected_sources=expected,
                changed_files=args.changed_file, changed_ids=args.changed_id, base_revision=args.base_revision,
            )
        else:
            raise ValueError('Provide --work-id, --docs, or both')
        if args.format == 'slim':
            c = result['counts']
            lines = [f'# devflow-check | status={result["status"]} | blocks={c[MUST_BLOCK]} warns={c[SHOULD_WARN]} info={c["INFO"]}']
            if 'knowledge_map' in result:
                graph = result['knowledge_map']
                lines.append(f'documents={len(graph["documents"])} edges={len(graph["edges"])}')
                for row in graph.get('corrections', []):
                    lines.append(f"{row['record']} | {row['use']} | repeats={row['repeats']}/{row['opportunities']}")
                for row in graph['standards']:
                    lines.append(f'{row["id"]} | {row["use"]} | {row["source"]} | {row["freshness"]}')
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
        payload = classify_error(exc, 'check')
        rendered = json.dumps(payload, ensure_ascii=False, separators=(',', ':'))
        print(rendered)
        log_telemetry(args.project, 'check', EXIT_ERROR, started, len(rendered.encode('utf-8')))
        return EXIT_ERROR


if __name__ == '__main__':
    raise SystemExit(main())
