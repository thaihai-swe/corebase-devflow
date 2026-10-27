"""Project state persistence and path helpers."""
from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
import fcntl
import functools
import hashlib
import json
import os
import tempfile


class ContractError(ValueError):
    pass


def within(root: Path, relative: str) -> Path:
    if not relative or Path(relative).is_absolute():
        raise ContractError('Only relative paths accepted')
    resolved_root = root.resolve()
    resolved_path = (resolved_root / relative).resolve()
    if not resolved_path.is_relative_to(resolved_root):
        raise ContractError('Path outside project root')
    return resolved_path


def digest(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def load(root: Path) -> dict:
    path = within(root, '.devflow/project.json')
    if not path.exists():
        raise ContractError('Project not initialized')
    return json.loads(path.read_text())


def save(root: Path, value: dict):
    destination = within(root, '.devflow/project.json')
    destination.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix='.project-', suffix='.tmp', dir=destination.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as stream:
            stream.write(json.dumps(value, indent=2, sort_keys=True) + '\n')
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, destination)
        directory = os.open(destination.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if os.path.exists(name):
            os.unlink(name)


@contextmanager
def locked(root: Path):
    # POSIX project-scoped writer lock, held across read-modify-write.
    project = within(root, '.devflow')
    project.mkdir(parents=True, exist_ok=True)
    with open(project / '.write.lock', 'a+b') as lock_file:
        fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)


def mutation(fn):
    @functools.wraps(fn)
    def wrapper(root, *args, **kwargs):
        with locked(root):
            return fn(root, *args, **kwargs)

    return wrapper
