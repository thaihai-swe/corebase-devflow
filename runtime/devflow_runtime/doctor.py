"""Project installation diagnostics (`doctor [--fix-safe]`), document lifecycle, and context comparison."""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

from .common import (
    MANAGED_GITIGNORE, load_project_paths,
    PROJECT_DOCUMENTS, LEGACY_DOCUMENTS, OPTIONAL_DOCUMENTS,
    atomic_write,
    document_placeholders,
    document_status,
    parse_frontmatter,
    project_file,
    update_frontmatter,
)
from .workflow.workspace import WORKSPACE_DIRS, layout_issues
from .errors import EXIT_ERROR, EXIT_OK, INFO, MUST_BLOCK, SHOULD_WARN, classify_error, log_telemetry

STARTERS = {path: owner for path, owner in PROJECT_DOCUMENTS.values()}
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


def finding(severity: str, code: str, path: str, detail: str, remediation: str | None = None) -> dict:
    item = {'severity': severity, 'code': code, 'path': path, 'detail': detail}
    if remediation:
        item['remediation'] = remediation
    return item


def doctor(root: Path | str, fix_safe: bool = False) -> tuple[list[dict], list[str]]:
    base = Path(root).resolve()
    findings, fixed = [], []
    if fix_safe:
        # Opt-in safe repairs: restore missing managed .gitignore and clear corrupt disposable cache files only.
        devflow_dir = base / '.corebase-devflow'
        gi = devflow_dir / '.gitignore'
        if devflow_dir.is_dir() and not devflow_dir.is_symlink() and not gi.is_symlink() and not gi.exists():
            atomic_write(gi, MANAGED_GITIGNORE)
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

    try:
        artifacts = project_file(base, load_project_paths(base)['artifacts_root'])
        for directory in WORKSPACE_DIRS:
            folder = project_file(artifacts, directory)
            if not folder.is_dir():
                findings.append(finding(SHOULD_WARN, 'MISSING_WORKSPACE_DIR', folder.relative_to(base).as_posix(),
                                        'Missing workspace directory', 'Reapply the installer to create missing folders'))
        for problem in layout_issues(artifacts):
            findings.append(finding(MUST_BLOCK, 'WORKSPACE_LAYOUT', artifacts.relative_to(base).as_posix(), problem,
                                    'Review IDs and references with the owner; only work/{ID}-{slug}/ is active'))
    except (OSError, ValueError) as exc:
        findings.append(finding(MUST_BLOCK, 'WORKSPACE_LAYOUT', '.corebase-devflow/paths.json', str(exc)))

    check_starters = True  # Older manifests predate optional foundation tracking.
    manifest = project_file(base, '.corebase-devflow/manifest.json', False)
    if not manifest.is_file():
        findings.append(finding(MUST_BLOCK, 'MISSING_RUNTIME', '.corebase-devflow', 'No central manifest',
                                'Run `bash /path/to/corebase-devflow/install.sh --target . --host <host> --apply`'))
    else:
        try:
            data = json.loads(manifest.read_text(encoding='utf-8'))
            if data.get('schema') not in ('devflow-manifest', 2):
                findings.append(finding(MUST_BLOCK, 'BAD_MANIFEST', '.corebase-devflow/manifest.json', 'Unsupported manifest format',
                                        'Reinstall or upgrade via `install.sh --target . --host <host> --upgrade`'))
            check_starters = data.get('foundations') is not False
            owned = data['shared']['files']
            hosts = data['hosts']
            if not hosts:
                findings.append(finding(SHOULD_WARN, 'NO_HOSTS', '.corebase-devflow/manifest.json', 'No registered skill hosts',
                                        'Register a host via `install.sh --target . --host codex|claude --apply`'))
            for relative, expected in owned.items():
                if not relative.startswith('.corebase-devflow/') or relative == '.corebase-devflow/manifest.json':
                    findings.append(finding(MUST_BLOCK, 'BAD_MANIFEST_SCOPE', relative, 'Shared manifest entry outside .corebase-devflow/',
                                            'Restore clean manifest by reinstalling managed files'))
                    continue
                try:
                    p = project_file(base, relative, True)
                except ValueError as exc:
                    rem = 'Run `corebase-devflow doctor --fix-safe`' if relative == '.corebase-devflow/.gitignore' else 'Run `install.sh --target . --host <host> --upgrade` (or restore deleted file)'
                    findings.append(finding(MUST_BLOCK, 'MISSING_MANAGED', relative, str(exc), rem))
                    continue
                if hashlib.sha256(p.read_bytes()).hexdigest() != expected:
                    findings.append(finding(MUST_BLOCK, 'MODIFIED_MANAGED', relative, 'Managed digest differs',
                                            'Inspect local diff or restore via `install.sh --target . --host <host> --upgrade`'))
            for host_key, record in hosts.items():
                for relative, expected in record['files'].items():
                    if not relative.startswith(host_key + '/'):
                        findings.append(finding(MUST_BLOCK, 'BAD_MANIFEST_SCOPE', relative, f'Host manifest entry outside {host_key}/',
                                                'Restore clean manifest by reinstalling managed files'))
                        continue
                    try:
                        p = project_file(base, relative, True)
                    except ValueError as exc:
                        findings.append(finding(MUST_BLOCK, 'MISSING_SKILL', relative, str(exc),
                                                f'Reinstall host skills via `install.sh --target . --host {host_key} --apply`'))
                        continue
                    if hashlib.sha256(p.read_bytes()).hexdigest() != expected:
                        findings.append(finding(MUST_BLOCK, 'MODIFIED_SKILL', relative, 'Managed digest differs',
                                                f'Inspect local diff or restore via `install.sh --target . --host {host_key} --upgrade`'))
        except (ValueError, KeyError, TypeError) as exc:
            findings.append(finding(MUST_BLOCK, 'BAD_MANIFEST', '.corebase-devflow/manifest.json', str(exc),
                                    'Repair or reinstall `.corebase-devflow/manifest.json` via `install.sh --apply`'))

    version_file = base / '.corebase-devflow' / 'VERSION'
    if version_file.is_file():
        findings.append(finding(INFO, 'INSTALLED_VERSION', '.corebase-devflow/VERSION', version_file.read_text(encoding='utf-8').strip()))
    for rel in STARTERS if check_starters else ():
        try:
            p = project_file(base, rel, False)
        except ValueError as exc:
            findings.append(finding(MUST_BLOCK, 'BAD_STARTER_PATH', rel, str(exc)))
            continue
        if not p.is_file() and (rel in OPTIONAL_DOCUMENTS or any(
                (base / old).is_file() for old in LEGACY_DOCUMENTS.get(rel, ()))):
            continue
        if not p.is_file():
            findings.append(finding(SHOULD_WARN, 'MISSING_STARTER', rel, 'Project foundation starter not initialized'))
        elif document_status(p.read_text(encoding='utf-8', errors='replace')) == 'NOT_STARTED':
            findings.append(finding(INFO, 'NOT_STARTED', rel, 'No engineering work claimed'))
    return findings, fixed


