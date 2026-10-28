"""Declared check inputs and immutable execution records."""
from __future__ import annotations

import json
import platform
import subprocess
import uuid
from datetime import datetime, timezone
from pathlib import Path

from .state import ContractError, digest, within


def validate_patterns(patterns, exclusions=None):
    if not isinstance(patterns, (list, tuple, type(None))) or not isinstance(exclusions, (list, tuple, type(None))):
        raise ContractError('Input patterns must be lists')
    for value in list(patterns or []) + list(exclusions or []):
        if not isinstance(value, str) or not value.strip() or Path(value).is_absolute() or '..' in Path(value).parts:
            raise ContractError('Input patterns must stay inside the project')
        if Path(value).parts and Path(value).parts[0] in {'.git', '.devflow'}:
            raise ContractError('Operational state cannot be a check input')


def file_snapshot(root, patterns, exclusions=None):
    root=root.resolve()
    validate_patterns(patterns, exclusions)
    result = {};excluded_paths=set()
    for pattern in exclusions or []:
        for file in ([root] if pattern=='.' else root.glob(pattern)):
            excluded_paths.add(file.relative_to(root).as_posix())
            if file.is_dir() and not file.is_symlink():
                excluded_paths.update(p.relative_to(root).as_posix() for p in file.rglob('*'))
    for pattern in patterns:
        matches = []
        for candidate in sorted([root] if pattern=='.' else root.glob(pattern)):
            candidates = sorted(candidate.rglob('*')) if candidate.is_dir() and not candidate.is_symlink() else [candidate]
            for file in candidates:
                relative = file.relative_to(root).as_posix()
                if any(part in {'.git', '.devflow'} for part in file.relative_to(root).parts):
                    continue
                if relative in excluded_paths:
                    continue
                resolved = within(root, relative)
                if resolved.is_file():
                    matches.append(relative)
                    result[relative] = digest(resolved.read_bytes())
        if not matches:
            raise ContractError('Input pattern matches no files: ' + pattern)
    return dict(sorted(result.items()))


def required_sources(root, db, target):
    return {
        rel: digest(within(root, rel).read_bytes()) if within(root, rel).is_file() else None
        for rel, meta in db.get('sources', {}).items()
        if target in meta.get('required_for', []) or '*' in meta.get('required_for', [])
    }


def configuration(db, target, check):
    if check.startswith('provider:'):
        for record in db['tasks'][target].get('provider_checks', []):
            if check == 'provider:' + record['provider'] + ':' + record['action']:
                return {'inputs': record.get('inputs', []), 'exclude_inputs': record.get('exclude_inputs', [])}
        raise ContractError('Undeclared provider check')
    return db.get('confirmed_checks', {}).get(check, {})


def capture(root, db, target, check, command):
    config = configuration(db, target, check)
    if config.get('argv') is not None and config['argv'] != list(command):
        raise ContractError('Check command differs from its confirmed configuration')
    if db['tasks'][target].get('acceptance_policy') == 'strict_v1' and not config.get('inputs'):
        raise ContractError('Strict check requires declared input patterns: ' + check)
    sources = required_sources(root, db, target)
    if any(sha is None or db['sources'][rel]['sha256'] != sha for rel, sha in sources.items()):
        raise ContractError('Cannot execute against stale declared sources')
    return {
        'source_sha256': sources,
        'input_sha256': file_snapshot(root, config.get('inputs', []), config.get('exclude_inputs', [])),
        'check_configuration': config,
        'command': list(command),
    }


def stale_reason(root, db, target, check, evidence, command=None):
    try:
        if check.startswith('provider:') and 'provider_command' in evidence:
            from .providers import load_registry
            provider_id,action=check[len('provider:'):].split(':',1)
            provider=next((p for p in load_registry(root) if p.get('id')==provider_id),{})
            if provider.get('actions',{}).get(action)!=evidence['provider_command']:
                return 'Provider command changed'
        if 'check_configuration' in evidence:
            current = capture(root, db, target, check, command or evidence['command'])
            for field in ('source_sha256', 'input_sha256', 'check_configuration', 'command'):
                if current[field] != evidence.get(field):
                    return 'Changed check input or configuration: ' + field
        else:
            if db['tasks'][target].get('acceptance_policy') == 'strict_v1':
                return 'Evidence has no declared input snapshot'
            for rel, sha in evidence.get('source_sha256', {}).items():
                file = within(root, rel)
                if not file.is_file() or digest(file.read_bytes()) != sha or db['sources'].get(rel, {}).get('sha256') != sha:
                    return 'Changed required source: ' + rel
    except (ContractError, OSError) as error:
        return str(error)
    return None


def record(db, target, check, evidence):
    evidence['run_id'] = 'RUN-' + uuid.uuid4().hex
    evidence['recorded_at'] = datetime.now(timezone.utc).isoformat()
    evidence['environment'] = {'runner_python': platform.python_version(), 'platform': platform.system(), 'cwd': '.'}
    db.setdefault('evidence_runs', {})[evidence['run_id']] = {'target': target, 'check': check, **evidence}
    db.setdefault('evidence', {}).setdefault(target, {})[check] = evidence


def revision(root):
    try:
        result = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=root, capture_output=True, text=True, timeout=5)
        return result.stdout.strip() if result.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def fingerprint(value):
    return digest(json.dumps(value, sort_keys=True).encode())
