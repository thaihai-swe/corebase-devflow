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


def ocr_coverage_issue(text: str) -> str:
    """Reconcile declared coverage only. This cannot attest to the upstream preview or reviewer."""
    sections = re.split(r'^###[ \t]+OCR delegation review[ \t]*$', text, flags=re.M | re.I)
    if len(sections) == 1:  # Legacy reports do not carry this section.
        return ''
    if len(sections) != 2:
        return 'Expected one OCR delegation review section'
    section = re.split(r'^#{1,3}[ \t]', sections[1], maxsplit=1, flags=re.M)[0]
    statuses = re.findall(r'^-[ \t]+Review status:[ \t]*(.*)$', section, re.M | re.I)
    status = statuses[0].strip().upper() if len(statuses) == 1 else ''
    if status == 'NOT_APPLICABLE':
        reason = re.search(r'^- Applicability and rationale:[ \t]*NOT_APPLICABLE\b(.*)$', section, re.M | re.I)
        if not reason or reason[1].strip(' :—-').upper() in ('', 'UNKNOWN', 'N/A'):
            return 'Justify the documentation-only OCR exemption'
        return ''
    if status not in ('PASS', 'COMPLETE', 'COMPLETED'):
        return 'Passing verification requires completed OCR review or a justified documentation-only exemption'

    # Only the preview checklist counts. Exclusions and findings are separate tables.
    missing = ('', 'UNKNOWN', 'N/A', '—', '-')
    seen = set()
    reviewed = 0
    checklist = False
    for row in report_rows(section):
        if row[:2] == ['Path', 'Preview status']:
            checklist = True
            continue
        if row[:2] in (['Excluded path', 'Preview status'], ['Path / new-side lines', 'Finding / category']):
            checklist = False
        if not checklist or all(re.fullmatch(r':?-{3,}:?', cell) for cell in row):
            continue
        # report_rows trims a trailing empty skip reason on reviewed entries.
        if len(row) == 4:
            row.append('')
        if len(row) != 5 or not row[0] or any(value.upper() in missing for value in row[1:3]):
            return 'Every OCR entry needs a path, preview status and rule group'
        key = tuple(row[:2])
        if key in seen:
            return 'Duplicate OCR (path, status) entry'
        seen.add(key)
        if row[3].lower() == 'reviewed':
            reviewed += 1
        elif row[3].lower() != 'skipped' or row[4].upper() in missing:
            return 'Mark each OCR entry reviewed or skipped with a reason'

    total = len(seen)
    if reviewed < total and not any(
        len(row) == 4 and 'OCR' in row[0].upper() and row[3].upper() == 'WAIVED'
        and all(cell.upper() not in missing for cell in row[1:3]) for row in report_rows(text)
    ):
        return 'Skipped OCR entries require a recorded OCR waiver with reason and authority'
    for field, count in [('total_files', total), ('reviewed_files', reviewed), ('skipped_files', total - reviewed)]:
        values = re.findall(r'\b' + field + r':[ \t]*([^|\n]*)', section)
        if len(values) != 1 or values[0].strip() != str(count):
            return f'OCR {field} must match the checklist ({count})'
    rates = re.findall(r'\bcoverage_rate:[ \t]*([^|\n]*)', section)
    rate = rates[0].strip() if len(rates) == 1 else ''
    if total == 0:
        return '' if rate == 'N/A' else 'OCR coverage_rate must be N/A for zero entries'
    if not re.fullmatch(r'[0-9]{1,3}(?:\.[0-9]+)?%?', rate) or abs(float(rate.rstrip('%')) - 100 * reviewed / total) > 0.005:
        return 'OCR coverage_rate must equal reviewed_files / total_files as a percentage'
    return ''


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
    from .evidence import file_digest, read_evidence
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
