"""Installation and launcher smoke tests for an extracted source kit."""
from __future__ import annotations

import hashlib
import json
import os
import shlex
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INSTALLER = ROOT / 'tools/install_skills.py'


def install_command(project, *args):
    launcher = [sys.executable, str(INSTALLER)] if os.name == 'nt' else ['bash', str(ROOT / 'install.sh')]
    return [*launcher, '--target', str(project), *args]


class DistributionTests(unittest.TestCase):
    def run_command(self, command, *, cwd=None, expected=0):
        env = dict(os.environ, PYTHON=sys.executable)
        result = subprocess.run(command, cwd=cwd, env=env, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, expected, result.stderr or result.stdout)
        return result.stdout

    def install(self, project, mode, host='codex'):
        return json.loads(self.run_command(install_command(project, '--host', host, '--' + mode)))

    def assert_empty_workspace(self, project):
        root = project / 'artifacts'
        self.assertEqual({p.name for p in root.iterdir()}, {'work', 'archive', 'milestones', 'releases'})
        for folder in root.iterdir():
            self.assertEqual(list(folder.iterdir()), [])

    def test_canonical_workspace_lifecycle_with_custom_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cfg = root / '.corebase-devflow/paths.json'
            cfg.parent.mkdir()
            cfg.write_text(json.dumps({'artifacts_root': 'engineering/changes'}))
            artifacts = root / 'engineering/changes'
            expected = {'work', 'archive', 'milestones', 'releases'}
            preview = self.install(root, 'dry-run')
            self.assertEqual({Path(row['path']).name for row in preview['folders']
                              if row['path'].startswith('engineering/changes/')}, expected)
            self.assertFalse(artifacts.exists())
            self.install(root, 'apply')
            self.assertEqual({p.name for p in artifacts.iterdir()}, expected)
            self.assertFalse((root / 'artifacts').exists())
            cli = [sys.executable, '-m', 'devflow_runtime.workflow.cli']
            env = dict(os.environ, PYTHONPATH=str(cfg.parent), PYTHONDONTWRITEBYTECODE='1')
            result = subprocess.run([*cli, 'init-work', '--type', 'EN', '--slug', 'cleanup'],
                                    cwd=root, env=env, capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(result.stdout)['workspace'], 'engineering/changes/work/EN-001-cleanup')
            owner = artifacts / 'work/EN-001-cleanup/requirements.md'
            owner.write_text('Project-owned')
            (artifacts / 'releases').rmdir()
            self.run_command(install_command(root, '--validate'), expected=1)
            self.assertFalse((artifacts / 'releases').exists())
            self.install(root, 'upgrade')
            self.install(root, 'validate')
            self.install(root, 'uninstall')
            self.assertEqual(owner.read_text(), 'Project-owned')
            self.assertEqual({p.name for p in artifacts.iterdir()}, expected)
            self.assertFalse((root / 'artifacts').exists())

    def test_workspace_conflicts_do_not_overwrite_or_migrate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            old = root / 'artifacts/FEAT-001-old/requirements.md'
            old.parent.mkdir(parents=True)
            old.write_text('Keep original')
            conflict = root / 'artifacts/archive'
            conflict.write_text('Not a folder')
            self.run_command(install_command(root, '--apply'), expected=1)
            self.assertEqual(conflict.read_text(), 'Not a folder')
            self.assertFalse((root / 'artifacts/work').exists())
            conflict.unlink()
            self.install(root, 'apply')
            self.assertEqual(old.read_text(), 'Keep original')
            self.assertEqual(list((root / 'artifacts/work').iterdir()), [])
            self.run_command(install_command(root, '--validate'), expected=1)

    def test_invalid_root_never_falls_back_to_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cfg = root / '.corebase-devflow/paths.json'
            cfg.parent.mkdir()
            for value in ('../outside', '.git/work', '.corebase-devflow/cache', 'docs/work', '.agents/skills'):
                cfg.write_text(json.dumps({'artifacts_root': value}))
                self.run_command(install_command(root, '--apply'), expected=1)
                self.assertFalse((root / 'artifacts').exists())

    @unittest.skipIf(os.name == 'nt', 'Bash bootstrap')
    def test_pinned_archive_integrity(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root / 'kit.tar.gz'
            script = root / 'install.sh'
            script.write_text('touch "$1"\n', encoding='utf-8')
            marker = root / 'installed'
            with tarfile.open(archive, 'w:gz') as bundle:
                bundle.add(script, 'kit/install.sh')
            env = dict(os.environ, PYTHON=sys.executable, DEVFLOW_REF='a' * 40, DEVFLOW_ARCHIVE_URL=archive.as_uri())
            env.pop('DEVFLOW_SHA256', None)
            for digest in (None, '0' * 64, hashlib.sha256(archive.read_bytes()).hexdigest()):
                if digest:
                    env['DEVFLOW_SHA256'] = digest
                run = subprocess.run(['bash', ROOT / 'bootstrap.sh', marker], env=env, capture_output=True, timeout=20)
                valid = digest == hashlib.sha256(archive.read_bytes()).hexdigest()
                self.assertEqual(run.returncode == 0, valid, run.stderr)
                self.assertEqual(marker.exists(), valid)

    @unittest.skipIf(os.name == 'nt', 'Bash bootstrap')
    def test_distributed_kit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            downloads = root / 'downloads'
            command = [sys.executable, ROOT / 'tools/package_kit.py', downloads]
            first = self.run_command(command)
            self.assertEqual(self.run_command(command), first)
            project = root / 'project'
            project.mkdir()
            archive = downloads / 'kit.tar.gz'
            self.assertEqual(list(downloads.glob('*.tar.gz')), [archive])
            digest = (downloads / (archive.name + '.sha256')).read_text().strip()
            self.assertEqual(hashlib.sha256(archive.read_bytes()).hexdigest(), digest)
            with tarfile.open(archive) as bundle:
                paths = [Path(m).relative_to('corebase-devflow') for m in bundle.getnames()]
            self.assertEqual(sum(p.name == 'SKILL.md' for p in paths), 16)
            for path in paths:
                self.assertNotIn(path.parts[0], ('docs', 'website', 'tests', 'evals', '.github'))
                self.assertNotIn(path.suffix, ('.png', '.webp', '.svg'))
            self.assertIn(Path('AGENTS.md'), paths)
            env = dict(os.environ, DEVFLOW_ARCHIVE_URL=archive.as_uri(), DEVFLOW_SHA256=digest, PYTHON=sys.executable)
            for mode in ('apply', 'validate', 'upgrade', 'uninstall'):
                args = ['bash', downloads / 'bootstrap.sh', '--target', project, '--' + mode]
                run = subprocess.run(args, env=env, capture_output=True, timeout=30)
                self.assertEqual(run.returncode, 0, run.stderr)
                self.assertTrue((project / 'docs/project/project-profile.md').is_file())
                self.assertFalse((project / 'docs/visualizations').exists())
                if mode == 'apply':
                    workflow = [project / '.corebase-devflow/bin/corebase-devflow', 'workflow']
                    plan = json.loads(self.run_command([*workflow, 'plan', '--intent', 'fix', '--signal', 'localized'], cwd=project))
                    self.assertEqual(plan['profile'], 'quick')
                    self.assertFalse(plan['next_skill_auto_invoked'])
                    proposals = json.loads(self.run_command([*workflow, 'improvements'], cwd=project))
                    self.assertEqual(proposals['proposals'], [])

    @unittest.skipIf(os.name == 'nt', 'POSIX terminal')
    def test_guided_terminal_default(self):
        import pty
        import select
        with tempfile.TemporaryDirectory() as tmp:
            master, slave = pty.openpty()
            try:
                with subprocess.Popen(install_command(tmp), stdin=slave, stdout=slave, stderr=slave) as child:
                    try:
                        for prompt, reply in [(b'Choice:', b''), (b'Choice:', b''), (b'Choice:', b''),
                                              (b'Numbers separated by commas:', b''), (b'Choice:', b'3'),
                                              (b'Confirm apply?', b'y'), (b'PASS', None)]:
                            output = b''
                            while prompt not in output:
                                self.assertTrue(select.select([master], [], [], 5)[0], output)
                                output += os.read(master, 8192)
                            if reply is not None:
                                os.write(master, reply + b'\n')
                        self.assertEqual(child.wait(timeout=5), 0)
                    finally:
                        child.kill()
                self.assertEqual(len(list((Path(tmp) / 'docs').rglob('*.md'))), 15)
            finally:
                os.close(master)
                os.close(slave)

    def test_guided_menu(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def menu(answers, code=0):
                proc = subprocess.run(install_command(tmp, '--interactive'), input=answers,
                                      text=True, capture_output=True, timeout=20)
                self.assertEqual(proc.returncode, code, proc.stderr + proc.stdout)
                return proc.stdout

            for answers in ('q\n', '', '1\n1\n1\n\n'):
                menu(answers, 130)
            self.assertIn('PASS', menu('2\n3\n2\n1\n'))
            self.assertIn('MISSING', menu('5\n1\n2\n'))
            self.assertEqual(list(root.iterdir()), [])
            output = menu('invalid\n1\n2\n3\n\n5,8\n1,4\n2,3,4\n2\n3\ny\n')
            self.assertIn('Enter a listed number', output)
            self.assertIn('Select Native only by itself', output)
            self.assertIn('Optional host setup: OpenCodeReview', output)
            self.assertIn('Optional host setup: GitNexus', output)
            self.assertIn('Optional host setup: Context Mode', output)
            self.assertIn('Documents: applicable design, operations', output)
            manifest = json.loads((root / '.corebase-devflow/manifest.json').read_text())
            self.assertFalse(manifest['hosts']['.claude']['host_policy'])
            self.assertEqual(manifest['topics'], ['design', 'operations'])
            self.assertIn('PASS', menu('3\n\n'))
            self.assertEqual(manifest['hosts']['.claude']['provider_guide'], 'gitnexus,context-mode,open-code-review')
            self.assertIn('Optional host setup: Context Mode', menu('4\n\n\n\n3\ny\n'))
            menu('6\n\nn\n', 130)
            self.assertTrue((root / '.claude/skills').is_dir())
            self.assertIn('PASS', menu('6\n\ny\n'))
            self.assertTrue((root / 'docs/index.md').is_file())

    def test_foundation_guidance_and_hints(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'src').mkdir()
            (root / 'pyproject.toml').touch()
            (root / 'package.json').write_text(json.dumps({'scripts': {
                'test': 'touch SHOULD_NOT_RUN', 'build': 'private-body', 'lint': False}}))
            self.install(root, 'apply')
            docs = root / 'docs'
            for page in docs.rglob('*.md'):
                self.assertFalse(page.read_text().startswith('---\n'), page)
                self.assertNotRegex(page.read_text(), r'(?m)^(?:type|status|owner|approval):')
                self.assertIn('<!-- devflow:starter -->', page.read_text(), page)
            setup = (docs / 'project/development-setup.md').read_text()
            self.assertIn('not executed): `build`, `test`', setup)
            self.assertNotIn('private-body', setup)
            self.assertFalse((root / 'SHOULD_NOT_RUN').exists())
            self.assertIn('Python (`pyproject.toml`)', (docs / 'project/project-profile.md').read_text())
            self.assertIn('`src`', (docs / 'project/repository-map.md').read_text())
            self.assertIn('## Regression testing', (docs / 'engineering/testing.md').read_text())
            self.assert_empty_workspace(root)

    def test_skip_unreliable_detection(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = root / 'package.json'
            for content in ('{', ' ' * 262145 + '{"scripts":{"test":"ignored"}}'):
                manifest.write_text(content)
                self.install(root, 'apply')
                setup = root / 'docs/project/development-setup.md'
                self.assertNotIn('Declared `package.json`', setup.read_text())
                setup.unlink()
            if os.name != 'nt':
                manifest.unlink()
                (root / 'other').write_text('{"scripts":{"test":"ignored"}}')
                manifest.symlink_to(root / 'other')
                self.install(root, 'apply')
                self.assertNotIn('Declared `package.json`', setup.read_text())

    def test_provider_guides(self):
        with tempfile.TemporaryDirectory() as tmp:
            for selection, expected in [('gitnexus,context-mode', ['GitNexus', 'Context Mode']), ('native', []),
                                        ('open-code-review', ['OpenCodeReview']),
                                        ('gitnexus,open-code-review', ['GitNexus', 'OpenCodeReview'])]:
                result = json.loads(self.run_command(install_command(tmp, '--dry-run', '--provider-guide', selection)))
                steps = result['initialization']['provider_steps']
                self.assertEqual([step.split(':')[0] for step in steps], expected)
            self.assertFalse(list(Path(tmp).iterdir()))

    def test_document_choices(self):
        for args, count in [((), 15), (('--docs', 'full'), 26), (('--docs', 'foundation'), 15),
                            (('--docs', 'applicable', '--topic', 'design', '--topic', 'operations'), 18)]:
            with self.subTest(args=args), tempfile.TemporaryDirectory() as tmp:
                project = Path(tmp)
                self.run_command(install_command(project, *args))
                self.install(project, 'validate')
                self.install(project, 'apply', 'claude')
                self.assertEqual(len(list((project / 'docs').rglob('*.md'))), count)
                index = (project / 'docs/index.md').read_text()
                self.assertIn('### Identify expected behavior and constraints (requirements)', index)
                self.assertEqual('### Deploy and recover (operations)' in index, count != 15)
                self.assertEqual('### Review release conditions (delivery)' in index, count == 26)
                self.assertFalse((project / 'docs/product/discovery.md').exists())
                check = subprocess.run([sys.executable, '-m', 'devflow_runtime.validators.check_cli',
                                        '--docs', '--knowledge-map', '--format', 'json'], cwd=project,
                                       env=dict(os.environ, PYTHONPATH=str(project / '.corebase-devflow')),
                                       capture_output=True, text=True, timeout=20)
                self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
                self.assertNotIn('MISSING_FRONTMATTER', [f['code'] for f in json.loads(check.stdout)['findings']])
                for name in ('devflow-product-define', 'devflow-planning-milestone'):
                    installed = project / '.agents/skills' / name / 'references/contract.json'
                    command = shlex.split(json.loads(installed.read_text())['entry_command'])
                    self.assertEqual(command[:3], ['corebase-devflow', 'context', 'get'])
                    result = subprocess.run([sys.executable, '-m', 'devflow_runtime.context.cli', *command[2:]],
                                            cwd=project, env=dict(os.environ, PYTHONPATH=str(project / '.corebase-devflow')),
                                            capture_output=True, text=True, timeout=20)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertIn('docs/index.md', result.stdout)
                self.assertEqual((project / 'docs/operations/runbooks').is_dir(), count != 15)
                self.assertEqual((project / 'docs/knowledge/incidents').is_dir(), count == 26)
                self.assert_empty_workspace(project)
                matrix = project / '.corebase-devflow/shared/policies/skill-document-matrix.md'
                for skill in (ROOT / 'skills').glob('*/SKILL.md'):
                    self.assertEqual(matrix.read_text().count('`' + skill.parent.name + '`'), 1)
                custom = project / 'docs/design/overview.md'
                custom.unlink()
                self.install(project, 'upgrade')
                self.assertFalse(custom.exists())
                self.install(project, 'apply')
                self.assertTrue(custom.is_file())

    def test_pre_selection_manifest_retains_full_layout(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            self.run_command(install_command(project, '--docs', 'full'))
            path = project / '.corebase-devflow/manifest.json'
            state = json.loads(path.read_text())
            del state['documentation'], state['topics']
            path.write_text(json.dumps(state))
            starter = project / 'docs/delivery/roadmap.md'
            starter.unlink()
            self.install(project, 'apply')
            self.assertTrue(starter.exists())
            self.assertEqual(json.loads(path.read_text())['documentation'], 'full')

    def test_legacy_document_ownership(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            legacy = project / 'docs/product/requirements.md'
            legacy.parent.mkdir(parents=True)
            legacy.write_text('Existing SRS')
            self.install(project, 'apply')
            self.install(project, 'validate')
            self.assertEqual(legacy.read_text(), 'Existing SRS')
            self.assertFalse((project / 'docs/requirements/functional-requirements.md').exists())
            self.assertIn('../product/requirements.md', (project / 'docs/requirements/index.md').read_text())

    def test_removed_install_option(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.run_command(install_command(tmp, '--no-init'), expected=2)
            self.assertFalse(list(Path(tmp).iterdir()))

    def test_legacy_manifest_upgrade_and_rollback(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / 'project'
            project.mkdir()
            owner = project / 'AGENTS.md'
            owner.write_bytes(b'Local instructions\n')
            self.install(project, 'apply')
            manifest = project / '.corebase-devflow/manifest.json'
            original = json.loads(manifest.read_bytes())
            manifest.write_text(json.dumps(dict(original, schema=2)), encoding='utf-8')
            self.install(project, 'validate')
            candidate = Path(tmp) / 'candidate'
            for folder in ('skills', 'runtime', 'shared', 'workspace-assets'):
                shutil.copytree(ROOT / folder, candidate / folder, ignore=shutil.ignore_patterns('__pycache__'))
            shutil.copy(ROOT / 'AGENTS.md', candidate)
            (candidate / 'tools').mkdir()
            installer = shutil.copy(INSTALLER, candidate / 'tools')
            with (candidate / 'runtime/devflow_runtime/common.py').open('a', encoding='utf-8') as source:
                source.write('\n# simulated candidate\n')
            self.run_command([sys.executable, installer, '--target', str(project), '--host', 'codex', '--upgrade'])
            self.assertNotEqual(json.loads(manifest.read_bytes())['shared'], original['shared'])
            self.install(project, 'upgrade')
            self.install(project, 'validate')
            self.assertEqual(json.loads(manifest.read_bytes())['shared'], original['shared'])
            self.assertEqual(owner.read_bytes(), b'Local instructions\n')

    def test_extracted_kit_installation_lifecycle(self):
        for brownfield in (False, True):
            with self.subTest(brownfield=brownfield), tempfile.TemporaryDirectory(prefix='devflow project ') as folder:
                project = Path(folder)
                owner_file = project / 'AGENTS.md'
                if brownfield:
                    owner_file.write_bytes(b'Project-owned instructions\n')
                before = sorted(project.iterdir())
                self.assertEqual(self.install(project, 'dry-run')['status'], 'PASS')
                self.assertEqual(sorted(project.iterdir()), before)
                for host in ('codex', 'claude'):
                    self.assertEqual(self.install(project, 'apply', host)['skill_count'], 16)
                    self.assertEqual(self.install(project, 'upgrade', host)['summary']['write'], 0)
                    self.assertEqual(self.install(project, 'validate', host)['status'], 'PASS')
                manifest_path = project / '.corebase-devflow/manifest.json'
                manifest = json.loads(manifest_path.read_bytes())
                for record in [manifest['shared'], *manifest['hosts'].values()]:
                    for path, expected in record['files'].items():
                        self.assertEqual(hashlib.sha256((project / path).read_bytes()).hexdigest(), expected, path)
                        self.assertNotIn(Path(path).parts[1], ('tools', 'tests', 'evals'))
                self.assertTrue((project / 'docs/requirements/functional-requirements.md').is_file())
                self.assert_empty_workspace(project)
                self.assertTrue(owner_file.is_file())
                for host in ('codex', 'claude'):
                    self.assertEqual(self.install(project, 'uninstall', host)['status'], 'PASS')
                    self.assertTrue(owner_file.is_file())
                    expected = b'Project-owned instructions\n' if brownfield else (ROOT / 'AGENTS.md').read_bytes()
                    self.assertEqual(owner_file.read_bytes(), expected)
                self.assertFalse(manifest_path.exists())

    def test_concurrent_installations_preserve_both_host_records(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            project = root / 'project'
            project.mkdir()
            owner_file = project / 'AGENTS.md'
            owner_file.write_bytes(b'Project-owned instructions\n')
            paused, release = root / 'paused', root / 'release'
            worker = """\
import sys
import time
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import install_skills
load = install_skills.load_state
def pause_after_read(root):
    state = load(root)
    Path(sys.argv[3]).touch()
    deadline = time.monotonic() + 15
    while not Path(sys.argv[4]).exists():
        if time.monotonic() >= deadline:
            raise TimeoutError('installer fixture was not released')
        time.sleep(0.01)
    return state
install_skills.load_state = pause_after_read
install_skills.install(sys.argv[2])
"""
            with subprocess.Popen(
                [sys.executable, '-c', worker, str(INSTALLER.parent), str(project), str(paused), str(release)],
                stderr=subprocess.PIPE, text=True,
            ) as first:
                try:
                    deadline = time.monotonic() + 10
                    while not paused.exists() and first.poll() is None and time.monotonic() < deadline:
                        time.sleep(0.01)
                    self.assertTrue(paused.exists(), 'first installer did not reach manifest read')
                    with subprocess.Popen(install_command(project, '--host', 'claude', '--apply'),
                                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as second:
                        try:
                            with self.assertRaises(subprocess.TimeoutExpired):
                                second.communicate(timeout=0.6)
                        finally:
                            release.touch()
                        stdout, stderr = second.communicate(timeout=20)
                        self.assertEqual(second.returncode, 0, stderr or stdout)
                finally:
                    release.touch()
                _, stderr = first.communicate(timeout=20)
                self.assertEqual(first.returncode, 0, stderr)
            self.assertEqual(self.install(project, 'validate')['installed_hosts'], ['.agents', '.claude'])
            self.assertEqual(self.install(project, 'validate', 'claude')['status'], 'PASS')
            self.assertEqual(owner_file.read_bytes(), b'Project-owned instructions\n')

    def test_installed_launcher_dispatch_and_exit_codes(self):
        with tempfile.TemporaryDirectory(prefix='devflow project ') as folder, tempfile.TemporaryDirectory() as other:
            project = Path(folder)
            self.install(project, 'apply')
            launcher = project / '.corebase-devflow/bin/corebase-devflow'
            if os.name == 'nt':
                launcher = launcher.with_suffix('.cmd')

            def invoke(*args, expected=0, cwd=project):
                command = [str(launcher), *args]
                if os.name == 'nt':
                    command = f'cmd.exe /d /s /v:off /c "{subprocess.list2cmdline(command)}"'
                return self.run_command(command, cwd=cwd, expected=expected)

            for subcommand in ('context', 'task', 'check', 'workflow', 'impact',
                               'quality', 'doctor', 'lifecycle'):
                with self.subTest(subcommand=subcommand):
                    self.assertIn('usage:', invoke(subcommand, '--help').lower())
            self.assertEqual(json.loads(invoke('doctor', cwd=other))['operation'], 'doctor')
            source = 'file with spaces and !.md'
            (project / source).write_text('# Title\n\nText to retrieve.\n', encoding='utf-8')
            result = json.loads(invoke('context', 'get', '--project', str(project), '--file', source, '--format', 'json', cwd=other))
            self.assertEqual(result['status'], 'RETRIEVED')
            self.assertIn('Text to retrieve.', json.dumps(result))
            self.assertEqual(json.loads(invoke('check', expected=1))['status'], 'ERROR')
            invoke('unknown', expected=2)
            review = json.loads(invoke('context', 'get', '--file', source, '--heading', 'Missing heading', '--format', 'json', expected=3))
            self.assertEqual(review['status'], 'REVIEW_REQUIRED')
