"""Capture bounded check results without mutating the task ledger."""
from __future__ import annotations
import datetime
import uuid
from pathlib import Path
from ..commands import bounded_command
from ..common import valid_identifier
from ..limits import MAX_EVIDENCE_BYTES
from .schema import local
from .store import atomic, digest
from .evidence import scope_digest, snapshot

RESERVATION = b'Check reserved; execution evidence not finalized.\n'


def run_check_command(project: Path | str, work: Path, task: dict, command: list[str],
                      run_id: str | None = None, timeout: int = 120) -> dict:
    """Execute an authorized non-shell command, capture log, and build a check receipt."""
    import platform
    import shlex
    from ..context.sources import redact, redact_command

    if not isinstance(command, list) or not command or not all(isinstance(arg, str) for arg in command) or not command[0]:
        raise ValueError('Provide a command after -- for task check --run')
    if Path(command[0]).name.lower() in ('sh', 'bash', 'zsh', 'fish', 'cmd', 'cmd.exe', 'powershell', 'pwsh'):
        raise ValueError('Direct shell execution is unsupported; pass the test executable directly')
    if any(any(tok in arg for tok in ('\x00', '\n', '`', '$(', '&&', '||', ';', '>', '<')) for arg in command):
        raise ValueError('Shell metacharacters are unsupported in task check --run')
    if type(timeout) is not int or not 1 <= timeout <= 600:
        raise ValueError('Timeout must be 1..600 seconds')
    cid = run_id or ('RUN-' + uuid.uuid4().hex[:8].upper())
    if not valid_identifier(cid):
        raise ValueError('Invalid run ID')
    snap_digest = scope_digest(snapshot(task, project))
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat().replace('+00:00', 'Z')
    log_rel = f'evidence/{cid}.log'
    log_path = local(work, log_rel)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with log_path.open('xb') as reserved:
            reserved.write(RESERVATION)
    except FileExistsError as exc:
        raise ValueError('Check evidence already exists; use a new run ID') from exc
    outcome, exit_code = 'BLOCKED', None
    try:
        capture = bounded_command(command, project, timeout=timeout, maximum=MAX_EVIDENCE_BYTES, merge=True)
        exit_code, reason = capture.exit_code, capture.interruption
        output = capture.stdout.decode('utf-8', errors='replace')
        if reason is None:
            try:
                if scope_digest(snapshot(task, project)) != snap_digest:
                    reason = 'TASK_SCOPE_CHANGED'
            except (ValueError, OSError):
                reason = 'TASK_SCOPE_UNAVAILABLE'
        if reason is None:
            outcome = 'PASS' if exit_code == 0 else 'FAIL'
    except OSError:
        reason, output = 'COMMAND_UNAVAILABLE', ''
    message = (f'interruption={reason}\n' if reason else '') + (output or f'exit_code={exit_code}\n')
    raw = redact(message).encode('utf-8')[:MAX_EVIDENCE_BYTES].decode('utf-8', errors='ignore').encode('utf-8')
    atomic(log_path, raw)
    return {
        'id': cid,
        'command': shlex.join(redact_command(command)),
        'exit_code': exit_code,
        'result': outcome,
        'revision': snap_digest,
        'scope_sha256': snap_digest,
        'environment': f'{platform.system()} Python {platform.python_version()}',
        'timestamp': timestamp,
        'evidence': log_rel,
        'sha256': digest(raw),
    }
