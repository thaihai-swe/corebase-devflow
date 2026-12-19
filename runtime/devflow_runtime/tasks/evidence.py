"""Bounded scope snapshots and original evidence integrity."""
from __future__ import annotations
import hashlib
import json
import os
import re
from pathlib import Path
from ..common import bounded_read
from ..limits import MAX_EVIDENCE_BYTES, MAX_SNAPSHOT_ENTRIES, MAX_SNAPSHOT_FILES, MAX_SNAPSHOT_FILE_BYTES, MAX_SNAPSHOT_TOTAL_BYTES
from ..limits import MAX_FRESHNESS_ENTRIES
from .schema import local, shape, text
from .store import digest


def evaluation_entries(evaluation: dict) -> list[dict]:
    """Validate independent evidence before resolving paths or computing freshness."""
    entries = evaluation.get('evidence') if isinstance(evaluation, dict) else None
    if not isinstance(entries, list) or not 1 <= len(entries) <= MAX_FRESHNESS_ENTRIES:
        raise ValueError('Independent evaluation requires recorded evidence')
    for entry in entries:
        shape(entry, ('path', 'sha256'))
        text(entry['path'], 'evidence.path')
        text(entry['sha256'], 'evidence.sha256')
    return entries


def snapshot(task: dict, project: Path | str) -> dict:
    refs = set(task['execution']['changed_files'])
    base = Path(project).resolve()
    visited = 0
    for target in task['spec']['targets']:
        path = local(base, target)
        if not path.is_dir():
            refs.add(target)
            continue
        pending = [path]
        while pending:
            with os.scandir(pending.pop()) as children:
                for child in children:
                    visited += 1
                    if visited > MAX_SNAPSHOT_ENTRIES:
                        raise ValueError('Target traversal limit exceeded; narrow task targets')
                    if child.is_symlink():
                        raise ValueError('Symlink in scoped target: ' + child.path)
                    if child.is_dir(follow_symlinks=False):
                        pending.append(child.path)
                    elif child.is_file(follow_symlinks=False):
                        refs.add(Path(child.path).relative_to(base).as_posix())
                        if len(refs) > MAX_SNAPSHOT_FILES:
                            raise ValueError('Target scope exceeds file limit; narrow task targets')
    if len(refs) > MAX_SNAPSHOT_FILES:
        raise ValueError('Target scope exceeds file limit; narrow task targets')
    result, remaining = {}, MAX_SNAPSHOT_TOTAL_BYTES
    for ref in sorted(refs):
        path = local(base, ref)
        if not path.is_file():
            result[ref] = 'MISSING'
            continue
        result[ref], consumed = file_digest(path, min(MAX_SNAPSHOT_FILE_BYTES, remaining))
        remaining -= consumed
    return result


def file_digest(path: Path, maximum: int) -> tuple[str, int]:
    def identity(st):
        return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns

    sha, size = hashlib.sha256(), 0
    with path.open('rb') as stream:
        initial = os.fstat(stream.fileno())
        if initial.st_size > maximum:
            raise ValueError('File exceeds remaining digest byte limit: ' + path.name)
        while chunk := stream.read(min(65536, maximum - size + 1)):
            size += len(chunk)
            if size > maximum:
                raise ValueError('File exceeds remaining digest byte limit: ' + path.name)
            sha.update(chunk)
        if identity(initial) != identity(os.fstat(stream.fileno())) or identity(initial) != identity(path.stat()):
            raise ValueError('File changed while hashing: ' + path.name)
    return sha.hexdigest(), size


def scope_digest(files: dict) -> str:
    return 'sha256:' + digest(json.dumps(files, sort_keys=True).encode('utf-8'))


def read_evidence(path: Path, maximum: int = MAX_EVIDENCE_BYTES) -> bytes:
    raw = bounded_read(path, maximum + 1)
    if not raw or len(raw) > maximum:
        raise ValueError('Evidence is empty or exceeds byte limit: ' + path.name)
    return raw


def check_scope(check: dict, current_scope: str) -> None:
    recorded = check.get('scope_sha256')
    if (recorded is None and check['evidence'] == f'evidence/{check["id"]}.log'
            and re.fullmatch(r'sha256:[a-f0-9]{64}', check['revision'])):
        recorded = check['revision']
    if recorded is not None and recorded != current_scope:
        raise ValueError('Passing check is stale for the current task scope; rerun the check')


def current_checks(execution: dict, revision: str) -> list[dict]:
    latest = {}
    for check in execution['checks']:
        if check['revision'] == revision:
            latest[check['command']] = check
    return list(latest.values())


def evidence(work: Path | str, check: dict, maximum: int = MAX_EVIDENCE_BYTES) -> int:
    if check['evidence'] is None:
        raise ValueError('Missing execution evidence')
    path = local(work, check['evidence'], True)
    observed, size = file_digest(path, min(maximum, MAX_EVIDENCE_BYTES))
    if not size or observed != check['sha256']:
        raise ValueError('Missing, empty or changed execution evidence: ' + check['evidence'])
    return size
