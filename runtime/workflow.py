"""Read-only engineering work preflight. No skill invocation, code execution or approval.

Combines existing artifact validation, source freshness, and declared dependency impact.
Python 3.9+; emits machine-readable, evidence-limited diagnostics.
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for directory in (HERE, HERE / 'validators', HERE / 'context_harness', HERE / 'assurance'):
    sys.path.insert(0, str(directory))

from common import valid_identifier, document_status, markdown_has_content
from context_sources import safe_file, read_source, git_snapshot
from validate_artifacts import check, stage_omissions, STAGES
from common import resolve_feature_workspace

MODES = ('quick', 'standard', 'high-risk')


def preflight(project, work_id, mode='standard', expected_sources=None, changed_files=None,
              changed_ids=None, base_revision=None):
    """Non-mutating preflight; caller must review unknown/undeclared dependencies."""
    if not valid_identifier(work_id):
        raise ValueError('Invalid work identifier')
    if mode not in MODES:
        raise ValueError('Invalid workflow mode')
    project = Path(project).resolve()
    expected_sources = expected_sources or {}
    changed_files = changed_files or []
    changed_ids = changed_ids or []
    if not isinstance(expected_sources, dict) or len(expected_sources) > 128:
        raise ValueError('Expected sources must be a mapping of at most 128 paths to SHA-256 digests')
    if not isinstance(changed_files, list) or not isinstance(changed_ids, list):
        raise ValueError('Change selectors must be arrays')
    workspace = resolve_feature_workspace(project, work_id)
    stages = []
    blockers = []
    omissions = {}
    try:
        planning, _ = read_source(project, (workspace / 'requirements.md').relative_to(project).as_posix())
        omissions = stage_omissions(project, planning)
    except (OSError, ValueError, TypeError):
        # No omission is accepted from an unreadable or invalid declaration.
        blockers.append('Stage applicability unavailable; review canonical requirements')
    for name in STAGES:
        locator = (workspace / name).relative_to(project).as_posix()
        file = safe_file(project, locator, False)
        if not file.is_file():
            status = 'MISSING'
        elif name.endswith('.md'):
            try:
                content, _ = read_source(project, locator)
                status = ('UNFINISHED' if document_status(content) in ('NOT_STARTED', 'STARTER')
                          or not markdown_has_content(content) else 'PRESENT_AS_CHECKED')
            except (OSError, ValueError):
                status = 'UNKNOWN'
        else:
            status = 'PRESENT_AS_CHECKED'  # Parsing and authorization require canonical task validator.
        entry = {'artifact': locator, 'state': status, 'applicability': 'REVIEW_REQUIRED'}
        if status == 'MISSING' and name in omissions:
            entry['applicability'] = 'OMISSION_DECLARED_AS_CHECKED'
            entry['omission'] = omissions[name]
        stages.append(entry)
    # Do not assume all stage records are mandatory in any workflow mode.
    # The existing artifact validator understands the authoritative applicability declaration.
    findings = check(project, work_id)
    errors = [finding for finding in findings if finding['level'] == 'ERROR']
    warnings = [finding for finding in findings if finding['level'] == 'WARNING']
    if errors:
        blockers.append('Artifact validator reported structural errors')
    source_checks = []
    for locator, expected in sorted(expected_sources.items()):
        if not isinstance(locator, str) or not isinstance(expected, str) or not re.fullmatch(r'sha256:[a-f0-9]{64}', expected):
            raise ValueError('Expected sources require relative paths and sha256:<64 lowercase hex> digests')
        source = safe_file(project, locator, False)
        if not source.is_file():
            state, observed = 'MISSING', None
        else:
            try:
                _, observed = read_source(project, locator)
                state = 'CURRENT_AS_CHECKED' if observed == expected else 'CHANGED'
            except (ValueError, OSError):
                state, observed = 'UNKNOWN', None
        source_checks.append({'path': locator, 'expected_digest': expected,
                              'observed_digest': observed, 'state': state})
        if state != 'CURRENT_AS_CHECKED':
            blockers.append('Source requires reassessment: ' + locator + ' (' + state + ')')
    impact = None
    if changed_files or changed_ids or base_revision:
        from impact import analyze
        impact = analyze(project, work_id, changed_files, changed_ids, base_revision)
        if impact['affected'] or impact['unknown_boundaries']:
            blockers.append('Declared change impact requires engineering review')
    if mode == 'high-risk':
        blockers.append('High-risk work requires separately established human/security approvals and independent review')
    if any(s['state'] in ('UNFINISHED', 'UNKNOWN') for s in stages):
        blockers.append('Unfinished or unreadable stage artifact requires review')
    return {
        'schema': 'devflow-workflow-preflight-v1', 'status': 'REVIEW_REQUIRED' if blockers else 'STRUCTURALLY_CHECKED',
        'work_id': work_id, 'mode': mode, 'project_snapshot': git_snapshot(project),
        'artifacts': stages, 'artifact_findings': findings, 'artifact_errors': len(errors),
        'artifact_warnings': len(warnings), 'source_checks': source_checks, 'impact': impact,
        'blockers': blockers, 'unverified': [
            'Semantic correctness, code dependencies outside declared relationships and test execution are not established',
            'Host permissions, user authorization and human approval are not evaluated',
            'Declared omissions are structural observations only; review source adequacy and risk' 
        ], 'approval': 'NOT_EVALUATED', 'tests_executed': False, 'state_mutated': False,
        'next_skill_auto_invoked': False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=('preflight', 'route', 'delta-preview', 'converge'))
    parser.add_argument('--project', default='.')
    parser.add_argument('--work-id')
    parser.add_argument('--profile', choices=('quick','standard','high-risk','full'), default='standard')
    parser.add_argument('--risk', choices=('security','sensitive-data','migration','public-interface','production'), action='append', default=[])
    parser.add_argument('--expected-target', help='Previously recorded preview target digest')
    parser.add_argument('--mode', choices=MODES, default='standard')
    parser.add_argument('--expected-sources', help='JSON object of relative path: sha256:digest; never used as a write target')
    parser.add_argument('--changed-file', action='append', default=[])
    parser.add_argument('--changed-id', action='append', default=[])
    parser.add_argument('--base-revision')
    parser.add_argument('--human', action='store_true')
    args = parser.parse_args()
    try:
        from roadmap import route, delta_review, convergence
        if args.operation != 'preflight':
            if args.operation != 'route' and not args.work_id:
                raise ValueError('--work-id required')
            result = (route(args.profile, args.risk) if args.operation == 'route' else
                      delta_review(args.project, args.work_id, args.expected_target) if args.operation == 'delta-preview' else
                      convergence(args.project, args.work_id))
            print(json.dumps(result, indent=2 if args.human else None, ensure_ascii=False))
            return 2 if result.get('status') in ('REVIEW_REQUIRED','STALE_BASE') else 0
        if not args.work_id:
            raise ValueError('--work-id required')
        expected = {}
        if args.expected_sources:
            path = safe_file(args.project, args.expected_sources, True)
            if path.stat().st_size > 65536:
                raise ValueError('Source fingerprint mapping exceeds 64KiB')
            expected = json.loads(path.read_text(encoding='utf-8'))
        result = preflight(args.project, args.work_id, args.mode, expected,
                           args.changed_file, args.changed_id, args.base_revision)
        print(json.dumps(result, indent=2 if args.human else None, ensure_ascii=False))
        return 2 if result['status'] == 'REVIEW_REQUIRED' else 0
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(json.dumps({'status': 'ERROR', 'message': str(exc)}))
        return 1

if __name__ == '__main__':
    raise SystemExit(main())
