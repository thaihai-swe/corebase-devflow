"""Offline compatibility and CLI-boundary regression coverage."""
import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
sys.path.insert(0, str(ROOT / 'runtime'))
sys.path.insert(0, str(ROOT / 'runtime' / 'validators'))
sys.path.insert(0, str(ROOT / 'runtime' / 'context_harness'))


class ToolBoundaryTests(unittest.TestCase):
    def test_all_wrappers_export_runtime_modules(self):
        for name in ('check_contracts', 'context_harness', 'context_sources',
                     'context_tasks', 'engineering_assurance', 'providers',
                     'validate_artifacts'):
            with self.subTest(name=name):
                spec = importlib.util.spec_from_file_location('compat_' + name, ROOT / 'tools' / (name + '.py'))
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                self.assertTrue(hasattr(module, '__file__'))
                self.assertIn('/runtime/', str(module._module.__file__).replace('\\', '/'))

    def test_context_cli_separates_commands_from_domain(self):
        from cli import main as compatibility_main
        from context_commands import main as commands_main
        self.assertTrue(callable(compatibility_main))
        self.assertTrue(callable(commands_main))
        launcher = ROOT / 'runtime' / 'context_harness' / 'cli.py'
        for args in (['--help'], ['sources', '--help'], ['prompt-layout', '--help']):
            with self.subTest(args=args):
                result = subprocess.run([sys.executable, str(launcher), *args],
                                        capture_output=True, text=True, timeout=20)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn('usage:', result.stdout.lower())

    def test_workspace_location_shared_by_domains(self):
        import tempfile
        from common import resolve_feature_workspace
        from validators.validate_artifacts import resolve_feature_workspace as legacy
        from tasks.cli import workspace
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            artifacts = root / 'artifacts'
            artifacts.mkdir()
            selected = artifacts / 'FEAT-123-test'
            selected.mkdir()
            for locate in (resolve_feature_workspace, legacy, workspace):
                self.assertEqual(locate(root, 'FEAT-123'), selected)
                with self.assertRaises(ValueError):
                    locate(root, '../bad')
            (artifacts / 'FEAT-123-copy').mkdir()
            for locate in (resolve_feature_workspace, legacy, workspace):
                with self.assertRaisesRegex(ValueError, 'Ambiguous'):
                    locate(root, 'FEAT-123')
            (artifacts / 'FEAT-123-copy').rmdir()
            selected.rmdir()
            selected.symlink_to(root)
            for locate in (resolve_feature_workspace, legacy, workspace):
                with self.assertRaises(ValueError):
                    locate(root, 'FEAT-123')

    def test_strict_shared_json_reader_used_for_stage_omissions(self):
        from common import json_object
        self.assertEqual(json_object('{"a":1}'), {'a':1})
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON key'):
            json_object('{"a":1,"a":2}')
        from validators.validate_artifacts import stage_omissions
        with self.assertRaisesRegex(ValueError, 'Duplicate stage applicability key'):
            stage_omissions('.', '```devflow-stage-applicability-json\n{"a":1,"a":2}\n```')

    def test_installer_runtime_source_includes_context_dispatch_module(self):
        from install_skills import RUNTIME_SOURCES
        self.assertEqual(RUNTIME_SOURCES['context_harness/context_commands.py'],
                         'runtime/context_harness/context_commands.py')
        self.assertTrue((ROOT / RUNTIME_SOURCES['context_harness/context_commands.py']).is_file())

    def test_cli_help_preserved(self):
        for name in ('context_harness', 'engineering_assurance', 'validate_artifacts'):
            with self.subTest(name=name):
                run = subprocess.run([sys.executable, str(ROOT / 'tools' / (name + '.py')), '--help'],
                                     capture_output=True, text=True, timeout=20)
                self.assertEqual(run.returncode, 0, run.stderr)
                self.assertIn('usage:', run.stdout.lower())



    def test_dispatcher_routes_and_unknown_commands(self):
        launcher = ROOT / 'runtime' / 'bin' / 'corebase-devflow'
        for command in ('workflow', 'context', 'quality', 'assurance', 'task', 'providers'):
            with self.subTest(command=command):
                result = subprocess.run(['sh', str(launcher), command, '--help'],
                                        capture_output=True, text=True, timeout=20)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertTrue(result.stdout.strip() or result.stderr.strip())
        rejected = subprocess.run(['sh', str(launcher), 'nonexistent-command'],
                                  capture_output=True, text=True, timeout=20)
        self.assertEqual(rejected.returncode, 2)
        self.assertIn('Unknown command', rejected.stderr)

    def test_shared_project_path_policy(self):
        import tempfile
        from common import project_file
        from tasks.schema import local
        from assurance.engineering_assurance import project_path
        from validators.validate_artifacts import safe_local_path
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / 'docs').mkdir()
            (root / 'docs' / 'source.md').write_text('content')
            for resolver in (project_file, local, project_path):
                self.assertEqual(resolver(root, 'docs/source.md'), root / 'docs' / 'source.md')
                for invalid in ('../outside', 'docs/../source.md', '/etc/passwd',
                                'docs//source.md', 'docs\\source.md', 'docs/:invalid'):
                    with self.subTest(resolver=resolver.__name__, invalid=invalid):
                        with self.assertRaises(ValueError):
                            resolver(root, invalid)
            self.assertTrue(safe_local_path(root, 'docs/source.md', require_file=True))
            self.assertFalse(safe_local_path(root, '../outside'))
            (root / 'docs' / 'shortcut').symlink_to(root / 'docs' / 'source.md')
            for resolver in (project_file, local, project_path):
                with self.assertRaises(ValueError):
                    resolver(root, 'docs/shortcut')
            self.assertFalse(safe_local_path(root, 'docs/shortcut'))
            for resolver in (project_file, local, project_path):
                with self.assertRaises(ValueError):
                    resolver(root, 'docs/missing.md', True)

    def test_context_source_access_is_stricter_than_project_containment(self):
        import tempfile
        from common import project_file
        from context_sources import safe_file
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / 'docs').mkdir()
            (root / 'docs' / 'readme.md').write_text('public')
            (root / '.git').mkdir()
            (root / '.git' / 'config').write_text('private')
            (root / '.env').write_text('secret')
            (root / 'docs' / 'secret.pem').write_text('key')
            self.assertEqual(safe_file(root, 'docs/readme.md'), project_file(root, 'docs/readme.md'))
            for path in ('.git/config', '.env', 'docs/secret.pem'):
                with self.subTest(path=path):
                    self.assertEqual(project_file(root, path), root / path)
                    with self.assertRaises(ValueError):
                        safe_file(root, path)
            for path in ('../outside', '/etc/passwd', 'docs//readme.md'):
                with self.assertRaises(ValueError):
                    safe_file(root, path)
            (root / 'docs' / 'link.md').symlink_to(root / 'docs' / 'readme.md')
            with self.assertRaises(ValueError):
                safe_file(root, 'docs/link.md')
            with self.assertRaises(ValueError):
                safe_file(root, 'docs/missing.md')
            self.assertEqual(safe_file(root, 'docs/missing.md', False), root / 'docs' / 'missing.md')

    def test_visualization_sources_have_no_renumbered_copies(self):
        sources = ROOT / 'docs' / 'visualization' / 'sources'
        obsolete = ('14-skills-first-system-architecture',
                    '15-installation-and-managed-ownership',
                    '16-manual-skill-invocation-and-handoff',
                    '17-context-engineering-and-assurance',
                    '18-artifact-ownership-and-traceability',
                    '19-validation-and-release-toolchain')
        for stem in obsolete:
            with self.subTest(stem=stem):
                self.assertFalse((sources / (stem + '.source.md')).exists())
        for stem in ('13-skills-first-system-architecture',
                     '14-installation-and-managed-ownership',
                     '15-manual-skill-invocation-and-handoff',
                     '16-context-engineering-and-assurance',
                     '17-artifact-ownership-and-traceability',
                     '18-validation-and-release-toolchain'):
            self.assertTrue((sources / (stem + '.source.md')).is_file())

    def test_dispatcher_is_read_only_for_help_and_rejects_unlisted_modules(self):
        launcher = ROOT / 'runtime' / 'bin' / 'corebase-devflow'
        with __import__('tempfile').TemporaryDirectory() as directory:
            project = Path(directory)
            result = subprocess.run(['sh', str(launcher), '--help'], cwd=project,
                                    capture_output=True, text=True, timeout=20)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(list(project.iterdir()), [])
            for command in ('install_skills', '../tools/install_skills.py', 'build_release'):
                rejected = subprocess.run(['sh', str(launcher), command], cwd=project,
                                          capture_output=True, text=True, timeout=20)
                self.assertEqual(rejected.returncode, 2)

    def test_removed_packaging_documentation_is_consistent(self):
        files = [ROOT / 'docs' / 'design' / 'installation-design.md',
                 ROOT / 'docs' / 'reference' / 'runtime-interface.md',
                 ROOT / 'docs' / 'reference' / 'target-project-structure.md']
        for path in files:
            with self.subTest(path=path.name):
                content = path.read_text().lower()
                self.assertNotIn('tools/build_release.py', content)
                self.assertNotIn('release-manifest verification rejects', content)
        self.assertTrue((ROOT / 'tools' / 'install_skills.py').is_file())

    def test_removed_packaging_not_required_at_runtime(self):
        self.assertFalse((ROOT / 'tools' / 'build_release.py').exists())
        self.assertTrue((ROOT / 'tools' / 'install_skills.py').exists())
        self.assertTrue((ROOT / 'tools' / 'evaluate_pilot.py').exists())



if __name__ == '__main__':
    unittest.main()
