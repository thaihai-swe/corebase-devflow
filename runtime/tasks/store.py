"""Round-trip YAML persistence with optimistic concurrency and OS file locks."""
import contextlib
import hashlib
import os
import tempfile
from pathlib import Path

from .schema import dump, local, parse, validate
from common import bounded_read


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def atomic(path, raw):
    fd, name = tempfile.mkstemp(prefix='.task-write-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


@contextlib.contextmanager
def lock(path):
    # Persistent lock file avoids inode replacement races. OS releases locks on death.
    path = path.with_name('.implementation-tasks.lock')
    if path.is_symlink():
        raise ValueError('Unsafe lock file')
    with path.open('a+b') as stream:
        if os.name == 'nt':
            import msvcrt
            if stream.tell() == 0:
                stream.write(b'0'); stream.flush()
            stream.seek(0)
            msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(stream.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            if os.name == 'nt':
                stream.seek(0); msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(stream.fileno(), fcntl.LOCK_UN)


def load(path, project):
    local(path.parent, path.name, True)
    # Bound the read itself, including files that grow after the size check.
    if path.stat().st_size > 2_000_000:
        raise ValueError('Task file exceeds 2 MB; move detailed data to evidence/')
    raw = bounded_read(path, 2_000_001)
    data = validate(parse(raw), path.parent, project)
    return data, digest(raw)


def load_work(project, work_id):
    """Resolve the canonical work plan without creating a task artifact."""
    from validators.validate_artifacts import resolve_feature_workspace
    project = Path(project).resolve()
    work = resolve_feature_workspace(project, work_id)
    path = local(work, 'implementation-tasks.yaml')
    if not path.is_file():
        return None, None, work
    data, token = load(path, project)
    if data['work_id'] != work_id:
        raise ValueError('Task work ID mismatch')
    return data, token, work


def mutate(path, project, expected, operation):
    with lock(path):
        data, current = load(path, project)
        if expected != current:
            raise ValueError('Concurrent update conflict: reload task and retry with current --expected digest')
        before = dump(data)
        operation(data)
        validate(data, path.parent, project)
        # Detect external editors that do not honor the runtime lock.
        if digest(path.read_bytes()) != current:
            raise ValueError('Concurrent external edit detected; no task update applied')
        raw = dump(data)
        if raw != before:
            atomic(path, raw)
        return data, digest(path.read_bytes())
