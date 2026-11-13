"""Build a deterministic, clean CoreBase DevFlow ZIP distribution."""
from __future__ import annotations

import argparse
import os
import zipfile
from pathlib import Path

SKIP_PARTS = {'__MACOSX', '.git', '__pycache__', '.pytest_cache', '.mypy_cache',
              '.DS_Store', '.ruff_cache', '.venv', '.tox', 'infographics', 'specharness', '.coverage'}
SKIP_SUFFIXES = {'.pyc', '.pyo', '.swp'}
PACKAGE_FILES = {'README.md', 'AGENTS.md', 'install.sh'}
PACKAGE_TYPES = {
    'skills': {'.md', '.json'}, 'shared': {'.md', '.json'},
    'workspace-assets': {'.md'}, 'docs': {'.md', '.json'},
    'tools': {'.py', '.json'},
}
PACKAGE_EXACT = {'runtime/bin/corebase-devflow', '.github/workflows/validate.yml'}


def release_files(root):
    for p in sorted(root.rglob('*')):
        relative = p.relative_to(root)
        if p.is_symlink():
            raise ValueError('Refusing symlink in distribution: ' + str(p))
        if any(part.startswith('.') for part in relative.parts) and relative.as_posix() not in PACKAGE_EXACT:
            continue
        if relative.as_posix() not in PACKAGE_FILES | PACKAGE_EXACT and not (
                len(relative.parts) > 1 and p.suffix in PACKAGE_TYPES.get(relative.parts[0], set())):
            continue
        if not p.is_file() or any(x in SKIP_PARTS or x.startswith('._') for x in p.relative_to(root).parts):
            continue
        if p.suffix in SKIP_SUFFIXES:
            continue
        if p.is_symlink():
            raise ValueError('Refusing symlink in distribution: ' + str(p))
        yield p


def build(root, output):
    root = Path(root).resolve()
    output = Path(output).resolve()
    files = [p for p in release_files(root) if p.resolve() != output]
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in files:
            n = 'corebase-devflow/' + p.relative_to(root).as_posix()
            info = zipfile.ZipInfo(n, (2020, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o100755 if os.access(p, os.X_OK) else 0o100644) << 16
            z.writestr(info, p.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return len(files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    count = build(Path(__file__).resolve().parent.parent, args.output)
    print('Created {} files in {}'.format(count, args.output))


if __name__ == '__main__':
    main()
