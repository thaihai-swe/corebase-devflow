"""Install and upgrade CoreBase DevFlow skills and zero-dependency shared runtime.

Central .corebase-devflow/manifest.json records managed file ownership, kit version,
and registered hosts. Supports --apply, --upgrade, --dry-run, --validate, --uninstall,
and --template-diff. Never overwrites project-owned files.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import posixpath
import re
import sys
import tempfile
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT / 'runtime'))
from devflow_runtime import __version__
from devflow_runtime.ocr_setup import OCR_PACKAGE, install_plan, setup_ocr
from devflow_runtime.dashboard import ASSET_FILES
from devflow_runtime.common import (MANAGED_GITIGNORE, PROJECT_DOCUMENTS, OPTIONAL_DOCUMENTS,
                                    DOCUMENT_FOLDERS, LEGACY_DOCUMENTS, file_lock, load_project_paths)
from devflow_runtime.workflow.workspace import WORKSPACE_DIRS, layout_issues

SHARED_HOME = '.corebase-devflow'
MANIFEST = SHARED_HOME + '/manifest.json'
PENDING = SHARED_HOME + '/.devflow-install-pending.json'
INSTALL_LOCK = SHARED_HOME + '/.devflow-install.lock'
MUTATING_MODES = ('apply', 'upgrade', 'uninstall')

RUNTIME_SOURCES = {
    'bin/corebase-devflow': 'runtime/bin/corebase-devflow',
    'bin/corebase-devflow.cmd': 'runtime/bin/corebase-devflow.cmd',
}
for _asset in ASSET_FILES:
    _path = 'devflow_runtime/dashboard/assets/' + _asset
    RUNTIME_SOURCES[_path] = 'runtime/' + _path
for _source in sorted((KIT / 'runtime/devflow_runtime').rglob('*.py')):
    if _source.is_file() and '__pycache__' not in _source.parts:
        RUNTIME_SOURCES[_source.relative_to(KIT / 'runtime').as_posix()] = _source.relative_to(KIT).as_posix()

TOPICS = sorted({p.split('/')[1] for p in OPTIONAL_DOCUMENTS} | {p.split('/')[0] for p in DOCUMENT_FOLDERS})
CLAUDE_TOOL_PROFILES = {
    'read_only': 'Read, Glob, Grep, Bash(./.corebase-devflow/bin/corebase-devflow:*), Bash(corebase-devflow:*)',
    'docs_only': 'Read, Glob, Grep, Edit, Write, Bash(./.corebase-devflow/bin/corebase-devflow:*), Bash(corebase-devflow:*)',
    'diagnostics': 'Read, Glob, Grep, Edit, Write, Bash',
    'code_and_tests': 'Read, Glob, Grep, Edit, Write, Bash',
}
# Data-driven host surface registry (paths, aliases, and frontmatter policy per host).
PROVIDER_GUIDES = {
    'native': 'Native only — repository search, editing and project checks',
    'gitnexus': 'GitNexus — explore code relationships and change impact',
    'context-mode': 'Context Mode — filter bulky logs and search results',
    'open-code-review': 'OpenCodeReview delegation — host-model code review (setup offered separately)',
}


def provider_choices(value):
    if not isinstance(value, str):
        raise ValueError('Expected tool provider names')
    names = list(dict.fromkeys(part.strip() for part in value.split(',')))
    if any(name not in PROVIDER_GUIDES for name in names) or ('native' in names and len(names) > 1):
        raise ValueError('Choose native alone or a comma-separated list of gitnexus, context-mode, open-code-review')
    return names


def provider_guidance(choice):
    names = provider_choices(choice)
    steps = []
    if 'gitnexus' in names:
        steps.append('GitNexus: reuse or configure the MCP connection in your coding host. '
                     'Check repository and index freshness; confirm results in source. '
                     'https://github.com/abhigyanpatwari/GitNexus')
    if 'context-mode' in names:
        steps.append('Context Mode: configure the plugin in your coding host. Test with non-sensitive output '
                     'and a known failure; preserve raw evidence and exit codes. https://github.com/mksglu/context-mode')
    if 'open-code-review' in names:
        steps.append('OpenCodeReview: use OCR delegation in devflow-quality-verify; the host model reviews code. '
                     'Use --install-ocr for global installation via npm, or reuse an existing OCR. No OCR API key. '
                     'Host permissions, costs and data boundaries still apply; findings are not acceptance. '
                     'https://www.npmjs.com/package/@alibaba-group/open-code-review')
    return steps


PREVIEW_HOSTS = {'copilot': '.github', 'cursor': '.cursor', 'kiro': '.kiro', 'kiro-cli': '.kiro'}
HOST_SURFACES = {
    '.agents': {
        'aliases': ('codex',),
        'skills_subdir': 'skills',
        'inject_disable_model_invocation': False,
        'tool_profiles': None,
    },
    '.claude': {
        'aliases': ('claude', 'claude-code'),
        'skills_subdir': 'skills',
        'inject_disable_model_invocation': True,
        'tool_profiles': CLAUDE_TOOL_PROFILES,
    },
    '.opencode': {
        'aliases': ('opencode',),
        'skills_subdir': 'skills',
        'inject_disable_model_invocation': False,
        'tool_profiles': None,
    },
}
HOST_ALIASES = {alias: surface_dir for surface_dir, spec in HOST_SURFACES.items() for alias in spec['aliases']}


def resolve_host(host: str) -> str:
    return HOST_ALIASES.get(host, host)


def digest(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def atomic_write(path: Path, content: bytes, executable: bool = False) -> None:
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


def within(root: Path, relative: str) -> Path:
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


def safe_host(root: Path, name: str) -> str:
    name = resolve_host(name)
    path = within(root, name)
    reserved = {'.git', '.devflow', SHARED_HOME, 'docs', 'milestones', 'artifacts', 'skills', 'shared', 'tools'}
    if path == root or any(part in reserved for part in Path(name).parts):
        raise ValueError('Host directory overlaps a protected project area: ' + name)
    if path.exists() and not path.is_dir():
        raise ValueError('Host path is not a directory: ' + name)
    return name


def validate_hashmap(root: Path, files: dict, prefix: str) -> None:
    if not isinstance(files, dict):
        raise ValueError('Invalid managed file map')
    for path, sha in files.items():
        if not isinstance(path, str) or not path.startswith(prefix + '/'):
            raise ValueError('Managed file not under expected owner: ' + str(path))
        if not isinstance(sha, str) or re.fullmatch('[a-f0-9]{64}', sha) is None:
            raise ValueError('Invalid managed file digest: ' + path)
        within(root, path)


def load_state(root: Path) -> dict:
    path = within(root, MANIFEST)
    if not path.exists():
        return {'schema': 'devflow-manifest', 'kit_version': __version__, 'foundations': False, 'documentation': 'foundation', 'hosts': {}, 'shared': {'files': {}}}
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
    except (ValueError, UnicodeDecodeError) as exc:
        raise ValueError('Malformed central manifest: ' + str(exc)) from exc
    if not isinstance(data, dict) or not {'schema', 'hosts', 'shared'}.issubset(data) or data['schema'] not in ('devflow-manifest', 2):
        raise ValueError('Unsupported central manifest schema')
    hosts, shared = data['hosts'], data['shared']
    if not isinstance(hosts, dict) or not isinstance(shared, dict) or set(shared) != {'files'}:
        raise ValueError('Malformed central manifest host/shared registry')
    validate_hashmap(root, shared['files'], SHARED_HOME)
    if MANIFEST in shared['files']:
        raise ValueError('Manifest must not own itself')
    for host, record in hosts.items():
        safe_host(root, host)
        if (not isinstance(record, dict) or 'files' not in record
                or not set(record).issubset({'files', 'host_policy', 'provider_guide'})
                or ('host_policy' in record and not isinstance(record['host_policy'], bool))):
            raise ValueError('Malformed host entry')
        if record.get('provider_guide') == 'both':  # Pre-multiselect manifests
            record['provider_guide'] = 'gitnexus,context-mode'
        provider_choices(record.get('provider_guide', 'native'))
        validate_hashmap(root, record['files'], host)
    return data


def detect_stack(root: Path) -> dict:
    """Report root markers and allowlisted script names, never script bodies."""
    markers = {
        'pyproject.toml': 'Python', 'requirements.txt': 'Python', 'package.json': 'Node.js ecosystem',
        'tsconfig.json': 'TypeScript', 'go.mod': 'Go', 'Cargo.toml': 'Rust', 'pom.xml': 'Maven',
        'build.gradle': 'Gradle', 'build.gradle.kts': 'Gradle', 'package-lock.json': 'npm',
        'pnpm-lock.yaml': 'pnpm', 'yarn.lock': 'Yarn', 'Makefile': 'Make',
    }
    paths = []
    for name in (*markers, 'src', 'lib', 'app', 'packages', 'tests', 'test', 'scripts', 'migrations'):
        path = root / name
        if not path.is_symlink() and (path.is_file() if name in markers else path.is_dir()):
            paths.append(name)
    stack = [f'{markers[name]} (`{name}`)' for name in paths if name in markers]
    hints = {}
    if paths:
        hints['repository-map.md'] = ('No recognized root paths recorded. Add verified paths during discovery.',
                                     '\n'.join(f'- `{name}`' for name in paths))
    if stack:
        hints['project-profile.md'] = ('UNKNOWN (update during `devflow-product-discover`)',
                                       ', '.join(stack) + ' (DETECTED_REQUIRES_REVIEW)')
    if 'package.json' in paths:
        limit = 256 * 1024
        try:
            with (root / 'package.json').open('rb') as stream:
                raw = stream.read(limit + 1)
            package = json.loads(raw.decode('utf-8')) if len(raw) <= limit else None
        except (OSError, ValueError, RecursionError):
            package = None
        scripts = package.get('scripts') if isinstance(package, dict) else None
        if isinstance(scripts, dict):
            declared = [f'`{key}`' for key in ('build', 'lint', 'test', 'format', 'dev', 'start')
                        if isinstance(scripts.get(key), str) and scripts[key].strip()]
            if declared:
                hints['development-setup.md'] = ('- Build / lint / test commands: UNKNOWN',
                    '- Declared `package.json` scripts (not executed): ' + ', '.join(declared))
    return hints


def adapt_skill_entry(host: str, content: bytes, contract_path: Path | None = None, host_policy: bool = True) -> bytes:
    """Apply declarative HOST_SURFACES frontmatter policy during install only."""
    surface = HOST_SURFACES.get(host)
    if not host_policy or not surface or (not surface['inject_disable_model_invocation'] and not surface['tool_profiles']):
        return content
    text = content.decode('utf-8')
    if not text.startswith('---\n'):
        return content
    parts = text.split('\n---\n', 1)
    if len(parts) != 2:
        return content
    fm = parts[0]
    if surface['inject_disable_model_invocation'] and not re.search(r'^disable-model-invocation\s*:', fm, re.M):
        fm += '\ndisable-model-invocation: true'
    tool_profiles = surface['tool_profiles']
    if tool_profiles and contract_path and contract_path.is_file() and not re.search(r'^allowed-tools\s*:', fm, re.M):
        try:
            profile = json.loads(contract_path.read_text(encoding='utf-8')).get('tool_profile')
            if profile in tool_profiles:
                fm += '\nallowed-tools: ' + tool_profiles[profile]
        except (ValueError, OSError):
            pass
    return (fm + '\n---\n' + parts[1]).encode('utf-8')


def desired_files(host: str, include_shared: bool = True, host_policy: bool = True) -> dict[str, bytes]:
    files = {}
    skills_subdir = HOST_SURFACES.get(host, {}).get('skills_subdir', 'skills')
    for source in sorted((KIT / 'skills').rglob('*')):
        if source.is_symlink():
            raise ValueError('Symlink in packaged skills: ' + str(source))
        if source.is_file():
            raw = source.read_bytes()
            if source.name == 'SKILL.md':
                raw = adapt_skill_entry(host, raw, source.parent / 'references/contract.json', host_policy=host_policy)
            files[host + '/' + skills_subdir + '/' + source.relative_to(KIT / 'skills').as_posix()] = raw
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
        files[SHARED_HOME + '/.gitignore'] = MANAGED_GITIGNORE
        version_payload = json.dumps({'kit_version': __version__}, indent=2, sort_keys=True) + '\n'
        files[SHARED_HOME + '/VERSION'] = version_payload.encode('utf-8')
    return files


def starter_files(root: Path, topics=TOPICS) -> dict[str, bytes]:
    assets = KIT / 'workspace-assets/project-foundation'
    agents_source = KIT / 'AGENTS.md'
    if agents_source.is_symlink() or not agents_source.is_file():
        raise ValueError('Missing or unsafe root AGENTS.md')
    detected = detect_stack(root)
    scaffolds = {'AGENTS.md': agents_source.read_bytes()}
    for name, (destination, _) in PROJECT_DOCUMENTS.items():
        if destination in OPTIONAL_DOCUMENTS and destination.split('/')[1] not in topics:
            continue
        if any(within(root, old).is_file() for old in LEGACY_DOCUMENTS.get(destination, ())):
            continue
        source = assets / name
        if source.is_symlink():
            raise ValueError('Symlink in project foundation: ' + name)
        content = source.read_bytes()
        if name in detected:
            placeholder, hint = detected[name]
            content = content.replace(placeholder.encode(), hint.encode(), 1)
        scaffolds[destination] = content
    # Only link selected starters or existing equivalents; never rewrite a project index.
    routes = {}
    for path, _ in PROJECT_DOCUMENTS.values():
        if not path.startswith('docs/') or path.count('/') < 2:
            continue
        actual = next((p for p in (path, *LEGACY_DOCUMENTS.get(path, ()))
                       if p in scaffolds or within(root, p).is_file()), None)
        if actual:
            routes.setdefault(path.split('/')[1], []).append(actual)
    purposes = {
        'project': 'Find entry points, owners and setup',
        'product': 'Understand users and business rules',
        'requirements': 'Identify expected behavior and constraints',
        'architecture': 'Check boundaries and applicable decisions',
        'design': 'Trace interfaces and state changes',
        'engineering': 'Implement and verify against local standards',
        'delivery': 'Review release conditions',
        'operations': 'Deploy and recover',
        'knowledge': 'Investigate recurring failures and lessons',
    }
    for topic, purpose in purposes.items():
        paths = routes.get(topic)
        if not paths:
            continue
        links = [f'[{Path(p).stem}]({p[5:]})' for p in sorted(paths)]
        scaffolds['docs/index.md'] += f'\n### {purpose} ({topic})\n\n{" · ".join(links)}\n'.encode()
    scaffolds['docs/index.md'] += b'\n'
    primary = 'docs/requirements/functional-requirements.md'
    if primary not in scaffolds:
        legacy = next(p for p in LEGACY_DOCUMENTS[primary] if within(root, p).is_file())
        index = 'docs/requirements/index.md'
        scaffolds[index] = scaffolds[index].replace(b'(functional-requirements.md)',
                                                   f'({posixpath.relpath(legacy, "docs/requirements")})'.encode())
    return scaffolds


def _prune_empty_dirs(directory: Path, root: Path, stops: tuple[Path, ...]) -> None:
    """Remove empty managed subdirectories left behind after removing stale files."""
    cursor = directory
    while cursor != root and cursor not in stops:
        try:
            cursor.rmdir()
        except OSError:
            break
        cursor = cursor.parent


def foundation_conflicts(root: Path) -> list[str]:
    """Block initialization only on symlinks under docs/."""
    docs = within(root, 'docs')
    if not docs.is_dir():
        return []
    for directory, folders, names in os.walk(docs, followlinks=False):
        for name in sorted(folders) + sorted(names):
            path = Path(directory) / name
            if path.is_symlink():
                return [path.relative_to(root).as_posix()]
    return []


def existing_brownfield_docs(root: Path) -> list[str]:
    docs = within(root, 'docs')
    if not docs.is_dir():
        return []
    defaults = {path for path, _ in PROJECT_DOCUMENTS.values()}
    found = []
    for directory, folders, names in os.walk(docs, followlinks=False):
        folders.sort()
        for name in sorted(names):
            relative = (Path(directory) / name).relative_to(root).as_posix()
            if name.lower().endswith('.md') and relative not in defaults:
                found.append(relative)
                if len(found) >= 50:
                    return found
    return found


def validate_selection(docs, topics):
    if (docs not in ('full', 'foundation', 'applicable') or not isinstance(topics, (tuple, list))
            or any(t not in TOPICS for t in topics) or bool(topics) != (docs == 'applicable')):
        raise ValueError('Use --topic only with --docs applicable; select at least one topic')


def install(root: Path | str, host: str = 'codex', mode: str = 'apply', initialize: bool = True,
            host_policy: bool | None = None, docs=None, topics=(), provider_guide=None, *, recover=False,
            install_ocr=False, ocr_executable=None, skip_ocr=False) -> dict:
    if sum((bool(install_ocr), ocr_executable is not None, bool(skip_ocr))) > 1:
        raise ValueError("Choose only one OCR setup option")
    if (install_ocr or ocr_executable is not None or skip_ocr) and mode not in ("apply", "upgrade", "dry-run"):
        raise ValueError("OCR setup options require --apply, --upgrade or --dry-run")
    if not initialize:
        raise ValueError('Installation requires project initialization')
    root = Path(root).resolve()
    if not root.is_dir():
        raise ValueError('Target project does not exist')
    host = safe_host(root, host)
    if mode not in (*MUTATING_MODES, 'validate', 'dry-run', 'template-diff'):
        raise ValueError('Unknown installation mode')
    if provider_guide is not None and mode not in ('apply', 'dry-run', 'upgrade'):
        raise ValueError('Select a tool provider guide only for install, preview or upgrade')
    if provider_guide is not None:
        provider_choices(provider_guide)
    if docs is not None or topics:
        validate_selection(docs, topics)
    if recover and mode not in ('apply', 'upgrade'):
        raise ValueError('--recover requires --apply or --upgrade')
    if mode in MUTATING_MODES:
        lock_file = within(root, INSTALL_LOCK)
        lock_file.parent.mkdir(exist_ok=True)
        # Keep the lock file across uninstall so waiting processes share the same lock.
        with file_lock(lock_file):
            result = run_install(root, host, mode, host_policy, docs, topics, provider_guide, recover=recover)
    else:
        result = run_install(root, host, mode, host_policy, docs, topics, provider_guide)
    # External setup is deliberately outside the kit transaction. A dependency failure
    # never rolls back a successfully installed kit or deletes a global installation.
    if mode in ('apply', 'upgrade', 'dry-run'):
        result['kit_status'] = result['status']
        result['ocr_setup'] = setup_ocr(install=install_ocr, executable=ocr_executable,
                                      skip=skip_ocr, dry_run=mode == 'dry-run')
        if result['ocr_setup']['status'] == 'BLOCKED' and (install_ocr or ocr_executable is not None):
            result['status'] = 'PARTIAL'
    return result


def _managed_actions(root, before, expected_hashes, keep_shared, shared_owned, mode, recover):
    actions, conflicts = [], []
    for relative in sorted(set(before) | set(expected_hashes)):
        dest = within(root, relative)
        observed = None
        if dest.exists():
            if not dest.is_file():
                conflicts.append(relative)
                continue
            observed = digest(dest.read_bytes())
            # Recovery is explicit and only accepts bytes independently derived from this kit.
            resumed = recover and observed == expected_hashes.get(relative)
            if not resumed and observed != before.get(relative):
                conflicts.append(relative)
                continue
        if keep_shared and relative in shared_owned and observed is None:
            conflicts.append(relative)
        if relative in expected_hashes:
            action = 'write' if not dest.exists() or observed != expected_hashes[relative] else 'preserve'
        else:
            action = 'remove' if dest.exists() else 'absent'
        actions.append({'path': relative, 'action': action})
        if mode == 'validate' and relative in expected_hashes and observed != expected_hashes[relative]:
            conflicts.append(relative)
    return actions, conflicts


def _execute_plan(root, host, actions, folders, expected, scaffold, manifest_bytes, pending, receipt, recover):
    """Publish a checked plan, restoring prior contents on ordinary write failures."""
    previous = {}
    manifest = within(root, MANIFEST)
    tracked = [a['path'] for a in actions if a['action'] in ('write', 'remove', 'create')] + [MANIFEST]
    for p in sorted(set(tracked)):
        path = within(root, p)
        previous[p] = (path.read_bytes(), bool(path.stat().st_mode & 0o111)) if path.is_file() else None
    if receipt and not recover:
        atomic_write(pending, receipt)
    try:
        for item in actions:
            path = within(root, item['path'])
            if item['action'] == 'remove':
                path.unlink()
                _prune_empty_dirs(path.parent, root, (root / host, root / SHARED_HOME))
            elif item['action'] == 'write':
                atomic_write(path, expected[item['path']], executable=item['path'] == SHARED_HOME + '/bin/corebase-devflow')
            elif item['action'] == 'create':
                atomic_write(path, scaffold[item['path']])
        for folder in folders:
            within(root, folder['path']).mkdir(parents=True, exist_ok=True)
        if manifest_bytes is None:
            if manifest.exists():
                manifest.unlink()
        elif previous[MANIFEST] is None or previous[MANIFEST][0] != manifest_bytes:
            atomic_write(manifest, manifest_bytes)
    except Exception:
        for p, contents in reversed(list(previous.items())):
            path = within(root, p)
            if contents is None:
                if path.is_file():
                    path.unlink()
            else:
                atomic_write(path, contents[0], executable=contents[1])
        if receipt and not recover:
            pending.unlink()
        raise
    if receipt:
        pending.unlink()


def run_install(root: Path, host: str, mode: str, host_policy: bool | None, docs=None, topics=(), provider_guide=None, *, recover=False) -> dict:
    initialize = mode not in ('upgrade', 'uninstall')
    reconciliation = foundation_conflicts(root) if initialize else []
    brownfield = existing_brownfield_docs(root) if initialize and not reconciliation else []
    if reconciliation:
        initialize = False
    initialization = {
        'enabled': initialize,
        'reconciliation_paths': reconciliation,
        'existing_docs_detected': brownfield,
        'reason': 'Symlink under docs/ requires reconciliation; no document starters created' if reconciliation
        else 'Create missing project foundations only (existing files preserved)' if initialize
        else 'Preserve documents; ensure workspace directories exist' if mode == 'upgrade' else 'Project initialization disabled',
    }
    state = load_state(root)
    if provider_guide is None:
        provider_guide = state['hosts'].get(host, {}).get('provider_guide', 'native')
    if mode in ('apply', 'dry-run', 'upgrade'):
        initialization.update(provider_guide=provider_guide, provider_steps=provider_guidance(provider_guide))
    if docs is None and not topics:
        docs = state.get('documentation', 'full')
        topics = state.get('topics', [])
        validate_selection(docs, topics)
    selected = TOPICS if docs == 'full' else sorted(set(topics))
    initialization.update(documentation=docs, topics=selected)
    if mode == 'upgrade' and host not in state['hosts']:
        raise ValueError(f'Cannot upgrade {host}: not currently installed (run --apply first)')
    if host_policy is None:
        effective_host_policy = bool(state['hosts'].get(host, {}).get('host_policy', True)) if mode in ('validate', 'upgrade') else True
    else:
        effective_host_policy = bool(host_policy)
    host_owned = state['hosts'].get(host, {}).get('files', {})
    shared_owned = state['shared']['files']
    all_desired = {} if mode == 'uninstall' else desired_files(host, host_policy=effective_host_policy)
    host_desired = {p: v for p, v in all_desired.items() if p.startswith(host + '/')}
    shared_desired = {p: v for p, v in all_desired.items() if p.startswith(SHARED_HOME + '/')}
    keep_shared = mode == 'uninstall' and bool(set(state['hosts']) - {host})
    before = {**host_owned, **shared_owned}
    expected = {**host_desired, **shared_desired}
    expected_hashes = {p: digest(content) for p, content in expected.items()}
    if keep_shared:
        expected_hashes.update(shared_owned)
    workspace_folders = []
    if mode in ('apply', 'upgrade', 'dry-run', 'validate'):
        roots = load_project_paths(root)
        artifacts = within(root, roots['artifacts_root'])
        if artifacts.exists() and not artifacts.is_dir():
            raise ValueError('Expected artifact directory: ' + roots['artifacts_root'])
        for reserved in (host, 'docs', roots['docs_root'], *state['hosts']):
            other = root / reserved
            if artifacts.is_relative_to(other) or other.is_relative_to(artifacts):
                raise ValueError('Artifact root overlaps documentation or host: ' + reserved)
        workspace_folders = [roots['artifacts_root'] + '/' + name for name in WORKSPACE_DIRS]
    pending = within(root, PENDING)
    receipt = (json.dumps({'host': host, 'mode': mode, 'kit_version': __version__, 'files': expected_hashes,
                           'docs': docs, 'topics': sorted(set(topics)), 'host_policy': effective_host_policy,
                           'provider_guide': provider_guide, 'workspace_folders': workspace_folders}, sort_keys=True, indent=2) + '\n').encode()
    if recover:
        if not pending.is_file() or pending.stat().st_size != len(receipt) or pending.read_bytes() != receipt:
            raise ValueError('Recovery requires the original pending installation, kit and options')
    elif pending.exists() and mode in MUTATING_MODES:
        raise ValueError('Interrupted installation: review ' + PENDING + '; retry the original command with --recover')
    actions, conflicts = _managed_actions(root, before, expected_hashes, keep_shared, shared_owned, mode, recover)
    if mode == 'validate':
        conflicts.extend(layout_issues(artifacts))
        if host not in state['hosts'] or not within(root, MANIFEST).is_file():
            conflicts.append('No central installation for ' + host)
    scaffold = starter_files(root, selected) if initialize else {}
    doc_folders = ['docs/' + p for p in DOCUMENT_FOLDERS if p.split('/')[0] in selected] if initialize else []
    folders = []
    for p in workspace_folders + doc_folders:
        dest = within(root, p)
        if (dest.exists() or mode == 'validate') and not dest.is_dir():
            conflicts.append(p)
        folders.append({'path': p, 'action': 'preserve' if dest.exists() else 'create'})
    if initialize:
        for p in scaffold:
            dest = within(root, p)
            if dest.exists() and not dest.is_file():
                conflicts.append(p)
            actions.append({'path': p, 'action': 'preserve' if dest.exists() else 'create'})
    if mode == 'validate' and initialize:
        for p in scaffold:
            if not within(root, p).is_file():
                conflicts.append(p)
    if mode == 'template-diff':
        return {
            'mode': mode, 'status': 'PASS' if not conflicts else 'WARN',
            'initialization': initialization,
            'starter_comparison': [
                {'path': p, 'status': ('MISSING' if not within(root, p).exists()
                                       else 'UNCHANGED' if within(root, p).is_file() and within(root, p).read_bytes() == content
                                       else 'CUSTOMIZED'), 'source_sha256': digest(content)}
                for p, content in sorted(scaffold.items())
            ],
            'files_modified': 0,
        }
    if conflicts:
        raise ValueError('Installation blocked: ' + ', '.join(sorted(set(conflicts))))
    if mode in MUTATING_MODES:
        if mode in ('apply', 'upgrade'):
            if initialize:
                state.update(foundations=True, documentation=docs, topics=sorted(set(topics)))
            state['kit_version'] = __version__
            state['hosts'][host] = {
                'host_policy': effective_host_policy,
                'files': {p: expected_hashes[p] for p in host_desired},
            }
            if provider_guide != 'native':
                state['hosts'][host]['provider_guide'] = provider_guide
            state['shared'] = {'files': {p: expected_hashes[p] for p in shared_desired}}
        else:
            state['hosts'].pop(host, None)
        manifest_bytes = (json.dumps(state, indent=2, sort_keys=True) + '\n').encode() if state['hosts'] else None
        _execute_plan(root, host, actions, folders, expected, scaffold, manifest_bytes, pending,
                      receipt if mode != 'uninstall' else None, recover)
    summary = {k: sum(a['action'] == k for a in actions) for k in ('write', 'create', 'remove', 'preserve')}
    return {
        'mode': mode, 'status': 'PASS', 'kit_version': __version__, 'target': str(root), 'host': host,
        'skill_count': len(list((KIT / 'skills').glob('*/SKILL.md'))),
        'shared_runtime': SHARED_HOME, 'installed_hosts': sorted(state['hosts']),
        'initialization': initialization, 'summary': summary, 'folders': folders, 'files': actions,
    }


def choose(title, options, default=None, multiple=False):
    print('\n' + title)
    keys = list(options)
    for i, key in enumerate(keys, 1):
        print(f'  {i}. {options[key]}' + (' [default]' if key == default else ''))
    numbers = {str(i): key for i, key in enumerate(keys, 1)}
    while True:
        raw = input('Numbers separated by commas: ' if multiple else 'Choice: ').strip()
        if raw.lower() == 'q':
            raise EOFError
        if not raw and default is not None:
            return default
        values = [v.strip() for v in raw.split(',')]
        if (multiple or len(values) == 1) and all(v in numbers for v in values):
            selected = list(dict.fromkeys(numbers[v] for v in values))
            return selected if multiple else selected[0]
        print('Enter a listed number or q to cancel.')


def guided_install(target):
    root = Path(target).resolve()
    if not root.is_dir():
        raise ValueError('Target project does not exist')
    state = load_state(root)
    validate_selection(state.get('documentation', 'full'), state.get('topics', []))
    print(f'CoreBase DevFlow {__version__} | {root}\nEnter accepts a default. Type q to cancel.')
    mode = choose('What would you like to do?', {
        'apply': 'Install or reapply — add skills and missing project documents',
        'dry-run': 'Preview installation — see planned changes without writing',
        'validate': 'Validate — check managed files and selected starters',
        'upgrade': 'Upgrade — refresh managed files, leaving project documents alone',
        'template-diff': 'Compare templates — list missing or customized starters',
        'uninstall': 'Uninstall — remove managed files for one host, keeping project documents',
    }, 'apply')
    hosts = {'.agents': 'Codex — .agents/skills', '.claude': 'Claude Code — .claude/skills',
             '.opencode': 'OpenCode — .opencode/skills'}
    for path in state['hosts']:
        hosts[path] = hosts.get(path, path + '/skills') + ' (installed)'
    preferred = next(iter(state['hosts']), '.agents')
    host = choose('Coding host', {**hosts, '': 'Other — custom directory or preview layout'}, preferred)
    if not host:
        host = choose('Other host', {**{v: f'{k} — {v}/skills (preview only)' for k, v in PREVIEW_HOSTS.items()},
                                     '': 'Custom — enter a project-relative directory'})
        if not host:
            host = input('Host directory: ').strip()
            if host.lower() == 'q':
                raise EOFError
            host = safe_host(root, host)
    docs, topics, policy = None, [], None
    if mode in ('apply', 'dry-run', 'template-diff'):
        saved = state.get('documentation', 'full')
        docs = choose('Project documents', {
            'full': 'Full — 26 documents and all collection folders',
            'foundation': 'Foundation — 15 essential documents',
            'applicable': 'Applicable — foundation plus topics you select',
        }, saved)
        if docs == 'applicable':
            descriptions = {
                'project': 'Optional tool providers', 'product': 'Business rules',
                'requirements': 'Capability specifications folder',
                'architecture': 'Deployment, decisions and diagrams',
                'design': 'API, data, components and flows',
                'engineering': 'Security and performance',
                'delivery': 'Roadmap and releases', 'operations': 'Deployment guide and runbooks',
                'knowledge': 'Lessons, patterns and incidents',
            }
            previous = state.get('topics') if saved == 'applicable' else None
            title = 'Additional topics' + (' (Enter to keep ' + ', '.join(previous) + ')' if previous else '')
            topics = choose(title, {t: t.title() + ' — ' + desc for t, desc in descriptions.items()}, previous, True)
    guide = None
    if mode in ('apply', 'dry-run', 'upgrade'):
        saved_guides = provider_choices(state['hosts'].get(host, {}).get('provider_guide', 'native'))
        title = ('Tool providers (setup guidance only; no tools installed or enabled)\n'
                 'Enter to keep: ' + ', '.join(saved_guides))
        while True:
            choices = choose(title, PROVIDER_GUIDES, saved_guides, multiple=True)
            if 'native' not in choices or len(choices) == 1:
                guide = ','.join(choices)
                break
            print('Select Native only by itself or combine optional providers.')
    if host == '.claude' and mode in ('apply', 'dry-run', 'upgrade'):
        policy = choose('Claude Code skill settings', {
            True: 'Host policy — disable model invocation and include skill tool lists',
            False: 'Plain skill files — omit Claude-specific policy fields',
        }, state['hosts'].get(host, {}).get('host_policy', True))
    ocr_choice, ocr_executable = 'check', None
    if mode in ('apply', 'upgrade'):
        print('\nCode review uses OCR delegation: the host model reviews code. No OCR API key. '
              'Host usage limits, costs and data permissions still apply.')
        ocr_choice = choose('OpenCodeReview CLI setup', {
            'install': 'Install/update ' + OCR_PACKAGE + ' globally with npm',
            'check': 'Use existing OCR on PATH / provide executable path',
            'skip': 'Skip for now — code-change review will be BLOCKED',
        }, 'check')
        if ocr_choice == 'check':
            ocr_executable = input('OCR executable (Enter for ocr on PATH; q cancels): ').strip() or None
            if ocr_executable == 'q':
                raise EOFError
        if ocr_choice == 'install':
            plan = install_plan()
            print('OCR installation disclosure:', json.dumps(plan, indent=2))
            if plan['status'] == 'BLOCKED':
                print('OCR cannot be installed now; kit installation can continue without it.')
    print(f'\nReview: {mode} | {root} | {host}/skills')
    if docs:
        print('Documents:', docs, ', '.join(topics))
    if guide:
        print('Tool providers:', '; '.join(PROVIDER_GUIDES[name] for name in choices))
    if policy is not None:
        print('Claude host policy:', 'on' if policy else 'off')
    if mode in MUTATING_MODES:
        if input(f'Confirm {mode}? [y/N] ').strip().lower() not in ('yes', 'y'):
            raise EOFError
    result = install(root, host, mode, host_policy=policy, docs=docs, topics=topics, provider_guide=guide,
                     install_ocr=ocr_choice == 'install', ocr_executable=ocr_executable, skip_ocr=ocr_choice == 'skip')
    print(f"{result['status']} — {mode}")
    if 'ocr_setup' in result:
        print('OCR setup:', json.dumps(result['ocr_setup'], indent=2))
    for step in result['initialization'].get('provider_steps', []):
        print('Optional host setup:', step)
    for row in result.get('starter_comparison', []):
        print(row['status'], row['path'])
    if mode == 'dry-run':
        for row in result['folders'] + result['files']:
            if row['action'] != 'preserve':
                print(row['action'], row['path'])
    if 'summary' in result:
        print('Files:', ', '.join(f'{k}: {v}' for k, v in result['summary'].items()))
    if result['initialization']['reconciliation_paths']:
        print(result['initialization']['reason'])
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--recover', action='store_true', help='Resume reviewed interrupted apply/upgrade with identical kit and options')
    parser.add_argument('--target', default='.')
    ui = parser.add_mutually_exclusive_group()
    ui.add_argument('--interactive', action='store_true', help='Show the guided menu (default for target-only terminal use)')
    ui.add_argument('--non-interactive', action='store_true', help='Skip menus and print JSON')
    hosts = parser.add_mutually_exclusive_group()
    hosts.add_argument('--host')
    hosts.add_argument('--preview-host', choices=tuple(PREVIEW_HOSTS), help='Install a preview skill layout; discovery not verified')
    modes = parser.add_mutually_exclusive_group()
    for name in ('apply', 'upgrade', 'dry-run', 'validate', 'uninstall', 'template-diff'):
        modes.add_argument('--' + name, dest='mode', action='store_const', const=name)
    parser.add_argument('--docs', choices=('full', 'foundation', 'applicable'), help='Project documents (default: foundation on first install)')
    parser.add_argument('--topic', choices=TOPICS, action='append', default=[], help='Repeat for each applicable documentation area')
    parser.add_argument('--provider-guide', help='Guidance only: native or comma-separated gitnexus,context-mode,open-code-review')
    ocr = parser.add_mutually_exclusive_group()
    ocr.add_argument('--install-ocr', action='store_true', help='Install or update OCR globally with npm only (@latest), including package install scripts')
    ocr.add_argument('--ocr-executable', help='Check an existing OCR executable; never install or upgrade it')
    ocr.add_argument('--skip-ocr', action='store_true', help='Skip OCR checks and installation; code-change review remains unavailable')
    parser.add_argument('--host-policy', dest='host_policy', action='store_true')
    parser.add_argument('--no-host-policy', dest='host_policy', action='store_false')
    parser.set_defaults(host_policy=None)
    a = parser.parse_args()
    configured = a.recover or a.install_ocr or a.skip_ocr or a.ocr_executable is not None or any(v is not None for v in (a.host, a.preview_host, a.mode, a.docs, a.host_policy, a.provider_guide)) or a.topic
    if a.interactive and configured:
        parser.error('Use --interactive with --target only; choose the remaining options in the menu')
    try:
        if a.interactive or (not configured and not a.non_interactive and sys.stdin.isatty() and sys.stdout.isatty()):
            result = guided_install(a.target)
            if result['status'] == 'PARTIAL':
                parser.exit(1)
            return
        result = install(a.target, PREVIEW_HOSTS.get(a.preview_host, 'codex' if a.host is None else a.host), a.mode or 'apply',
                         host_policy=a.host_policy, docs=a.docs, topics=a.topic, provider_guide=a.provider_guide, recover=a.recover,
                         install_ocr=a.install_ocr, ocr_executable=a.ocr_executable, skip_ocr=a.skip_ocr)
        print(json.dumps(result, indent=2))
        if result['status'] == 'PARTIAL':
            parser.exit(1)
    except (EOFError, KeyboardInterrupt):
        parser.exit(130, '\nCancelled.\n')
    except (ValueError, OSError) as error:
        parser.exit(1, str(error) + '\n')


if __name__ == '__main__':
    main()
