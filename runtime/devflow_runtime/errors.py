"""Structured error codes, 3-tier severities, exit codes, and opt-in CLI telemetry."""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

# Exit codes: 0=OK, 1=ERROR, 2=CLI_USAGE (argparse), 3=REVIEW_REQUIRED/PARTIAL/BLOCKED
EXIT_OK = 0
EXIT_ERROR = 1
EXIT_USAGE = 2
EXIT_REVIEW = 3

# 3-tier finding severities
MUST_BLOCK = 'MUST_BLOCK'
SHOULD_WARN = 'SHOULD_WARN'
INFO = 'INFO'

REVIEW_STATUSES = frozenset({
    'PARTIAL', 'MISSING', 'AMBIGUOUS', 'REVIEW_REQUIRED',
    'BLOCKED', 'STALE', 'STALE_BASE', 'UNSUPPORTED', 'FAIL',
})


class DevFlowError(ValueError):
    """Structured error carrying a stable machine code and actionable remediation."""

    def __init__(self, code: str, message: str, remediation: str | None = None,
                 details: dict | None = None, exit_code: int = EXIT_ERROR):
        super().__init__(message)
        self.code = code
        self.message = message
        self.remediation = remediation
        self.details = details
        self.exit_code = exit_code

    def to_payload(self) -> dict:
        payload = {
            'status': 'ERROR',
            'error_code': self.code,
            'message': self.message,
        }
        payload.update(remediation=self.remediation or 'Inspect the reported input and retry after correction.',
                       next_skill_auto_invoked=False)
        if self.details:
            payload['details'] = self.details
        return payload


def classify_error(exc: Exception, scope='runtime') -> dict:
    payload = _classify(exc)
    payload.update(scope=scope, retryable=payload['error_code'] == 'DF_ERR_STALE_DIGEST')
    return payload


def _classify(exc: Exception) -> dict:
    """Convert any exception into a structured payload with DF_ERR_* code and hint."""
    if isinstance(exc, DevFlowError):
        return exc.to_payload()
    msg = str(exc)
    lower = msg.lower()
    code, hint = 'DF_ERR_INVALID_INPUT', None
    if 'concurrent update' in lower or 'expected' in lower and 'digest' in lower:
        code = 'DF_ERR_STALE_DIGEST'
        hint = 'Reload current task state with `corebase-devflow task show` and retry with the returned expected digest.'
    elif 'escape' in lower or 'symlink' in lower or 'unsafe' in lower or 'protected context path' in lower:
        code = 'DF_ERR_PATH_ESCAPE'
        hint = 'Supply a safe project-relative path without symlinks, parent traversal, or protected directories.'
    elif 'ambiguous' in lower and 'heading' in lower:
        code = 'DF_ERR_AMBIGUOUS_HEADING'
        hint = 'Inspect document structure with `context get --file PATH --outline` and pick a unique heading or line range.'
    elif 'plan is not approved' in lower or 'not approved' in lower:
        code = 'DF_ERR_UNAPPROVED_PLAN'
        hint = 'Record an authorized reviewer approval using `corebase-devflow task approve` before starting implementation.'
    elif 'stale' in lower or 'changed since' in lower:
        code = 'DF_ERR_STALE_VERIFICATION'
        hint = 'Re-inspect changed sources and run fresh verification before relying on prior evidence.'
    elif 'missing' in lower and ('role' in lower or 'binding' in lower):
        code = 'DF_ERR_MISSING_ROLE'
        hint = 'Bind the missing input role via `--source ROLE=PATH` or declare `--not-applicable ROLE` if conditional.'
    elif 'duplicate' in lower:
        code = 'DF_ERR_DUPLICATE_KEY'
        hint = 'Remove duplicate keys or identifiers from the input document.'
    elif 'schema' in lower or 'invalid' in lower:
        code = 'DF_ERR_INVALID_SCHEMA'
    payload = {'status': 'ERROR', 'error_code': code, 'error_kind': type(exc).__name__, 'message': msg}
    payload.update(remediation=hint or 'Inspect the reported input and retry after correction.', next_skill_auto_invoked=False)
    return payload


def status_exit_code(payload: dict) -> int:
    """Map result payload status to clean exit codes (0=OK, 1=ERROR, 3=REVIEW_REQUIRED)."""
    st = payload.get('status')
    if st == 'ERROR':
        return EXIT_ERROR
    if st in REVIEW_STATUSES:
        return EXIT_REVIEW
    return EXIT_OK


def log_telemetry(project: Path | str | None, command: str, exit_code: int,
                  started_monotonic: float, stdout_bytes: int) -> None:
    """Opt-in JSONL telemetry when DEVFLOW_TELEMETRY=1; writes only to disposable cache."""
    if os.environ.get('DEVFLOW_TELEMETRY') != '1' or not project:
        return
    try:
        root = Path(project).resolve()
        cache_dir = root / '.corebase-devflow' / 'cache'
        if cache_dir.is_symlink() or (root / '.corebase-devflow').is_symlink():
            return
        cache_dir.mkdir(parents=True, exist_ok=True)
        entry = {
            'timestamp': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
            'command': command,
            'exit_code': exit_code,
            'elapsed_ms': round((time.monotonic() - started_monotonic) * 1000, 2),
            'stdout_bytes': stdout_bytes,
        }
        target = cache_dir / 'cli-telemetry.jsonl'
        if target.is_symlink():
            return
        with target.open('a', encoding='utf-8') as handle:
            handle.write(json.dumps(entry, separators=(',', ':')) + '\n')
    except OSError:
        pass
