"""Project installation diagnostics (`doctor [--fix-safe]`), document lifecycle, and context comparison."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
from pathlib import Path

from .common import PROJECT_DOCUMENTS, document_placeholders, document_status, project_file
from .errors import EXIT_ERROR, EXIT_OK, INFO, MUST_BLOCK, SHOULD_WARN, classify_error, log_telemetry

STARTERS = {path: owner for path, owner in PROJECT_DOCUMENTS.values()}
MINIMAL_STARTERS = {'docs/README.md', 'docs/project/project-profile.md'}
STATES = {'NOT_STARTED', 'DRAFT', 'IN_REVIEW', 'ACCEPTED', 'BLOCKED', 'STALE', 'SUPERSEDED'}
ALLOWED = {
    'STALE': {'STALE', 'DRAFT', 'IN_REVIEW', 'BLOCKED', 'SUPERSEDED'},
    'NOT_STARTED': {'NOT_STARTED', 'DRAFT', 'BLOCKED'},
    'DRAFT': {'DRAFT', 'IN_REVIEW', 'BLOCKED', 'SUPERSEDED'},
    'IN_REVIEW': {'IN_REVIEW', 'DRAFT', 'ACCEPTED', 'BLOCKED', 'STALE', 'SUPERSEDED'},
    'ACCEPTED': {'ACCEPTED', 'IN_REVIEW', 'STALE', 'SUPERSEDED'},
    'BLOCKED': {'BLOCKED', 'DRAFT', 'IN_REVIEW', 'SUPERSEDED'},
    'SUPERSEDED': {'SUPERSEDED'},
}
_MANAGED_GITIGNORE = (
    b'# Managed by CoreBase DevFlow - ignore local environment, caches, and machine-local overrides.\n'
    b'.venv/\ncache/\nlocal.json\n__pycache__/\n*.pyc\n.*.tmp\n.devflow-*\n'
)


def finding(severity: str, code: str, path: str, detail: str) -> dict:
    return {'severity': severity, 'code': code, 'path': path, 'detail': detail}


def doctor(root: Path | str, fix_safe: bool = False) -> tuple[list[dict], list[str]]:
    base = Path(root).resolve()
    findings, fixed = [], []
    if fix_safe:
        # Opt-in safe repairs: restore missing managed .gitignore and clear corrupt disposable cache files only.
        gi = base / '.corebase-devflow' / '.gitignore'
        if (base / '.corebase-devflow').is_dir() and not gi.exists():
            gi.write_bytes(_MANAGED_GITIGNORE)
            fixed.append('Restored .corebase-devflow/.gitignore')
        cache_dir = base / '.corebase-devflow' / 'cache'
        if cache_dir.is_dir() and not cache_dir.is_symlink():
            for p in list(cache_dir.rglob('*.json')):
                if p.is_file() and not p.is_symlink():
                    try:
                        json.loads(p.read_text(encoding='utf-8'))
                    except (ValueError, UnicodeDecodeError):
                        p.unlink()
                        fixed.append('Removed corrupt disposable cache file: ' + p.relative_to(base).as_posix())

    manifest = project_file(base, '.corebase-devflow/manifest.json', False)
    if not manifest.is_file():
        findings.append(finding(MUST_BLOCK, 'MISSING_RUNTIME', '.corebase-devflow', 'No central manifest'))
    else:
        try:
            data = json.loads(manifest.read_text(encoding='utf-8'))
            owned = data['shared']['files']
            hosts = data['hosts']
            if not hosts:
                findings.append(finding(SHOULD_WARN, 'NO_HOSTS', '.corebase-devflow/manifest.json', 'No registered skill hosts'))
            for relative, expected in owned.items():
                try:
                    p = project_file(base, relative, True)
                except ValueError as exc:
                    findings.append(finding(MUST_BLOCK, 'MISSING_MANAGED', relative, str(exc)))
                    continue
                if hashlib.sha256(p.read_bytes()).hexdigest() != expected:
                    findings.append(finding(MUST_BLOCK, 'MODIFIED_MANAGED', relative, 'Managed digest differs'))
            for record in hosts.values():
                for relative, expected in record['files'].items():
                    try:
                        p = project_file(base, relative, True)
                    except ValueError as exc:
                        findings.append(finding(MUST_BLOCK, 'MISSING_SKILL', relative, str(exc)))
                        continue
                    if hashlib.sha256(p.read_bytes()).hexdigest() != expected:
                        findings.append(finding(MUST_BLOCK, 'MODIFIED_SKILL', relative, 'Managed digest differs'))
        except (ValueError, KeyError, TypeError) as exc:
            findings.append(finding(MUST_BLOCK, 'BAD_MANIFEST', '.corebase-devflow/manifest.json', str(exc)))

    version_file = base / '.corebase-devflow' / 'VERSION'
    if version_file.is_file():
        findings.append(finding(INFO, 'INSTALLED_VERSION', '.corebase-devflow/VERSION', version_file.read_text(encoding='utf-8').strip()))
    for rel in STARTERS:
        try:
            p = project_file(base, rel, False)
        except ValueError as exc:
            findings.append(finding(MUST_BLOCK, 'BAD_STARTER_PATH', rel, str(exc)))
            continue
        if not p.is_file():
            if rel in MINIMAL_STARTERS:
                findings.append(finding(SHOULD_WARN, 'MISSING_STARTER', rel, 'Core starter not initialized'))
            else:
                findings.append(finding(INFO, 'OPTIONAL_STARTER_UNINITIALIZED', rel, 'Optional foundation not initialized yet'))
        elif document_status(p.read_text(encoding='utf-8', errors='replace')) == 'NOT_STARTED':
            findings.append(finding(INFO, 'NOT_STARTED', rel, 'No engineering work claimed'))
    return findings, fixed


def lifecycle(root: Path | str, requested=None, proposed=None, authority=None) -> tuple[list[dict], list[dict]]:
    base = Path(root).resolve()
    results, changes = [], []
    names = [requested] if requested else list(STARTERS)
    for name in names:
        try:
            path = project_file(base, name, required=True)
        except ValueError as exc:
            results.append(finding(MUST_BLOCK, 'MISSING_OR_UNSAFE', name, str(exc)))
            continue
        text = path.read_text(encoding='utf-8', errors='replace')
        current = document_status(text)
        if current not in STATES:
            results.append(finding(MUST_BLOCK, 'INVALID_STATUS', name, str(current)))
            continue
        if 'Owner: ' + STARTERS.get(name, '') not in text and name in STARTERS:
            results.append(finding(SHOULD_WARN, 'OWNER_MISMATCH', name, 'Declared owner differs from canonical starter owner'))
        if current == 'ACCEPTED' and ('NOT_APPROVED' in text or document_placeholders(text)):
            results.append(finding(MUST_BLOCK, 'UNSUPPORTED_ACCEPTANCE', name, 'Accepted starter contains placeholders or NOT_APPROVED'))
        if proposed:
            if proposed not in STATES or proposed not in ALLOWED[current]:
                results.append(finding(MUST_BLOCK, 'INVALID_TRANSITION', name, f'{current} -> {proposed}'))
            elif proposed == 'ACCEPTED' and not authority:
                results.append(finding(MUST_BLOCK, 'MISSING_AUTHORITY', name, 'Acceptance requires independent recorded reviewer identity'))
            elif proposed == 'ACCEPTED' and ('NOT_APPROVED' in text or document_placeholders(text)):
                results.append(finding(MUST_BLOCK, 'UNSUPPORTED_ACCEPTANCE', name, 'Resolve template placeholders before proposing acceptance'))
            else:
                changes.append({'path': name, 'from': current, 'proposed': proposed, 'applied': False})
    return results, changes


def main(argv=None) -> int:
    started = time.monotonic()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', default='.')
    sub = parser.add_subparsers(dest='operation', required=True)
    d = sub.add_parser('doctor')
    d.add_argument('--project', default=None)
    d.add_argument('--fix-safe', action='store_true', help='Opt-in safe repairs for managed .gitignore and corrupt disposable caches')
    lc = sub.add_parser('lifecycle')
    lc.add_argument('--project', default=None)
    lc.add_argument('--file')
    lc.add_argument('--propose')
    lc.add_argument('--authority')
    args = parser.parse_args(argv)
    if args.project is None:
        args.project = '.'
    try:
        if args.operation == 'doctor':
            findings, fixed = doctor(args.project, fix_safe=args.fix_safe)
            extras = {'fixed': fixed} if fixed else {}
        else:
            findings, proposals = lifecycle(args.project, args.file, args.propose, args.authority)
            extras = {'proposals': proposals}
        status = 'FAIL' if any(f['severity'] == MUST_BLOCK for f in findings) else ('WARN' if any(f['severity'] == SHOULD_WARN for f in findings) else 'PASS')
        rendered = json.dumps({'status': status, 'operation': args.operation, 'findings': findings, **extras}, indent=2)
        print(rendered)
        rc = EXIT_ERROR if status == 'FAIL' else EXIT_OK
        log_telemetry(args.project, args.operation, rc, started, len(rendered.encode('utf-8')))
        return rc
    except (ValueError, OSError, UnicodeError, TypeError, KeyError) as exc:
        payload = classify_error(exc)
        rendered = json.dumps(payload, separators=(',', ':'))
        print(rendered)
        log_telemetry(args.project, getattr(args, 'operation', 'unknown'), EXIT_ERROR, started, len(rendered.encode('utf-8')))
        return EXIT_ERROR


if __name__ == '__main__':
    raise SystemExit(main())
