"""Repository-local, manifest-owned DevFlow host integration.

This installs skill assets only. Runtime installation and host activation are separate.
"""
from __future__ import annotations
import hashlib
import json
import os
import tempfile
from pathlib import Path
from .engine import ContractError
from .host import HOSTS

MANIFEST = '.specharness/devflow-installations.json'

def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def _safe_path(root: Path, relative: str) -> Path:
    p = root / relative
    if not p.resolve().is_relative_to(root.resolve()):
        raise ContractError('Install destination escapes project: ' + relative)
    return p

def _source_assets(source: Path, host: str) -> dict[str, Path]:
    base = HOSTS.get(host)
    if not base:
        raise ContractError('Unsupported host: ' + host)
    skills = sorted(x for x in (source / 'skills').glob('devflow-*') if x.is_dir())
    if len(skills) != 16 or any(not (x / 'SKILL.md').is_file() for x in skills):
        raise ContractError('Expected 16 complete DevFlow skill packages')
    root = Path(base).parent
    assets: dict[str, Path] = {}
    for skill in skills:
        for file in skill.rglob('*'):
            if file.is_file() and not file.is_symlink():
                assets[(Path(base) / skill.name / file.relative_to(skill)).as_posix()] = file
    # SKILL.md references ../../shared/, relative to .<host>/skills/<skill>.
    for file in (source / 'shared').rglob('*'):
        if file.is_file() and not file.is_symlink():
            assets[(root / 'shared' / file.relative_to(source / 'shared')).as_posix()] = file
    return assets

def _read_manifest(project: Path) -> dict:
    path = project / MANIFEST
    if not path.exists():
        return {'schema': 1, 'hosts': {}}
    data = json.loads(path.read_text(encoding='utf-8'))
    if data.get('schema') != 1 or not isinstance(data.get('hosts'), dict):
        raise ContractError('Invalid DevFlow installation manifest')
    return data

def plan(source: Path, project: Path, host: str) -> dict:
    source = source.resolve()
    project = project.resolve()
    assets = _source_assets(source, host)
    previous = _read_manifest(project)['hosts'].get(host, {}).get('files', {})
    actions = []
    conflicts = []
    for relative, original in sorted(assets.items()):
        dest = _safe_path(project, relative)
        digest = _digest(original)
        if dest.is_symlink():
            action = 'conflict'
        elif not dest.exists():
            action = 'create'
        elif not dest.is_file():
            action = 'conflict'
        else:
            current = _digest(dest)
            action = 'keep' if current == digest else ('replace' if previous.get(relative) == current else 'conflict')
        actions.append({'action': action, 'path': relative})
        if action == 'conflict':
            conflicts.append(relative)
    return {'status':'BLOCKED' if conflicts else 'READY', 'host':host,
            'destination':HOSTS[host], 'skill_count':16, 'files':len(assets),
            'actions':actions, 'conflicts':conflicts,
            'runtime':'Python DevFlow command must be installed or invoked separately',
            'host_activation':'Requires validation in the actual coding host'}

def _atomic_write(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix='.devflow-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)

def apply(source: Path, project: Path, host: str) -> dict:
    project = project.resolve()
    result = plan(source, project, host)
    if result['conflicts']:
        raise ContractError('Refusing to overwrite unowned or modified paths: ' + ', '.join(result['conflicts'][:5]))
    assets = _source_assets(source.resolve(), host)
    state = _read_manifest(project)
    old = state['hosts'].get(host, {}).get('files', {})
    # Keep existing owned entries which were not targeted, for safe eventual removal.
    new = dict(old)
    touched = []
    try:
        for action in result['actions']:
            relative = action['path']
            destination = _safe_path(project, relative)
            if action['action'] != 'keep':
                if action['action'] == 'replace':
                    backup = project / '.specharness' / 'install-backups' / host / relative
                    _atomic_write(backup, destination.read_bytes())
                _atomic_write(destination, assets[relative].read_bytes())
                touched.append(relative)
            new[relative] = _digest(assets[relative])
        state['hosts'][host] = {'files':new, 'destination':HOSTS[host]}
        _atomic_write(project / MANIFEST, json.dumps(state, indent=2, sort_keys=True).encode())
    except Exception:
        # Remove newly created files on failure; replacements have backups for recovery.
        for relative in touched:
            if relative not in old:
                _safe_path(project, relative).unlink(missing_ok=True)
        raise
    return {'status':'INSTALLED', 'host':host,'created':sum(a['action']=='create' for a in result['actions']),
            'replaced':sum(a['action']=='replace' for a in result['actions']),
            'unchanged':sum(a['action']=='keep' for a in result['actions']),
            'manifest':MANIFEST, 'host_activation_verified':False}

def validate(project: Path, host: str) -> dict:
    project = project.resolve()
    if host not in HOSTS:
        raise ContractError('Unsupported host: ' + host)
    records = _read_manifest(project)['hosts'].get(host, {}).get('files', {})
    problems = []
    if not records:
        problems.append('Host is not installed')
    for relative, digest in records.items():
        dest = _safe_path(project, relative)
        if dest.is_symlink() or not dest.is_file() or _digest(dest) != digest:
            problems.append('Missing/modified: ' + relative)
    skill_files = [k for k in records if k.startswith(HOSTS[host]+'/devflow-') and k.endswith('/SKILL.md')]
    if len(skill_files) != 16:
        problems.append(f'Expected 16 skills, got {len(skill_files)}')
    return {'status':'PASS' if not problems else 'BLOCKED', 'host':host,
            'skill_count':len(skill_files), 'file_count':len(records), 'issues':problems,
            'host_activation_verified':False, 'runtime_verified':False}

def uninstall(project: Path, host: str) -> dict:
    project = project.resolve()
    if host not in HOSTS:
        raise ContractError('Unsupported host: ' + host)
    state = _read_manifest(project)
    records = state['hosts'].get(host, {}).get('files', {})
    removed, preserved = [], []
    for relative, digest in records.items():
        target = _safe_path(project, relative)
        if target.is_file() and not target.is_symlink() and _digest(target) == digest:
            target.unlink()
            removed.append(relative)
        else:
            preserved.append(relative)
    state['hosts'].pop(host, None)
    _atomic_write(project / MANIFEST, json.dumps(state, indent=2, sort_keys=True).encode())
    return {'status':'UNINSTALLED', 'host':host,'removed':len(removed),
            'preserved_modified_or_missing':preserved}
