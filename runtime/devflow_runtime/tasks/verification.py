"""Reconcile the report template with the selected task and observed evidence."""
from __future__ import annotations

import re

from ..limits import MAX_EVIDENCE_BYTES, MAX_FRESHNESS_ENTRIES, MAX_FRESHNESS_TOTAL_BYTES
from .schema import local


def report_rows(text: str):
    for line in text.splitlines():
        if line.lstrip().startswith('|'):
            yield [cell.strip().strip('`') for cell in line.strip().strip('|').split('|')]


def passing_assessment(text):
    for label, expected in [('Verdict', 'passed'), ('Specification assessment', 'pass'), ('Engineering assessment', 'pass')]:
        values = re.findall(r'^[ \t]*(?:-[ \t]*)?' + label + r':[ \t]*(.*)$', text, re.M | re.I)
        if [v.strip().lower() for v in values] != [expected]:
            return False
    return True


def report_outcomes(text: str, work_id: str, task: dict, result: str, evidence_paths: set[str]) -> dict:
    from ..validators.artifacts import AC, TEST_ID, frontmatter

    meta = frontmatter(text) or {}
    if meta.get('work_id') != work_id or meta.get('task_id') != task['id']:
        raise ValueError('Report frontmatter must identify the selected work_id and task_id')
    verdicts = re.findall(r'^\s*(?:-\s*)?Verdict:\s*([^\n]+)$', text, re.M | re.I)
    if [v.strip().lower() for v in verdicts] != [result]:
        raise ValueError('Report requires one Verdict: passed, failed or blocked matching the evaluation')
    spec = task['spec']
    outcomes, tests, links = {}, {}, {}
    for row in report_rows(text):
        key = row[0]
        if key in spec['ac'] or AC.fullmatch(key):
            if len(row) != 5 or key in outcomes or row[3] not in ('PASS', 'FAIL', 'BLOCKED', 'NOT_RUN'):
                raise ValueError('Invalid or duplicate assessment row for ' + key)
            outcomes[key] = row[3]
            links[key] = {tid.strip() for tid in row[2].split(',')}
        elif key in spec['tests'] or TEST_ID.fullmatch(key):
            if len(row) != 9 or key in tests:
                raise ValueError('Invalid or duplicate test evidence row for ' + key)
            tests[key] = row
    if set(outcomes) != set(spec['ac']):
        raise ValueError('Report requires an explicit assessment row for every task AC')
    if result == 'passed':
        if not outcomes or set(outcomes.values()) != {'PASS'}:
            raise ValueError('Passed verification requires PASS for every AC')
        if not passing_assessment(text):
            raise ValueError('Verdict and both assessment axes must explicitly pass')
        if not tests or not set(spec['tests']).issubset(tests):
            raise ValueError('Missing task test evidence rows')
        covered = set()
        for tid, row in tests.items():
            acs = {ac.strip() for ac in row[1].split(',')}
            if not TEST_ID.fullmatch(tid) or row[2] != 'PASS' or not acs.issubset(outcomes):
                raise ValueError('Expected PASS linked to task ACs for ' + tid)
            if row[7] != task['execution']['revision'] or row[8] not in evidence_paths:
                raise ValueError('Test revision or evidence does not match evaluation: ' + tid)
            if tid in spec['tests']:
                covered.update(acs)
        for ac, ids in links.items():
            if any(tid not in tests or ac not in {x.strip() for x in tests[tid][1].split(',')} for tid in ids):
                raise ValueError('AC test references disagree for ' + ac)
        if covered != set(outcomes):
            raise ValueError('Every AC requires a passing task test')
    return outcomes


def from_report(data, task, work, actor, result, paths, findings):
    from .lifecycle import file_digest, read_evidence
    from .store import digest

    if not result:
        raise ValueError('task verify --from-report requires explicit --result passed|failed|blocked')
    if not 1 <= len(paths) <= MAX_FRESHNESS_ENTRIES:
        raise ValueError('Provide bounded independent evidence paths')
    report = read_evidence(local(work, 'verification-report.md', True))
    remaining = MAX_FRESHNESS_TOTAL_BYTES - len(report)
    entries = []
    for path in paths:
        observed, size = file_digest(local(work, path, True), min(remaining, MAX_EVIDENCE_BYTES))
        remaining -= size
        entries.append({'path': path, 'sha256': observed})
    return {
        'work_id': data['work_id'], 'task_id': task['id'], 'revision': task['execution']['revision'],
        'actor': actor, 'independent_from': task['execution'].get('actor'), 'result': result,
        'report': 'verification-report.md', 'report_sha256': digest(report), 'evidence': entries,
        'ac': report_outcomes(report.decode('utf-8'), data['work_id'], task, result, set(paths)),
        'findings': findings or 'Independent verification evaluated against verification-report.md.',
    }
