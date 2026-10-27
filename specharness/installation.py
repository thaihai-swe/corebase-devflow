"""Repository-local, manifest-owned DevFlow host integration.

Installs skills, shared assets, templates, and an isolated, repository-local Python runtime.
"""
from __future__ import annotations
import hashlib
import json
import os
import tempfile
import shutil
from pathlib import Path
from .host import DEFAULT_HOST_ROOT, LEGACY_HOST_ROOTS, normalize_root, skills_path
from .registry import SKILLS
from .state import ContractError

MANIFEST = '.devflow/devflow-installations.json'

def _digest(path) -> str:
    payload = path if isinstance(path, bytes) else path.read_bytes()
    return hashlib.sha256(payload).hexdigest()

def _payload(source):
    return source if isinstance(source, bytes) else source.read_bytes()

def _safe_path(root: Path, relative: str) -> Path:
    p = root / relative
    try:
        p.resolve().relative_to(root.resolve())
    except ValueError:
        raise ContractError('Install destination escapes project: ' + relative)
    return p

def _source_assets(source: Path, host: str) -> dict[str, Path]:
    host = normalize_root(host)
    base = skills_path(host)
    skills = sorted(x for x in (source / 'skills').glob('devflow-*') if x.is_dir())
    if len(skills) != len(SKILLS) or any(not (x / 'SKILL.md').is_file() for x in skills):
        raise ContractError(f'Expected {len(SKILLS)} complete DevFlow skill packages')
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
    # Shared runtime and templates are project-owned DevFlow tooling, independent of host.
    runtime = Path('.devflow') / 'devflow-runtime'
    for file in (source / 'specharness').rglob('*.py'):
        if file.is_file() and not file.is_symlink():
            assets[(runtime / 'specharness' / file.relative_to(source / 'specharness')).as_posix()] = file
    # Canonical developer-owned AGENTS.md seed for later workspace initialization.
    assets[(runtime / 'workspace-assets' / 'AGENTS.md').as_posix()] = source / 'AGENTS.md'
    for file in (source / 'workspace-assets' / 'project-foundation').glob('*.md'):
        assets[(runtime / 'workspace-assets' / 'project-foundation' / file.name).as_posix()] = file
    # Entry point is relocatable, has no pip dependency, and resolves a compatible Python 3.9+ runtime.
    script = ("#!/usr/bin/env bash\n"
              "set -euo pipefail\n"
              "HERE=\"$(cd -- \"$(dirname -- \"${BASH_SOURCE[0]}\")\" && pwd)\"\n"
              "export PYTHONPATH=\"$HERE/devflow-runtime${PYTHONPATH:+:$PYTHONPATH}\"\n"
              "resolve_py() {\n"
              "  if [[ -n \"${PYTHON:-}\" ]] && \"$PYTHON\" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3,9) else 1)' 2>/dev/null; then\n"
              "    echo \"$PYTHON\"; return 0\n"
              "  fi\n"
              "  for cand in python3.14 python3.13 python3.12 python3.11 python3.10 python3.9 python3; do\n"
              "    if command -v \"$cand\" >/dev/null 2>&1 && \"$cand\" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3,9) else 1)' 2>/dev/null; then\n"
              "      echo \"$cand\"; return 0\n"
              "    fi\n"
              "  done\n"
              "  for uv_cand in uv \"$HOME/.local/bin/uv\" \"$HOME/.cargo/bin/uv\" /opt/homebrew/bin/uv /usr/local/bin/uv; do\n"
              "    if command -v \"$uv_cand\" >/dev/null 2>&1 || [[ -x \"$uv_cand\" ]]; then\n"
              "      local uv_py; uv_py=\"$(\"$uv_cand\" python find \">=3.9\" 2>/dev/null || true)\"\n"
              "      if [[ -n \"$uv_py\" && -x \"$uv_py\" ]]; then echo \"$uv_py\"; return 0; fi\n"
              "    fi\n"
              "  done\n"
              "  echo \"python3\"\n"
              "}\n"
              "PY=\"$(resolve_py)\"\n"
              "exec \"$PY\" -m specharness \"$@\"\n")
    assets[(Path('.devflow') / 'devflow').as_posix()] = script.encode('utf-8')
    return assets

