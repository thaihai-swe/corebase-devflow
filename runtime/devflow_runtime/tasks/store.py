"""Atomic task persistence with optimistic concurrency, OS file locks, and conflict diffs."""
from __future__ import annotations

import contextlib
import hashlib
import os
import time
from pathlib import Path

from ..common import atomic_write, bounded_read, resolve_feature_workspace, resolve_task_file
from ..errors import DevFlowError
from ..limits import MAX_TASK_BYTES
from .schema import dump, local, parse, validate


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def atomic(path: Path, raw: bytes) -> None:
    atomic_write(path, raw, prefix='.task-write-')


@contextlib.contextmanager
def file_lock(lock_file: Path):
    if lock_file.is_symlink() or (lock_file.exists() and not lock_file.is_file()):
        raise ValueError('Unsafe lock file')
    with lock_file.open('a+b') as stream:
        if os.name == 'nt':
            import msvcrt
            deadline = time.monotonic() + 5.0
            while True:
                stream.seek(0)
                try:
                    msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except PermissionError as exc:
                    if time.monotonic() >= deadline:
                        raise ValueError('Concurrent update in progress; retry after it finishes') from exc
                    time.sleep(0.02)
        else:
            import fcntl
            fcntl.flock(stream.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            if os.name == 'nt':
                stream.seek(0)
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(stream.fileno(), fcntl.LOCK_UN)


def load(path: Path, project: Path | str) -> tuple[dict, str]:
    local(path.parent, path.name, True)
    if path.stat().st_size > MAX_TASK_BYTES:
        raise ValueError('Task file exceeds 2 MB; move detailed data to evidence/')
    raw = bounded_read(path, MAX_TASK_BYTES + 1)
    data = validate(parse(raw), path.parent, project)
    return data, digest(raw)


def load_work(project: Path | str, work_id: str) -> tuple[dict | None, str | None, Path]:
    """Resolve the canonical work plan without creating a task artifact."""
    base = Path(project).resolve()
    work = resolve_feature_workspace(base, work_id)
    path = resolve_task_file(work)
    if not path.is_file():
        return None, None, work
    data, token = load(path, base)
    if data['work_id'] != work_id:
        raise ValueError('Task work ID mismatch')
    return data, token, work


def mutate(path: Path, project: Path | str, expected: str, operation) -> tuple[dict, str]:
    with file_lock(path.with_name('.implementation-tasks.lock')):
        data, current = load(path, project)
        if expected != current:
            summary = {
                'current_expected': current,
                'supplied_expected': expected,
                'plan_revision': data['plan']['revision'],
                'plan_approval': data['plan']['approval'],
                'task_states': {t['id']: {'execution': t['execution']['status'], 'verification': t['verification']['status']}
                                for t in data['tasks']},
            }
            raise DevFlowError(
                'DF_ERR_STALE_DIGEST',
                'Concurrent update conflict: reload task and retry with current --expected digest',
                remediation='Retry with --expected ' + current,
                details=summary,
            )
        before = dump(data)
        operation(data)
        validate(data, path.parent, project)
        if digest(path.read_bytes()) != current:
            raise DevFlowError(
                'DF_ERR_STALE_DIGEST',
                'Concurrent external edit detected; no task update applied',
                remediation='Reload task state and re-apply changes.',
            )
        raw = dump(data)
        if raw == before:
            return data, current
        if len(raw) > MAX_TASK_BYTES:
            raise ValueError('Updated task file exceeds 2 MB; move detailed data to evidence/')
        atomic(path, raw)
        return data, digest(raw)
