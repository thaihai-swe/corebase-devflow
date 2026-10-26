"""Host directory selection and non-destructive install planning."""
from pathlib import Path

from .engine import ContractError

DEFAULT_HOST_ROOT = '.agents'
LEGACY_HOST_ROOTS = {'codex': '.agents', 'claude': '.claude', 'cursor': '.cursor'}


def normalize_root(host: str) -> str:
    """Return a safe repository-relative host root."""
    if not isinstance(host, str) or not host.strip():
        raise ContractError('Host root must be a repository-relative directory')
    if host in LEGACY_HOST_ROOTS:
        raise ContractError('Use a host root directory such as .agents or .claude')
    if Path(host).is_absolute() or '\\' in host:
        raise ContractError('Host root must be a repository-relative directory')
    path = Path(host)
    if any(part in {'', '.', '..'} for part in host.split('/')) or path.as_posix() in {'', '.'}:
        raise ContractError('Host root must not contain empty, current, or parent path segments')
    normalized = path.as_posix()
    if normalized == '.devflow' or normalized.startswith('.devflow/'):
        raise ContractError('Host root cannot use the reserved .devflow directory')
    return normalized


def skills_path(host: str) -> str:
    return (Path(normalize_root(host)) / 'skills').as_posix()


def plan(root: Path, host: str = DEFAULT_HOST_ROOT) -> dict:
    host_root = normalize_root(host)
    destination = skills_path(host_root)
    target = (root / destination).resolve()
    try:
        target.relative_to(root.resolve())
    except ValueError:
        raise ContractError('Host destination escapes project: ' + destination)
    return {'host': host_root, 'destination': destination, 'status': 'ADAPTER_PLAN_ONLY',
            'validated': False, 'notes': 'Host directory compatibility and invocation must be tested in a real host.'}
