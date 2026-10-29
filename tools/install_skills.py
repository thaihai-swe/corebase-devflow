"""Install skills and optional starter documents. Do not install a runtime."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent

# Named host aliases resolve to conventional project skill-discovery roots.
# Explicit relative paths remain supported for custom hosts.
HOST_ALIASES = {'codex': '.agents', 'claude': '.claude', 'claude-code': '.claude'}

def resolve_host(host):
    return HOST_ALIASES.get(host, host)
FOLDERS = (
    'docs/00-project', 'docs/00-project/providers', 'docs/00-project/memory',
    'docs/01-product', 'docs/02-requirements/feature-specifications',
    'docs/02-requirements/milestone-requirements', 'docs/03-architecture/decisions',
    'docs/04-design/component-designs', 'docs/05-delivery/development-steps',
    'docs/06-quality/test-specifications', 'docs/06-quality/verification-reports',
    'docs/07-release-operations', 'artifacts',
)


def digest(content):
    return hashlib.sha256(content).hexdigest()


def atomic_write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix='.devflow-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def within(root, relative):
    path = Path(relative)
    if path.is_absolute() or not path.parts or '..' in path.parts:
        raise ValueError('Expected a project-relative path: ' + str(relative))
    destination = root / path
    if destination.is_symlink() or not destination.resolve().is_relative_to(root.resolve()):
        raise ValueError('Unsafe destination: ' + str(relative))
    return destination


def install(root, host='.agents', mode='apply', initialize=True):
    root = Path(root).resolve()
    if not root.is_dir():
        raise ValueError('Target project directory does not exist: ' + str(root))
    host = resolve_host(host)
    host_path = within(root, host)
    protected = {'.git', '.devflow', 'docs', 'artifacts', 'skills', 'shared'}
    # Every path component matters: `.git/devflow` is just as unsafe as `.git`.
    if host_path == root or any(component in protected for component in Path(host).parts):
        raise ValueError('Use a dedicated host directory, such as .agents')
    if host_path.exists() and not host_path.is_dir():
        raise ValueError('Host path is not a directory: ' + host)
    manifest_path = within(root, str(Path(host) / '.devflow-skills.json'))
    try:
        previous = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    except (ValueError, UnicodeDecodeError) as error:
        raise ValueError('Invalid ownership manifest: ' + str(error)) from error
    if not isinstance(previous, dict) or not isinstance(previous.get('files', {}), dict):
        raise ValueError('Invalid ownership manifest schema')
    owned = previous.get('files', {})
    for rel, value in owned.items():
        if not isinstance(rel, str) or not isinstance(value, str) or len(value) != 64 or any(c not in '0123456789abcdef' for c in value):
            raise ValueError('Invalid ownership manifest entry')
    for relative in owned:
        destination = within(root, relative).resolve()
        if destination == host_path.resolve() or not destination.is_relative_to(host_path.resolve()):
            raise ValueError('Unsafe manifest path: ' + str(relative))
    desired = {}
    if mode != 'uninstall':
        for directory in ('skills', 'shared'):
            for source in sorted((KIT / directory).rglob('*')):
                if source.is_file():
                    relative = str(Path(host) / source.relative_to(KIT))
                    desired[relative] = source.read_bytes()
    actions = []
    conflicts = []
    for relative in sorted(set(owned) | set(desired)):
        destination = within(root, relative)
        if destination.exists():
            if not destination.is_file():
                conflicts.append(relative)
                continue
            current = digest(destination.read_bytes())
            if relative not in owned or current != owned[relative]:
                conflicts.append(relative)
                continue
        if relative in desired:
            action = 'preserve' if destination.exists() and digest(desired[relative]) == owned.get(relative) else 'write'
        else:
            action = 'remove' if destination.exists() else 'absent'
        actions.append({'path': relative, 'action': action})
    if mode == 'validate':
        if not manifest_path.is_file():
            conflicts.append(str(manifest_path.relative_to(root)))
        for relative, content in desired.items():
            destination = within(root, relative)
            if not destination.is_file() or digest(destination.read_bytes()) != digest(content):
                conflicts.append(relative)
    scaffolds = {}
    folders = []
    if initialize and mode != 'uninstall':
        for relative in FOLDERS:
            destination = within(root, relative)
            if destination.exists() and not destination.is_dir():
                conflicts.append(relative)
            folders.append({'path': relative, 'action': 'preserve' if destination.exists() else 'create'})
        scaffolds = {
            'AGENTS.md': (KIT / 'AGENTS.md').read_bytes(),
            'docs/README.md': b'# Engineering documentation\n\nStarter documents are not approved requirements.\n\n- 00-project/: project foundations, providers, and memory\n- 01-product/: product scope and discovery\n- 02-requirements/: software, feature, and milestone requirements\n- 03-architecture/: architecture and decisions\n- 04-design/: component designs\n- 05-delivery/: roadmap and development steps\n- 06-quality/: test specifications and verification reports\n- 07-release-operations/: release assessments\n\nFeature delivery artifacts belong in ../artifacts/{work-id}/.\n',
            'docs/00-project/memory/README.md': b'# Project memory\n\nStore durable, source-linked findings here when needed. Do not infer approval or store conversation caches.\n',
            'docs/01-product/product-definition.md': b'# Product definition\n\nStatus: NOT_STARTED\n\n## Problem and users\n\n## Scope\n\n## Non-goals\n\n## Open questions\n',
        }
        for source in sorted((KIT / 'workspace-assets/project-foundation').glob('*.md')):
            scaffolds['docs/00-project/' + source.name] = source.read_bytes()
        for name in ('open-code-review.md', 'gitnexus.md', 'codebase-memory-mcp.md'):
            scaffolds['docs/00-project/providers/' + name] = (KIT / 'workspace-assets/project-foundation/providers' / name).read_bytes()
        for relative in scaffolds:
            destination = within(root, relative)
            if destination.exists() and not destination.is_file():
                conflicts.append(relative)
            actions.append({'path': relative, 'action': 'preserve' if destination.exists() else 'create'})
    if mode == 'validate' and initialize:
        for folder in folders:
            if not within(root, folder['path']).is_dir():
                conflicts.append(folder['path'])
        for relative in scaffolds:
            if not within(root, relative).is_file():
                conflicts.append(relative)
    if conflicts:
        raise ValueError('Installation blocked: ' + ', '.join(sorted(set(conflicts))))
    if mode in {'apply', 'uninstall'}:
        originals = {}
        for action in actions:
            if action['action'] in {'remove', 'write', 'create'}:
                path = within(root, action['path'])
                originals[path] = path.read_bytes() if path.is_file() else None
        originals[manifest_path] = manifest_path.read_bytes() if manifest_path.is_file() else None
        try:
            return apply_changes(root, host, mode, desired, actions, scaffolds, folders, manifest_path)
        except Exception:
            for path, content in reversed(list(originals.items())):
                if content is None:
                    path.unlink(missing_ok=True)
                else:
                    atomic_write(path, content)
            raise
    return result(root, host, mode, folders, actions)


def result(root, host, mode, folders, actions):
    return {'mode': mode, 'status': 'PASS', 'target': str(root), 'host': host,
            'skill_count': len(list((KIT / 'skills').glob('*/SKILL.md'))),
            'folders': folders, 'files': actions}


def apply_changes(root, host, mode, desired, actions, scaffolds, folders, manifest_path):
    for action in actions:
        relative = action['path']
        destination = within(root, relative)
        if action['action'] == 'remove':
            destination.unlink()
        elif relative in desired and action['action'] == 'write':
            destination.parent.mkdir(parents=True, exist_ok=True)
            if destination.exists():
                backup = host + '/.devflow-install-backups/' + relative
                atomic_write(within(root, backup), destination.read_bytes())
            atomic_write(destination, desired[relative])
    if mode == 'apply':
        for folder in folders:
            within(root, folder['path']).mkdir(parents=True, exist_ok=True)
        for relative, content in scaffolds.items():
            destination = within(root, relative)
            destination.parent.mkdir(parents=True, exist_ok=True)
            if not destination.exists():
                with destination.open('xb') as stream:
                    stream.write(content)
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        atomic_write(manifest_path, (json.dumps({'files': {p: digest(c) for p, c in desired.items()}}, indent=2) + '\n').encode())
    elif manifest_path.exists():
        manifest_path.unlink()
    return result(root, host, mode, folders, actions)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--target', default='.')
    parser.add_argument('--host', default='codex', help='codex (default), claude, or custom project-relative host directory')
    modes = parser.add_mutually_exclusive_group()
    for name in ('apply', 'dry-run', 'validate', 'uninstall'):
        modes.add_argument('--' + name, dest='mode', action='store_const', const=name)
    parser.set_defaults(mode='apply', initialize=True)
    parser.add_argument('--init', dest='initialize', action='store_true')
    parser.add_argument('--no-init', dest='initialize', action='store_false')
    args = parser.parse_args()
    try:
        result = install(args.target, args.host, args.mode, args.initialize)
        print(json.dumps(result, indent=2))
    except (OSError, ValueError) as error:
        parser.exit(1, str(error) + '\n')


if __name__ == '__main__':
    main()
