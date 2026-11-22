"""Build a deterministic, clean CoreBase DevFlow ZIP distribution."""
from __future__ import annotations

import argparse
import os
import tempfile
import zipfile
from pathlib import Path

SKIP_PARTS = {'__MACOSX', '.git', '__pycache__', '.pytest_cache', '.mypy_cache',
              '.DS_Store', '.ruff_cache', '.venv', '.tox', 'infographics', 'specharness', '.coverage',
              'test-results', 'test-output', 'htmlcov', 'credentials', 'credentials.json',
              'id_rsa', 'id_ed25519', '.aws', '.ssh'}
SKIP_SUFFIXES = {'.pyc', '.pyo', '.swp'}
PACKAGE_FILES = {'README.md', 'AGENTS.md', 'install.sh', 'pyproject.toml', 'uv.lock', '.gitignore'}
PACKAGE_TYPES = {
    'skills': {'.md', '.json', '.yaml'}, 'shared': {'.md', '.json'},
    'workspace-assets': {'.md'}, 'docs': {'.md', '.json', '.png'},
    'tools': {'.py', '.json'}, 'runtime': {'.py'},
}
PACKAGE_EXACT = {'runtime/bin/corebase-devflow', '.github/workflows/validate.yml', '.gitignore'}


def release_files(root):
    root = Path(root)
    candidates = []
    for directory, folders, names in os.walk(root, followlinks=False):
        parent = Path(directory)
        retained = []
        for name in sorted(folders):
            path = parent / name
            if name in SKIP_PARTS or name.startswith('._') or (name.startswith('.') and name != '.github'):
                continue
            if parent == root and name not in PACKAGE_TYPES and name != '.github':
                # Still reject a symlink posing as a required package file.
                if path.is_symlink() and name in PACKAGE_FILES:
                    raise ValueError('Refusing symlink in distribution: ' + str(path))
                continue
            if path.is_symlink():
                raise ValueError('Refusing symlink in distribution: ' + str(path))
            retained.append(name)
        folders[:] = retained
        candidates.extend(parent / name for name in sorted(names))
    for path in sorted(candidates):
        relative = path.relative_to(root)
        if any(part in SKIP_PARTS or part.startswith('._') for part in relative.parts):
            continue
        if any(part.startswith('.') for part in relative.parts) and relative.as_posix() not in PACKAGE_EXACT:
            continue
        if relative.as_posix() not in PACKAGE_FILES | PACKAGE_EXACT and not (
                len(relative.parts) > 1 and path.suffix in PACKAGE_TYPES.get(relative.parts[0], set())):
            continue
        if path.is_symlink():
            raise ValueError('Refusing symlink in distribution: ' + str(path))
        if path.is_file() and path.suffix not in SKIP_SUFFIXES:
            yield path


def validate_distribution(root, files):
    """Check complete kit inputs; small release_files test fixtures remain supported."""
    if not (root / 'pyproject.toml').is_file() or not (root / 'skills').is_dir():
        return
    from check_contracts import check, reference_target
    from install_skills import RUNTIME_SOURCES
    failures = check(root)
    names = {p.relative_to(root).as_posix() for p in files}
    required = set(RUNTIME_SOURCES.values()) | {'install.sh', 'pyproject.toml', 'uv.lock'}
    for skill in (root / 'skills').iterdir():
        if skill.is_dir():
            required.update(p.relative_to(root).as_posix() for p in skill.rglob('*') if p.is_file() and p.suffix in ('.md', '.json', '.yaml'))
    failures.extend('Missing release input: ' + p for p in sorted(required - names))
    # Markdown links must resolve inside the selected distribution, not merely the checkout.
    import re
    from urllib.parse import unquote
    for path in files:
        if path.suffix != '.md':
            continue
        for ref in re.findall(r'\[[^\]]*\]\((<[^>]+>|[^)]+)\)', path.read_text()):
            ref = unquote(ref.strip('<>').split('#')[0].strip())
            if not ref or '://' in ref or ref.startswith(('mailto:', '{{')):
                continue
            target = reference_target(root, path, ref)
            if target is None:
                failures.append('Unmapped installed template reference: ' + ref)
                continue
            target = target.resolve()
            if not target.is_relative_to(root):
                failures.append('Release reference escapes package: ' + ref)
                continue
            relative = target.relative_to(root).as_posix()
            if relative not in names and not any(n.startswith(relative.rstrip('/') + '/') for n in names):
                failures.append('Reference excluded from release: ' + relative)
    if failures:
        raise ValueError('Invalid distribution:\n' + '\n'.join(failures))


def build(root, output, lean=False):
    root = Path(root).resolve()
    output = Path(output).resolve()
    files = [p for p in release_files(root) if p.resolve() != output]
    if lean:
        files = [p for p in files if not (p.relative_to(root).parts[:2] == ('docs', 'visualization') and p.suffix == '.png')]
    validate_distribution(root, files)
    output.parent.mkdir(parents=True, exist_ok=True)
    # A failed build must not replace an existing valid distribution.
    fd, temporary = tempfile.mkstemp(prefix='.devflow-release-', suffix='.zip', dir=output.parent)
    os.close(fd)
    try:
        with zipfile.ZipFile(temporary, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for p in files:
                relative = p.relative_to(root).as_posix()
                info = zipfile.ZipInfo('corebase-devflow/' + relative, (2020, 1, 1, 0, 0, 0))
                info.create_system = 3
                info.compress_type = zipfile.ZIP_DEFLATED
                # Canonical modes independent of extraction umask or checkout permissions.
                info.external_attr = (0o100755 if relative in {'install.sh', 'runtime/bin/corebase-devflow'} else 0o100644) << 16
                z.writestr(info, p.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
        os.replace(temporary, output)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return len(files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True)
    parser.add_argument('--lean', action='store_true', help='Exclude optional visualization PNGs; retain sources and validate links')
    args = parser.parse_args()
    count = build(Path(__file__).resolve().parent.parent, args.output, lean=args.lean)
    print('Created {} files in {}'.format(count, args.output))


if __name__ == '__main__':
    main()
