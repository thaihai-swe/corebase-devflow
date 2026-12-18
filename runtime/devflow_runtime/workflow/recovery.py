"""Inspect interrupted writes without deleting, adopting or replaying them."""
from __future__ import annotations

import re

from ..common import project_file
from ..limits import MAX_SNAPSHOT_ENTRIES
from ..tasks.execution import RESERVATION


def recovery_findings(work, data):
    referenced = set()
    if data is None and project_file(work, 'verification-report.md').is_file():
        from ..context.sources import read_source
        from ..tasks.verification import report_rows
        from ..validators.artifacts import TEST_ID
        text, _ = read_source(work, 'verification-report.md')
        for row in report_rows(text):
            if len(row) == 9 and TEST_ID.fullmatch(row[0]) and re.fullmatch(r'evidence/[^/]+', row[8]):
                referenced.add(row[8].split('/')[1])
    for task in (data or {}).get('tasks', []):
        for section in ('execution', 'verification'):
            current = task[section]
            for record in [current, *current.get('history', [])]:
                if isinstance(record, dict):
                    for key in ('report', 'receipt'):
                        if isinstance(record.get(key), str):
                            referenced.add(record[key].split('/')[-1])
                    checks = record.get('checks')
                    for check in checks if isinstance(checks, list) else []:
                        if isinstance(check, dict) and isinstance(check.get('evidence'), str):
                            referenced.add(check['evidence'].split('/')[-1])
    issues = []
    evidence = project_file(work, 'evidence')
    for folder in (work, evidence):
        if not folder.is_dir():
            continue
        for i, path in enumerate(folder.iterdir()):
            if i >= MAX_SNAPSHOT_ENTRIES:
                issues.append({'code': 'SCAN_LIMIT', 'path': folder.name, 'blocking': True})
                break
            name = path.name
            code = None
            if name.startswith(('.task-write-', '.devflow-write-')) or name.endswith('.tmp'):
                code = 'INTERRUPTED_WRITE'
            elif folder == evidence and (name.endswith('.log') or re.fullmatch(r'(verification|evaluation)-[a-f0-9]{64}\.(md|json)', name)):
                if path.is_symlink() or not path.is_file():
                    code = 'UNSAFE_EVIDENCE'
                elif name.endswith('.log') and path.stat().st_size == len(RESERVATION):
                    with path.open('rb') as stream:
                        if stream.read(len(RESERVATION)) == RESERVATION:
                            code = 'UNFINISHED_CHECK'
                if not code and name not in referenced:
                    code = 'UNLINKED_EVIDENCE'
            if code:
                issues.append({'code': code, 'path': path.relative_to(work).as_posix(),
                               'blocking': code != 'UNLINKED_EVIDENCE'})
    return sorted(issues, key=lambda item: item['path'])
