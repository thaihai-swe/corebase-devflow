"""Install manually invoked DevFlow skills with one host-independent shared harness.

The central .corebase-devflow/manifest.json records immutable file ownership and
installed host locations. No skill execution, daemon, or shell PATH modification.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT / 'runtime'))
from common import PROJECT_DOCUMENTS
HOST_ALIASES = {'codex': '.agents', 'claude': '.claude', 'claude-code': '.claude'}
SHARED_HOME = '.corebase-devflow'
MANIFEST = SHARED_HOME + '/manifest.json'
LEGACY_MANIFEST = '.devflow-skills.json'
RUNTIME_SOURCES = {
    'context_harness/cli.py': 'runtime/context_harness/cli.py',
    'context_harness/context_commands.py': 'runtime/context_harness/context_commands.py',
    'context_harness/context_sources.py': 'runtime/context_harness/context_sources.py',
    'context_harness/context_tasks.py': 'runtime/context_harness/context_tasks.py',
    'context_harness/context_index.py': 'runtime/context_harness/context_index.py',
    'context_harness/context_reuse.py': 'runtime/context_harness/context_reuse.py',
    'context_harness/context_handoff_auto.py': 'runtime/context_harness/context_handoff_auto.py',
    'validators/check_contracts.py': 'runtime/validators/check_contracts.py',
    'validators/validate_artifacts.py': 'runtime/validators/validate_artifacts.py',
    'assurance/engineering_assurance.py': 'runtime/assurance/engineering_assurance.py',
    'providers.py': 'runtime/providers.py',
    'common.py': 'runtime/common.py',
    'impact.py': 'runtime/impact.py',
    'workflow.py': 'runtime/workflow.py',
    'roadmap.py': 'runtime/roadmap.py',
    'living_specs.py': 'runtime/living_specs.py',
    'quality.py': 'runtime/quality.py',
    'bin/corebase-devflow': 'runtime/bin/corebase-devflow',
    'pyproject.toml': 'pyproject.toml',
    'uv.lock': 'uv.lock',
}
for _source in sorted((KIT / 'runtime/tasks').rglob('*.py')):
    if _source.is_file() and '__pycache__' not in _source.parts:
        RUNTIME_SOURCES[_source.relative_to(KIT / 'runtime').as_posix()] = _source.relative_to(KIT).as_posix()

LEGACY_DOC_FOLDERS = (
    'docs/00-project', 'docs/01-product', 'docs/02-requirements',
    'docs/03-architecture', 'docs/04-design', 'docs/05-delivery',
    'docs/05-workflows', 'docs/06-user-guide',
)
FOLDERS = (
    'docs/project', 'docs/project/memory',
    'docs/product', 'docs/requirements',
    'docs/architecture', 'docs/architecture/decisions',
    'docs/architecture/diagrams', 'docs/design',
    'docs/design/component-designs', 'docs/delivery',
    'artifacts',
)


def resolve_host(host):
    return HOST_ALIASES.get(host, host)


def digest(content):
    return hashlib.sha256(content).hexdigest()


def atomic_write(path, content, executable=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix='.devflow-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(content)
            f.flush()
            os.fsync(f.fileno())
        if executable:
            os.chmod(name, 0o755)
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def within(root, relative):
    if not isinstance(relative, str) or not relative or '\\' in relative:
        raise ValueError('Expected project-relative path: ' + str(relative))
    path = Path(relative)
    if path.is_absolute() or any(part in ('..', '.') for part in path.parts) or ':' in path.parts[0]:
        raise ValueError('Unsafe project-relative path: ' + relative)
    cursor = root
    for part in path.parts:
        cursor = cursor / part
        if cursor.is_symlink():
            raise ValueError('Symlink in managed path: ' + relative)
    if not cursor.resolve().is_relative_to(root.resolve()):
        raise ValueError('Managed path escapes project: ' + relative)
    return cursor


def safe_host(root, name):
    name = resolve_host(name)
    path = within(root, name)
    reserved = {'.git', '.devflow', SHARED_HOME, 'docs', 'milestones', 'development-steps', 'artifacts', 'skills', 'shared', 'tools'}
    if path == root or any(part in reserved for part in Path(name).parts):
        raise ValueError('Host directory overlaps a protected project area: ' + name)
    if path.exists() and not path.is_dir():
        raise ValueError('Host path is not a directory: ' + name)
    return name


def validate_hashmap(root, files, prefix):
    if not isinstance(files, dict):
        raise ValueError('Invalid managed file map')
    for path, sha in files.items():
        if not isinstance(path, str) or not path.startswith(prefix + '/'):
            raise ValueError('Managed file not under expected owner: ' + str(path))
        if not isinstance(sha, str) or re.fullmatch('[a-f0-9]{64}', sha) is None:
            raise ValueError('Invalid managed file digest: ' + path)
        within(root, path)


def load_state(root):
    path = within(root, MANIFEST)
    if not path.exists():
        return {'schema': 2, 'hosts': {}, 'shared': {'files': {}}}
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
    except (ValueError, UnicodeDecodeError) as exc:
        raise ValueError('Malformed central manifest: ' + str(exc)) from exc
    if not isinstance(data, dict) or set(data) != {'schema', 'hosts', 'shared'} or data['schema'] != 2:
        raise ValueError('Unsupported central manifest schema')
    hosts, shared = data['hosts'], data['shared']
    if not isinstance(hosts, dict) or not isinstance(shared, dict) or set(shared) != {'files'}:
        raise ValueError('Malformed central manifest host/shared registry')
    validate_hashmap(root, shared['files'], SHARED_HOME)
    if MANIFEST in shared['files']:
        raise ValueError('Manifest must not own itself')
    for host, record in hosts.items():
        safe_host(root, host)
        if not isinstance(record, dict) or set(record) != {'files'}:
            raise ValueError('Malformed host entry')
        validate_hashmap(root, record['files'], host)
    return data


def load_legacy(root, host):
    path = within(root, host + '/' + LEGACY_MANIFEST)
    if not path.exists():
        return {}, None
    try:
        obj = json.loads(path.read_text(encoding='utf-8'))
    except (ValueError, UnicodeDecodeError) as exc:
        raise ValueError('Malformed legacy host manifest: ' + str(exc)) from exc
    if not isinstance(obj, dict) or not isinstance(obj.get('files'), dict):
        raise ValueError('Malformed legacy host manifest')
    validate_hashmap(root, obj['files'], host)
    return obj['files'], path


def desired_files(host, include_shared=True):
    files = {}
    for source in sorted((KIT / 'skills').rglob('*')):
        if source.is_symlink():
            raise ValueError('Symlink in packaged skills: ' + str(source))
        if source.is_file():
            files[host + '/skills/' + source.relative_to(KIT / 'skills').as_posix()] = source.read_bytes()
    if include_shared:
        for source in sorted((KIT / 'shared').rglob('*')):
            if source.is_symlink():
                raise ValueError('Symlink in shared contract source')
            if source.is_file():
                files[SHARED_HOME + '/shared/' + source.relative_to(KIT / 'shared').as_posix()] = source.read_bytes()
        for dst, src in RUNTIME_SOURCES.items():
            path = KIT / src
            if not path.is_file() or path.is_symlink():
                raise ValueError('Missing or unsafe packaged utility: ' + src)
            files[SHARED_HOME + '/' + dst] = path.read_bytes()
    return files


def starter_files():
    assets = KIT / 'workspace-assets/project-foundation'
    scaffolds = {'AGENTS.md': (KIT / 'AGENTS.md').read_bytes()}
    for name, (destination, _) in PROJECT_DOCUMENTS.items():
        source = assets / name
        if source.is_symlink():
            raise ValueError('Symlink in project foundation: ' + name)
        scaffolds[destination] = source.read_bytes()
    return scaffolds


def foundation_conflicts(root):
    """Detect layouts requiring owner reconciliation, without choosing authority."""
    legacy = [p for p in LEGACY_DOC_FOLDERS if (root / p).exists()]
    if legacy:
        return legacy
    docs = within(root, 'docs')
    if not docs.is_dir():
        return []
    defaults = {path for path, _ in PROJECT_DOCUMENTS.values()}
    extensions = ('docs/project/memory/', 'docs/project/providers/',
                  'docs/project/domains/', 'docs/project/maintenance/',
                  'docs/architecture/decisions/', 'docs/architecture/diagrams/',
                  'docs/design/component-designs/', 'docs/delivery/development-steps/')
    # Unknown Markdown may be an equivalent baseline. Suppress initialization
    # rather than guessing its meaning or silently creating competing documents.
    for directory, folders, names in os.walk(docs, followlinks=False):
        for name in sorted(folders):
            path = Path(directory) / name
            if path.is_symlink():
                return [path.relative_to(root).as_posix()]
        folders.sort()
        for name in sorted(names):
            relative = (Path(directory) / name).relative_to(root).as_posix()
            if name.lower().endswith('.md') and relative not in defaults and not relative.startswith(extensions):
                return [relative]
    return []


def install(root, host='codex', mode='apply', initialize=True):
    root = Path(root).resolve()
    if not root.is_dir():
        raise ValueError('Target project does not exist')
    host = safe_host(root, host)
    if mode not in ('apply', 'validate', 'dry-run', 'uninstall', 'template-diff'):
        raise ValueError('Unknown installation mode')
    reconciliation = foundation_conflicts(root) if initialize and mode != 'uninstall' else []
    if reconciliation:
        initialize = False
    initialization = {'enabled': initialize and mode != 'uninstall',
                      'reconciliation_paths': reconciliation,
                      'reason': 'Existing documentation needs owner reconciliation; no project foundations created' if reconciliation else
                                'Create missing project foundations only' if initialize and mode != 'uninstall' else 'Project initialization disabled'}
    state = load_state(root)
    legacy, legacy_path = load_legacy(root, host)
    if host in state['hosts'] and legacy:
        raise ValueError('Conflicting legacy and central manifests for host: ' + host)
    host_owned = state['hosts'].get(host, {}).get('files', legacy)
    shared_owned = state['shared']['files']
    shared_desired = desired_files(host)
    host_desired = {p: v for p, v in shared_desired.items() if p.startswith(host + '/')}
    shared_desired = {p: v for p, v in shared_desired.items() if p.startswith(SHARED_HOME + '/')}
    if mode == 'uninstall':
        host_desired = {}
        # Shared runtime is retained until the last registered host is uninstalled.
        if not (set(state['hosts']) - {host}):
            shared_desired = {}
        else:
            shared_desired = {p: within(root, p).read_bytes() for p in shared_owned}
    # Previous host installations had tools and shared under the host root.
    # Those are removed only when their recorded digests still match.
    before = dict(host_owned)
    before.update(shared_owned)
    expected = {**host_desired, **shared_desired}
    expected_hashes = {p: digest(content) for p, content in expected.items()}
    conflicts = []
    actions = []
    for relative in sorted(set(before) | set(expected)):
        dest = within(root, relative)
        observed = None
        if dest.exists():
            if not dest.is_file():
                conflicts.append(relative)
                continue
            observed = digest(dest.read_bytes())
            if relative not in before or observed != before[relative]:
                conflicts.append(relative)
                continue
        if relative in expected:
            if not dest.exists(): action = 'write'
            elif observed == expected_hashes[relative]: action = 'preserve'
            else: action = 'write'
        else:
            action = 'remove' if dest.exists() else 'absent'
        actions.append({'path': relative, 'action': action})
        if mode == 'validate' and relative in expected and observed != expected_hashes[relative]:
            conflicts.append(relative)
    if mode == 'validate':
        if host not in state['hosts'] or not within(root, MANIFEST).is_file():
            conflicts.append('No central installation for ' + host)
    scaffold = starter_files() if initialize and mode != 'uninstall' else {}
    folders = []
    if initialize and mode != 'uninstall':
        for p in FOLDERS:
            dest = within(root, p)
            if dest.exists() and not dest.is_dir():
                conflicts.append(p)
            folders.append({'path': p, 'action': 'preserve' if dest.exists() else 'create'})
        for p in scaffold:
            dest = within(root, p)
            if dest.exists() and not dest.is_file():
                conflicts.append(p)
            actions.append({'path': p, 'action': 'preserve' if dest.exists() else 'create'})
    if mode == 'validate' and initialize:
        for p in FOLDERS:
            if not within(root, p).is_dir(): conflicts.append(p)
        for p in scaffold:
            if not within(root, p).is_file(): conflicts.append(p)
    if mode == 'template-diff':
        return {'mode': mode, 'status': 'PASS' if not conflicts else 'WARN',
                'initialization': initialization,
                'starter_comparison': [{'path': p, 'status': ('MISSING' if not within(root,p).exists() else 'UNCHANGED' if within(root,p).is_file() and within(root,p).read_bytes()==content else 'CUSTOMIZED'), 'source_sha256': digest(content)} for p, content in sorted(scaffold.items())],
                'files_modified': 0}
    if conflicts:
        raise ValueError('Installation blocked: ' + ', '.join(sorted(set(conflicts))))
    if mode in ('apply', 'uninstall'):
        previous = {}
        manifest = within(root, MANIFEST)
        tracked = [a['path'] for a in actions if a['action'] in ('write', 'remove', 'create')]
        tracked += [MANIFEST]
        if legacy_path is not None:
            tracked.append(host + '/' + LEGACY_MANIFEST)
        for p in sorted(set(tracked)):
            path = within(root, p)
            previous[p] = (path.read_bytes(), bool(path.stat().st_mode & 0o111)) if path.is_file() else None
        try:
            for item in actions:
                path = within(root, item['path'])
                if item['action'] == 'remove':
                    path.unlink()
                elif item['action'] == 'write':
                    atomic_write(path, expected[item['path']], executable=item['path'] == SHARED_HOME + '/bin/corebase-devflow')
                elif item['action'] == 'create':
                    atomic_write(path, scaffold[item['path']])
            if mode == 'apply':
                if initialize:
                    for p in FOLDERS: within(root, p).mkdir(parents=True, exist_ok=True)
                state['hosts'][host] = {'files': {p: expected_hashes[p] for p in host_desired}}
                state['shared'] = {'files': {p: expected_hashes[p] for p in shared_desired}}
                manifest_bytes = (json.dumps(state, indent=2, sort_keys=True) + '\n').encode()
                if previous[MANIFEST] is None or previous[MANIFEST][0] != manifest_bytes:
                    atomic_write(manifest, manifest_bytes)
            else:
                state['hosts'].pop(host, None)
                if state['hosts']:
                    atomic_write(manifest, (json.dumps(state, indent=2, sort_keys=True) + '\n').encode())
                elif manifest.exists():
                    manifest.unlink()
            if legacy_path is not None:
                legacy_path.unlink()
        except Exception:
            for p, contents in reversed(list(previous.items())):
                path = within(root, p)
                if contents is None:
                    if path.is_file(): path.unlink()
                else:
                    atomic_write(path, contents[0], executable=contents[1])
            raise
    return {'mode': mode, 'status': 'PASS', 'target': str(root), 'host': host,
            'skill_count': len(list((KIT / 'skills').glob('*/SKILL.md'))),
            'shared_runtime': SHARED_HOME, 'installed_hosts': sorted(state['hosts']),
            'initialization': initialization,
            'folders': folders, 'files': actions}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target', default='.')
    parser.add_argument('--host', default='codex')
    modes = parser.add_mutually_exclusive_group()
    for name in ('apply', 'dry-run', 'validate', 'uninstall', 'template-diff'):
        modes.add_argument('--' + name, dest='mode', action='store_const', const=name)
    parser.add_argument('--init', dest='initialize', action='store_true')
    parser.add_argument('--no-init', dest='initialize', action='store_false')
    parser.set_defaults(mode='apply', initialize=True)
    a = parser.parse_args()
    try:
        print(json.dumps(install(a.target, a.host, a.mode, a.initialize), indent=2))
    except (ValueError, OSError) as error:
        parser.exit(1, str(error) + '\n')


if __name__ == '__main__':
    main()
