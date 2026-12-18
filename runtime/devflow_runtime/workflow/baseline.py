"""Read-only binding of a lightweight assessment to its reviewed inputs."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from ..common import resolve_feature_workspace, resolve_task_file
from ..context.sources import read_source, safe_file
from ..limits import MAX_SOURCE_BYTES
from ..tasks.evidence import file_digest
from ..tasks.verification import report_rows
from ..validators.artifacts import TEST_ID

MARKER = '```devflow-verification-baseline-json'
BLOCK = re.compile(r'^' + MARKER + r'\n(.*?)\n```[ \t]*$', re.M | re.S)


def observations(base, work, wid, paths, text):
    if not isinstance(paths, list) or not 1 <= len(paths) <= 128:
        raise ValueError('Declare 1–128 reviewed implementation paths')
    if any(not isinstance(path, str) for path in paths):
        raise ValueError('Invalid implementation path')
    rows = [row for row in report_rows(text) if len(row) == 9 and TEST_ID.fullmatch(row[0])]
    refs = sorted({row[8] for row in rows})
    if not 1 <= len(refs) <= 128:
        raise ValueError('Expected 1–128 local evidence files')
    remaining = 32 * 1024 * 1024

    def observe(root, ref):
        nonlocal remaining
        path = safe_file(root, ref)
        if path == work / 'verification-report.md' or (root == base and work in path.parents):
            raise ValueError('Implementation and evidence must be independent of the report')
        sha, size = file_digest(path, min(remaining, MAX_SOURCE_BYTES))
        remaining -= size
        return 'sha256:' + sha

    return {'schema': 'devflow-verification-baseline', 'work_id': wid,
            'executed_rows': 'sha256:' + hashlib.sha256(json.dumps(rows).encode()).hexdigest(),
            'requirements': observe(work, 'requirements.md'),
            'implementation': {p: observe(base, p) for p in sorted(set(paths))},
            'evidence': {ref: observe(work, ref) for ref in refs}}


def preview(project, wid, paths):
    base = Path(project).resolve()
    work = resolve_feature_workspace(base, wid)
    if resolve_task_file(work).is_file():
        raise ValueError('Use task verification for ledger-backed work')
    text, _ = read_source(base, (work / 'verification-report.md').relative_to(base).as_posix())
    data = observations(base, work, wid, paths, text)
    return {'status': 'OBSERVED_FILES_ONLY', 'approval': 'NOT_EVALUATED', 'tests_executed': False,
            'block': MARKER + '\n' + json.dumps(data, sort_keys=True, indent=2) + '\n```'}


def baseline_issue(base, work, wid, text):
    blocks = BLOCK.findall(text)
    if len(blocks) != 1 or text.count(MARKER) != 1:
        return 'Missing or ambiguous lightweight verification baseline'
    try:
        old = json.loads(blocks[0])
        if not isinstance(old, dict) or not isinstance(old.get('implementation'), dict):
            return 'Invalid lightweight verification baseline'
        if old.get('schema') == 'devflow-verification-baseline-v1':
            old['schema'] = 'devflow-verification-baseline'
        current = observations(base, work, wid, list(old['implementation']), text)
        if current != old:
            changed = [key for key in current if current[key] != old.get(key)]
            return 'Lightweight verification baseline changed: ' + ', '.join(changed or ['metadata'])
    except (OSError, ValueError, TypeError, RecursionError) as exc:
        return 'Cannot check lightweight verification baseline: ' + str(exc)
    return None