def lifecycle(root: Path | str, requested=None, proposed=None, authority=None, apply: bool = False) -> tuple[list[dict], list[dict]]:
    base = Path(root).resolve()
    results, changes = [], []
    names = [requested] if requested else [p for p in STARTERS if not p.startswith('.corebase-devflow/') and (base / p).exists()]
    for name in names:
        try:
            path = project_file(base, name, required=True)
        except ValueError as exc:
            results.append(finding(MUST_BLOCK, 'MISSING_OR_UNSAFE', name, str(exc)))
            continue
        text = path.read_text(encoding='utf-8', errors='replace')
        meta = parse_frontmatter(text)
        current = document_status(text)
        if current not in STATES:
            results.append(finding(MUST_BLOCK, 'INVALID_STATUS', name, str(current)))
            continue
        expected_owner = STARTERS.get(name, '')
        declared_owner = meta.get('owner') or meta.get('owner_skill') or ''
        if name in STARTERS and declared_owner != expected_owner and ('Owner: ' + expected_owner) not in text:
            results.append(finding(SHOULD_WARN, 'OWNER_MISMATCH', name, 'Declared owner differs from canonical starter owner'))
        approval_val = (meta.get('approval') or '').upper()
        not_approved = (approval_val == 'NOT_APPROVED') if approval_val else ('NOT_APPROVED' in text)
        if current == 'ACCEPTED' and (not_approved or document_placeholders(text)):
            results.append(finding(MUST_BLOCK, 'UNSUPPORTED_ACCEPTANCE', name, 'Accepted starter contains placeholders or NOT_APPROVED'))
        if proposed:
            if proposed not in STATES or proposed not in ALLOWED[current]:
                results.append(finding(MUST_BLOCK, 'INVALID_TRANSITION', name, f'{current} -> {proposed}'))
            elif proposed == 'ACCEPTED' and not authority:
                results.append(finding(MUST_BLOCK, 'MISSING_AUTHORITY', name, 'Acceptance requires independent recorded reviewer identity'))
            elif proposed == 'ACCEPTED' and document_placeholders(text):
                results.append(finding(MUST_BLOCK, 'UNSUPPORTED_ACCEPTANCE', name, 'Resolve template placeholders before proposing acceptance'))
            else:
                applied = False
                if apply:
                    updates: dict = {'status': proposed}
                    if proposed == 'ACCEPTED':
                        actor = str(authority).strip()
                        reviewed_at = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
                        updates['approval'] = 'APPROVED'
                        updates['reviewed_by'] = actor
                        updates['reviewed_at'] = reviewed_at
                        existing_ver = meta.get('verified')
                        ver_list = list(existing_ver) if isinstance(existing_ver, list) else ([existing_ver] if isinstance(existing_ver, dict) else [])
                        ver_entry = {'by': actor if ':' in actor else f'human:{actor}', 'at': reviewed_at}
                        ver_list.append(ver_entry)
                        updates['verified'] = ver_list
                    elif proposed in ('DRAFT', 'STALE'):
                        updates['approval'] = 'NOT_APPROVED'
                    updated_text = update_frontmatter(text, updates)
                    atomic_write(path, updated_text.encode('utf-8'))
                    applied = True
                changes.append({'path': name, 'from': current, 'proposed': proposed, 'applied': applied})
    return results, changes


