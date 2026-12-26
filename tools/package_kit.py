"""Build deterministic, explicitly scoped engineering kits for static distribution."""
import argparse
import gzip
import hashlib
import io
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'runtime'))
from devflow_runtime.common import PROJECT_DOCUMENTS
from devflow_runtime.dashboard import ASSET_FILES


def inventory():
    tracked = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0')
    files = {'install.sh', 'tools/install_skills.py', 'runtime/bin/corebase-devflow', 'runtime/bin/corebase-devflow.cmd'}
    starters = {'AGENTS.md', 'shared/policies/skill-document-matrix.md', *('workspace-assets/project-foundation/' + name for name in PROJECT_DOCUMENTS)}
    files.update('runtime/devflow_runtime/dashboard/assets/' + name for name in ASSET_FILES)
    for path in tracked:
        if (path.startswith('runtime/devflow_runtime/') and path.endswith('.py') or
                path.startswith(('skills/', 'shared/policies/', 'shared/schemas/')) and path.endswith(('.md', '.json'))):
            files.add(path)
    if not (files | {'AGENTS.md'}).issubset(tracked) or not all((ROOT / p).is_file() for p in starters) or sum(p.endswith('/SKILL.md') for p in files) != 16:
        raise ValueError('Incomplete tracked kit inventory')
    return files | starters


def build(output):
    output.mkdir(parents=True, exist_ok=True)
    paths = inventory()
    archive = output / 'kit.tar.gz'
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode='wb', mtime=0) as stream, tarfile.open(fileobj=stream, mode='w|') as tar:
        for relative in sorted(paths):
            path = ROOT / relative
            if path.is_symlink() or not path.is_file() or path.resolve() != path:
                raise ValueError('Unsafe package input: ' + relative)
            content = path.read_bytes()
            info = tarfile.TarInfo('corebase-devflow/' + relative)
            info.size = len(content)
            info.mode = 0o755 if relative in ('install.sh', 'runtime/bin/corebase-devflow') else 0o644
            tar.addfile(info, io.BytesIO(content))
    data = buf.getvalue()
    archive.write_bytes(data)
    digest = hashlib.sha256(data).hexdigest()
    (output / (archive.name + '.sha256')).write_text(digest + '\n', encoding='ascii')
    print(archive.name, len(data), digest)
    (output / 'bootstrap.sh').write_bytes((ROOT / 'bootstrap.sh').read_bytes())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    build(parser.parse_args().output)
