#!/usr/bin/env python3
"""Build a clean, reproducible commercial release ZIP archive with SHA-256 and extract-and-install smoke test."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KIT / 'runtime'))
from devflow_runtime import __version__  # noqa: E402

INCLUDE_TOP = (
    'README.md',
    'QUICKSTART.md',
    'AGENTS.md',
    'CHANGELOG.md',
    'CODEOWNERS',
    'LICENSE',
    'install.sh',
    'pyproject.toml',
    'docs',
    'evals',
    'runtime',
    'shared',
    'skills',
    'tests',
    'tools',
    'workspace-assets',
)
EXCLUDE_NAMES = frozenset({'.DS_Store', 'Thumbs.db', '__pycache__'})
EXCLUDE_SUFFIXES = frozenset({'.pyc', '.pyo', '.tmp', '.swp', '.bak'})
EXECUTABLE_PATHS = frozenset({'install.sh', 'runtime/bin/corebase-devflow'})


def iter_release_files(root: Path) -> list[Path]:
    files = []
    for name in INCLUDE_TOP:
        target = root / name
        if not target.exists():
            raise ValueError('Missing required release path: ' + name)
        if target.is_file():
            files.append(target)
        else:
            for p in sorted(target.rglob('*')):
                if p.is_symlink():
                    raise ValueError('Symlink not permitted in release package: ' + str(p))
                if not p.is_file():
                    continue
                if any(part in EXCLUDE_NAMES for part in p.parts) or p.suffix in EXCLUDE_SUFFIXES:
                    continue
                files.append(p)
    return sorted(files, key=lambda p: p.relative_to(root).as_posix())


def build_release(root: Path, out_dir: Path, version: str, smoke_test: bool = True) -> dict:
    files = iter_release_files(root)
    out_dir.mkdir(parents=True, exist_ok=True)
    prefix = f'corebase-devflow-{version}'
    zip_path = out_dir / f'{prefix}.zip'
    sha_path = out_dir / f'{prefix}.zip.sha256'

    with zipfile.ZipFile(zip_path, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for src in files:
            rel = src.relative_to(root).as_posix()
            arcname = f'{prefix}/{rel}'
            info = zipfile.ZipInfo(arcname, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            mode = 0o755 if rel in EXECUTABLE_PATHS else 0o644
            info.external_attr = (0o100000 | mode) << 16
            zf.writestr(info, src.read_bytes())

    digest = hashlib.sha256(zip_path.read_bytes()).hexdigest()
    sha_path.write_text(f'{digest}  {zip_path.name}\n', encoding='utf-8')

    smoke = 'SKIPPED'
    if smoke_test:
        with tempfile.TemporaryDirectory(prefix='devflow-release-smoke-') as tmp:
            extract_dir = Path(tmp) / 'extracted'
            target_dir = Path(tmp) / 'adopter'
            extract_dir.mkdir()
            target_dir.mkdir()
            with zipfile.ZipFile(zip_path, 'r') as zf:
                for member in zf.infolist():
                    zf.extract(member, extract_dir)
                    out_file = extract_dir / member.filename
                    unix_mode = (member.external_attr >> 16) & 0o777
                    if unix_mode and out_file.is_file():
                        os.chmod(out_file, unix_mode)
            kit_dir = extract_dir / prefix
            for host in ('codex', 'claude'):
                run = subprocess.run(
                    ['bash', str(kit_dir / 'install.sh'), '--target', str(target_dir), '--host', host, '--apply'],
                    capture_output=True, text=True, check=False,
                )
                if run.returncode != 0:
                    raise RuntimeError(f'Smoke install failed for {host}: {run.stderr or run.stdout}')
            doc = subprocess.run(
                [str(target_dir / '.corebase-devflow/bin/corebase-devflow'), 'doctor', '--project', str(target_dir)],
                capture_output=True, text=True, check=False,
            )
            if doc.returncode != 0:
                raise RuntimeError(f'Smoke doctor failed: {doc.stderr or doc.stdout}')
            smoke = 'PASS'

    return {
        'status': 'OK',
        'version': version,
        'archive': zip_path.as_posix(),
        'sha256_file': sha_path.as_posix(),
        'sha256': digest,
        'bytes': zip_path.stat().st_size,
        'file_count': len(files),
        'smoke_install': smoke,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out-dir', default=str(KIT / 'dist'))
    ap.add_argument('--version', default=__version__)
    ap.add_argument('--no-smoke', action='store_true')
    args = ap.parse_args(argv)
    result = build_release(KIT, Path(args.out_dir), args.version, smoke_test=not args.no_smoke)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