def main(argv=None) -> int:
    started = time.monotonic()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', default='.')
    sub = parser.add_subparsers(dest='operation', required=True)
    d = sub.add_parser('doctor')
    d.add_argument('--project', default=argparse.SUPPRESS)
    d.add_argument('--fix-safe', action='store_true', help='Opt-in safe repairs for managed .gitignore and corrupt disposable caches')
    d.add_argument('--check-all', action='store_true', help='Combine doctor, check --docs, and workflow status into one health report')
    lc = sub.add_parser('lifecycle')
    lc.add_argument('--project', default=argparse.SUPPRESS)
    lc.add_argument('--file')
    lc.add_argument('--propose')
    lc.add_argument('--authority')
    lc.add_argument('--apply', action='store_true', help='Apply valid lifecycle transition to document YAML frontmatter')
    args = parser.parse_args(argv)
    try:
        if args.operation == 'doctor':
            findings, fixed = doctor(args.project, fix_safe=args.fix_safe)
            extras = {'fixed': fixed} if fixed else {}
            if args.check_all:
                from .validators.artifacts import check_docs
                from .workflow.status import workspace_status
                doc_findings = check_docs(args.project)
                findings.extend(doc_findings)
                extras['docs_findings_count'] = len(doc_findings)
                extras['workspace'] = workspace_status(args.project)
        else:
            findings, proposals = lifecycle(args.project, args.file, args.propose, args.authority, apply=args.apply)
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
