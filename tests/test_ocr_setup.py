"""OCR setup consent and capability contracts; never install real dependencies."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from test_distribution import ROOT, install_command
sys.path.insert(0, str(ROOT / 'runtime'))
sys.path.insert(0, str(ROOT / 'tools'))
from devflow_runtime import ocr_setup as ocr
import install_skills

HELP = '--format string (text|json) --from --to --commit --repo'


def successful_command(command, **kwargs):
    text = ('git version 2.41.0' if command[0] == '/git' else
            'ocr version 1.15.4' if command[-1] == '--version' else HELP)
    return {'exit_code': 0, 'output': text, 'truncated': False}


class OcrSetupTests(unittest.TestCase):
    def test_default_missing_and_explicit_skip_never_install(self):
        with patch.object(ocr.shutil, 'which', return_value=None), patch.object(ocr, 'run_command') as run:
            self.assertEqual(ocr.setup_ocr()['status'], 'UNAVAILABLE')
            self.assertEqual(ocr.setup_ocr(skip=True)['status'], 'SKIPPED')
            self.assertEqual(ocr.setup_ocr(executable='/missing')['status'], 'BLOCKED')
            run.assert_not_called()

    def test_dry_run_never_probes_or_installs(self):
        with patch.object(ocr, 'run_command') as run, patch.object(ocr.shutil, 'which') as which:
            self.assertEqual(ocr.setup_ocr(install=True, dry_run=True)['status'], 'PLANNED')
            run.assert_not_called()
            which.assert_not_called()

    def test_reuse_and_custom_executable_only_run_capability_probes(self):
        for options in ({}, {'executable': '/custom/ocr'}):
            with self.subTest(options=options), patch.object(ocr.shutil, 'which', side_effect=lambda x: '/git' if x == 'git' else '/custom/ocr'), patch.object(ocr, 'run_command', side_effect=successful_command) as run:
                result = ocr.setup_ocr(**options)
                self.assertEqual(result['status'], 'READY')
                self.assertEqual(result['version'], '1.15.4')
                commands = [c.args[0] for c in run.call_args_list]
                self.assertEqual(commands, [['/custom/ocr', '--version'], ['/custom/ocr', 'delegate', 'preview', '--help'],
                                            ['/custom/ocr', 'delegate', 'rule', '--help'], ['/git', '--version']])

    def test_incompatible_existing_is_not_silently_upgraded(self):
        for output in ('ocr version 1.8.0', 'unrecognized version'):
            with patch.object(ocr.shutil, 'which', return_value='/ocr'), patch.object(ocr, 'run_command', return_value={'exit_code': 0, 'output': output}) as run:
                self.assertEqual(ocr.setup_ocr()['status'], 'BLOCKED')
                self.assertFalse(any('install' in c.args[0] for c in run.call_args_list))

    def test_missing_json_capability_failed_probes_and_old_git_block(self):
        cases = [('help', '--from --to --commit --repo'), ('git', 'git version 2.40.0'),
                 ('failed', ''), ('truncated', '')]
        for kind, output in cases:
            def command(args, **kwargs):
                if kind == 'failed':
                    return {'exit_code': 2, 'output': 'private diagnostics'}
                if kind == 'truncated':
                    return {'exit_code': 0, 'output': HELP, 'truncated': True}
                result = successful_command(args)
                if kind == 'help' and args[-1] == '--help' or kind == 'git' and args[0] == '/git':
                    result['output'] = output
                return result
            with self.subTest(kind=kind), patch.object(ocr.shutil, 'which', return_value='/git'), patch.object(ocr, 'run_command', side_effect=command):
                result = ocr.check_ocr('/ocr')
                self.assertEqual(result['status'], 'BLOCKED')
                self.assertNotIn('private diagnostics', json.dumps(result))

    def test_install_requires_npm_and_a_known_global_prefix(self):
        with patch.object(ocr.shutil, 'which', return_value=None) as which, patch.object(ocr, 'run_command') as run:
            self.assertEqual(ocr.setup_ocr(install=True)['status'], 'BLOCKED')
            which.assert_called_once_with('npm')
            run.assert_not_called()
        with patch.object(ocr.shutil, 'which', return_value='/npm'), patch.object(ocr, 'run_command', return_value={'exit_code': 0, 'output': 'relative/prefix'}):
            self.assertEqual(ocr.install_plan()['status'], 'BLOCKED')

    @patch.dict(os.environ, {'OCR_VERSION': '1.8.0'})
    def test_consented_install_uses_latest_and_disclosed_prefix(self):
        with tempfile.TemporaryDirectory() as folder:
            prefix = Path(folder)
            binary = prefix / 'ocr.cmd' if os.name == 'nt' else prefix / 'bin' / 'ocr'
            binary.parent.mkdir(exist_ok=True)
            binary.touch()
            def command(args, **kwargs):
                if 'prefix' in args:
                    return {'exit_code': 0, 'output': str(prefix)}
                if 'install' in args:
                    self.assertEqual(args[:3], ['/npm', 'install', '--global'])
                    self.assertIn(ocr.OCR_PACKAGE, args)
                    self.assertIn('--registry=' + ocr.OCR_REGISTRY, args)
                    self.assertEqual(args[args.index('--prefix') + 1], str(prefix))
                    self.assertNotIn('OCR_VERSION', kwargs['env'])
                    self.assertEqual(ocr.OCR_PACKAGE, '@alibaba-group/open-code-review@latest')
                    self.assertEqual(kwargs['timeout'], ocr.INSTALL_TIMEOUT)
                    return {'exit_code': 0, 'output': ''}
                return successful_command(args)
            tools = {'npm': '/npm', 'git': '/git', 'ocr': '/existing/ocr'}
            with patch.object(ocr.shutil, 'which', side_effect=tools.get), patch.object(ocr, 'run_command', side_effect=command) as run:
                result = ocr.setup_ocr(install=True)
                self.assertEqual(result['status'], 'READY')
                self.assertTrue(result['installed'])
                self.assertEqual(result['executable'], str(binary))
                self.assertEqual(result['installer'], 'npm')
                self.assertEqual([c.args[0][0] for c in run.call_args_list],
                                 ['/npm', '/npm', str(binary), str(binary), str(binary), '/git'])

    def test_install_failure_is_not_retried_and_preserves_kit(self):
        plan = {'status': 'PLANNED', 'command': ['/npm', 'install', ocr.OCR_PACKAGE], 'prefix': '/unused'}
        with tempfile.TemporaryDirectory() as folder, patch.object(ocr.shutil, 'which', return_value=None), patch.object(ocr, 'install_plan', return_value=plan), patch.object(ocr, 'run_command', return_value={'exit_code': 1, 'output': 'secret-looking diagnostics'}) as run:
            result = install_skills.install(folder, install_ocr=True)
            self.assertEqual(result['status'], 'PARTIAL')
            self.assertEqual(result['kit_status'], 'PASS')
            self.assertEqual(result['ocr_setup']['status'], 'BLOCKED')
            self.assertTrue((Path(folder) / '.corebase-devflow/manifest.json').is_file())
            self.assertNotIn('secret-looking', json.dumps(result))
            run.assert_called_once()

    def test_nonmutating_modes_reject_setup_options(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(ocr, 'run_command') as run:
            for mode in ('validate', 'uninstall', 'template-diff'):
                with self.assertRaisesRegex(ValueError, 'OCR setup options require'):
                    install_skills.install(folder, mode=mode, install_ocr=True)
            self.assertEqual(list(Path(folder).iterdir()), [])
            run.assert_not_called()

    def test_installer_conflict_does_not_attempt_external_setup(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(install_skills, 'setup_ocr') as setup:
            root = Path(folder)
            path = root / '.agents/skills/devflow-quality-verify/SKILL.md'
            path.parent.mkdir(parents=True)
            path.write_text('project-owned')
            with self.assertRaisesRegex(ValueError, 'Installation blocked'):
                install_skills.install(root, install_ocr=True)
            setup.assert_not_called()
            self.assertEqual(path.read_text(), 'project-owned')

    def test_bounded_subprocess_output_and_timeout(self):
        result = ocr.run_command([sys.executable, '-c', 'print("x" * 70000)'])
        self.assertTrue(result['truncated'])
        self.assertEqual(len(result['output']), ocr.MAX_OUTPUT)
        result = ocr.run_command([sys.executable, '-c', 'import time; time.sleep(10)'], timeout=0.05)
        self.assertIsNone(result['exit_code'])
        self.assertIn('timed out', result['error'])

    @unittest.skipIf(os.name == 'nt', 'POSIX executable fixture; setup logic above is platform-neutral')
    def test_real_installer_cli_custom_executable_and_partial_exit(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            fake = root / 'custom-ocr'
            fake.write_text('#!' + sys.executable + '\nimport sys\nprint("ocr version 1.15.4" if "--version" in sys.argv else ' + repr(HELP) + ')\n')
            fake.chmod(0o755)
            project = root / 'project'
            project.mkdir()
            result = subprocess.run(install_command(project, '--apply', '--ocr-executable', str(fake)), capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            # The actual Git prerequisite is checked, not mocked in this boundary test.
            setup = json.loads(result.stdout)['ocr_setup']
            self.assertIn(setup['status'], ('READY', 'BLOCKED'))
            missing = subprocess.run(install_command(project, '--apply', '--ocr-executable', str(root / 'missing')), capture_output=True, text=True, timeout=30)
            self.assertEqual(missing.returncode, 1)
            self.assertEqual(json.loads(missing.stdout)['status'], 'PARTIAL')
            self.assertTrue((project / '.corebase-devflow/manifest.json').is_file())

    def test_delegation_procedure_is_installed_for_all_supported_hosts(self):
        for host, path in [('codex', '.agents'), ('claude', '.claude'), ('opencode', '.opencode')]:
            with self.subTest(host=host), tempfile.TemporaryDirectory() as folder:
                result = install_skills.install(folder, host=host, skip_ocr=True)
                self.assertEqual(result['ocr_setup']['status'], 'SKIPPED')
                skill = Path(folder) / path / 'skills/devflow-quality-verify'
                procedure = (skill / 'references/ocr-delegation.md').read_text()
                for required in ('ocr delegate preview --format json', 'ocr delegate rule --format json',
                                 '(path, status)', 'coverage_rate', 'schema_version: "1"', 'BLOCKED',
                                 'NOT_APPROVED', 'GIT_LITERAL_PATHSPECS=1'):
                    self.assertIn(required, procedure)
                self.assertIn('ocr-delegation.md', (skill / 'references/procedure.md').read_text())
                self.assertIn('### OCR delegation review', (skill / 'templates/verification-report.md').read_text())
                self.assertFalse((Path(folder) / path / 'skills/open-code-review-delegate').exists())


if __name__ == '__main__':
    unittest.main()