def _read_manifest(project: Path) -> dict:
    path = project / MANIFEST
    if not path.exists():
        return {'schema': 1, 'hosts': {}, 'ownership_policy': 'managed-files-only'}
    data = json.loads(path.read_text(encoding='utf-8'))
    if data.get('schema') != 1 or not isinstance(data.get('hosts'), dict):
        raise ContractError('Invalid DevFlow installation manifest')
    hosts = {}
    for key, record in data['hosts'].items():
        normalized = LEGACY_HOST_ROOTS.get(key, key)
        if normalized in hosts and hosts[normalized] != record:
            raise ContractError('Conflicting legacy and directory host records: ' + normalized)
        hosts[normalized] = record
    data['hosts'] = hosts
    return data

def plan(source: Path, project: Path, host: str = DEFAULT_HOST_ROOT) -> dict:
    host = normalize_root(host)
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
        actions.append({'action': action, 'path': relative, 'ownership': 'kit-managed', 'expected_sha256': digest, 'current_sha256': _digest(dest) if dest.is_file() and not dest.is_symlink() else None})
        if action == 'conflict':
            conflicts.append(relative)
    return {'status':'BLOCKED' if conflicts else 'READY', 'host':host,
            'destination':skills_path(host), 'skill_count':16, 'files':len(assets),
            'actions':actions, 'conflicts':conflicts, 'project_owned_policy':'create-once; never tracked or overwritten by installer',
            'runtime':'Python harness installed at .devflow/devflow-runtime; artifact templates live in their owning skills',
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

def migrate_legacy(project: Path) -> dict:
    """Non-destructively archive legacy .specharness and transfer canonical state.

    Refuse collisions, symlinks and unexpected existing backups. This is deliberately
    restricted to installer apply; a dry run never mutates the repository.
    """
    old = project / '.specharness'
    if not old.exists() and not old.is_symlink():
        return {'status': 'NOT_NEEDED'}
    if old.is_symlink() or not old.is_dir():
        raise ContractError('Unsafe legacy .specharness directory')
    new = project / '.devflow'
    archive = new / 'legacy-specharness-backup'
    if archive.exists() or archive.is_symlink():
        raise ContractError('Legacy migration backup already exists; review manually')
    for path in old.rglob('*'):
        if path.is_symlink():
            raise ContractError('Legacy directory contains a symlink; manual migration required')
    original_state = old / 'project.json'
    new_state = new / 'project.json'
    if original_state.exists() and new_state.exists():
        if original_state.read_bytes() != new_state.read_bytes():
            raise ContractError('Conflicting legacy and DevFlow project states; resolve manually')
    new.mkdir(parents=True, exist_ok=True)
    if original_state.is_file() and not new_state.exists():
        _atomic_write(new_state, original_state.read_bytes())
    shutil.move(str(old), str(archive))
    return {'status': 'MIGRATED', 'archived_to': '.devflow/legacy-specharness-backup'}

def apply(source: Path, project: Path, host: str = DEFAULT_HOST_ROOT) -> dict:
    host = normalize_root(host)
    project = project.resolve()
    result = plan(source, project, host)
    if result['conflicts']:
        raise ContractError('Refusing to overwrite unowned or modified paths: ' + ', '.join(result['conflicts'][:5]))
    assets = _source_assets(source.resolve(), host)
    current_hosts = _read_manifest(project)['hosts']
    for action in result['actions']:
        if action['action'] == 'replace' and action['path'].startswith('.devflow/'):
            rel = action['path']
            for other, data in current_hosts.items():
                if other != host and rel in data.get('files', {}):
                    current = _digest(_safe_path(project, rel))
                    if current != data['files'][rel]:
                        raise ContractError('Shared runtime changed outside ownership: ' + rel)
    # Capture all pre-install bytes so a write/manifest failure is fully reversible.
    state_before = (project / MANIFEST).read_bytes() if (project / MANIFEST).is_file() else None
    originals = {}
    for action in result['actions']:
        if action['action'] != 'keep':
            dest = _safe_path(project, action['path'])
            originals[action['path']] = dest.read_bytes() if dest.is_file() else None
    migration = migrate_legacy(project)
    state = _read_manifest(project)
    old = state['hosts'].get(host, {}).get('files', {})
    new = dict(old)
    try:
        for action in result['actions']:
            relative = action['path']
            destination = _safe_path(project, relative)
            if action['action'] != 'keep':
                if action['action'] == 'replace':
                    backup = project / '.devflow' / 'install-backups' / host / relative
                    _atomic_write(backup, destination.read_bytes())
                _atomic_write(destination, _payload(assets[relative]))
                if relative == '.devflow/devflow':
                    destination.chmod(0o755)
            new[relative] = _digest(assets[relative])
        state['hosts'][host] = {'files':new, 'destination':skills_path(host)}
        state['ownership_policy'] = 'managed-files-only'
        for other_host, data in state['hosts'].items():
            if other_host != host:
                for rel in assets:
                    if rel.startswith('.devflow/devflow-runtime/') or rel == '.devflow/devflow':
                        if rel in data.get('files', {}):
                            data['files'][rel] = _digest(assets[rel])
        _atomic_write(project / MANIFEST, json.dumps(state, indent=2, sort_keys=True).encode())
    except Exception:
        for relative, original in reversed(list(originals.items())):
            destination = _safe_path(project, relative)
            if original is None:
                destination.unlink(missing_ok=True)
            else:
                _atomic_write(destination, original)
        if state_before is None:
            (project / MANIFEST).unlink(missing_ok=True)
        else:
            _atomic_write(project / MANIFEST, state_before)
        raise
    return {'status':'INSTALLED', 'host':host,'created':sum(a['action']=='create' for a in result['actions']),
            'replaced':sum(a['action']=='replace' for a in result['actions']),
            'unchanged':sum(a['action']=='keep' for a in result['actions']),
            'manifest':MANIFEST, 'host_activation_verified':False, 'runtime_entrypoint':'.devflow/devflow', 'legacy_migration':migration}

def validate(project: Path, host: str = DEFAULT_HOST_ROOT) -> dict:
    host = normalize_root(host)
    project = project.resolve()
    records = _read_manifest(project)['hosts'].get(host, {}).get('files', {})
    problems = []
    if not records:
        problems.append('Host is not installed')
    for relative, digest in records.items():
        dest = _safe_path(project, relative)
        if dest.is_symlink() or not dest.is_file() or _digest(dest) != digest:
            problems.append('Missing/modified: ' + relative)
    skill_files = [k for k in records if k.startswith(skills_path(host)+'/devflow-') and k.endswith('/SKILL.md')]
    if len(skill_files) != len(SKILLS):
        problems.append(f'Expected {len(SKILLS)} skills, got {len(skill_files)}')
    runtime_root = Path('.devflow') / 'devflow-runtime'
    runtime_files = [k for k in records if k.startswith(runtime_root.as_posix() + '/specharness/') and k.endswith('.py')]
    template_files = [k for k in records if k.startswith(skills_path(host) + '/devflow-') and '/templates/' in k and k.endswith('.md')]
    entry = Path('.devflow') / 'devflow'
    if not runtime_files or not template_files or entry.as_posix() not in records:
        problems.append('Missing installed runtime, skill-owned templates, or launcher')
    return {'status':'PASS' if not problems else 'BLOCKED', 'host':host,
            'skill_count':len(skill_files), 'file_count':len(records), 'issues':problems,
            'host_activation_verified':False, 'runtime_present':bool(runtime_files), 'template_count':len(template_files)}

def uninstall(project: Path, host: str = DEFAULT_HOST_ROOT) -> dict:
    host = normalize_root(host)
    project = project.resolve()
    state = _read_manifest(project)
    records = state['hosts'].get(host, {}).get('files', {})
    removed, preserved = [], []
    for relative, digest in records.items():
        target = _safe_path(project, relative)
        if target.is_file() and not target.is_symlink() and _digest(target) == digest:
            # Preserve assets shared by another installed host.
            other_hosts = [h for h,v in state['hosts'].items() if h != host and relative in v.get('files', {})]
            if other_hosts:
                preserved.append(relative + ' (shared with ' + ', '.join(other_hosts) + ')')
                continue
            target.unlink()
            removed.append(relative)
        else:
            preserved.append(relative)
    state['hosts'].pop(host, None)
    _atomic_write(project / MANIFEST, json.dumps(state, indent=2, sort_keys=True).encode())
    return {'status':'UNINSTALLED', 'host':host,'removed':len(removed),
            'preserved_modified_or_missing':preserved}
