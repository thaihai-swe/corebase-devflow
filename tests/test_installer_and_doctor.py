"""Installer (--apply, --upgrade, --validate, --uninstall), VERSION, paths.json, local.json, and doctor --fix-safe tests."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INSTALLER = str(ROOT / 'tools/install_skills.py')
sys.path.insert(0, str(ROOT / 'runtime'))
from devflow_runtime import __version__


def run_installer(argv):
    run = subprocess.run([sys.executable, INSTALLER, *argv], capture_output=True, text=True, check=False)
    return run.returncode, json.loads(run.stdout) if run.stdout.strip().startswith('{') else {'raw': run.stdout, 'stderr': run.stderr}


class InstallerAndDoctorTests(unittest.TestCase):
    def test_recover_interrupted_managed_install_requires_exact_plan_and_explicit_consent(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            args = ['--target', tmp, '--host', 'codex', '--apply']
            # Process death bypasses the installer's in-process rollback handler.
            interrupted = subprocess.run([sys.executable, '-c', """
import os, sys
import install_skills as installer
write = installer.atomic_write
def stop(path, *args, **kwargs):
    write(path, *args, **kwargs)
    if '/skills/' in path.as_posix():
        os._exit(42)
installer.atomic_write = stop
installer.install(sys.argv[1])
""", tmp], cwd=ROOT / 'tools', check=False)
            self.assertEqual(interrupted.returncode, 42)
            self.assertIn('--recover', run_installer(args)[1]['stderr'])
            self.assertNotEqual(run_installer([*args, '--recover', '--docs', 'full'])[0], 0)
            skill = next((target / '.agents').rglob('SKILL.md'))
            original = skill.read_bytes()
            skill.write_bytes(b'Local customization')
            self.assertNotEqual(run_installer([*args, '--recover'])[0], 0)
            self.assertEqual(skill.read_bytes(), b'Local customization')
            skill.write_bytes(original)
            self.assertEqual(run_installer([*args, '--recover'])[0], 0)
            self.assertEqual(run_installer(['--target', tmp, '--validate'])[0], 0)
            self.assertNotEqual(run_installer([*args, '--recover'])[0], 0)

    def test_interrupted_upgrade_retries_without_replacing_custom_docs(self):
        from unittest.mock import patch
        from tools import install_skills
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            install_skills.install(target)
            owner = target / 'AGENTS.md'
            owner.write_bytes(b'Owner edits')
            launcher = target / '.corebase-devflow/bin/corebase-devflow'
            launcher.unlink()  # Force repair of an existing managed path.
            write = install_skills.atomic_write

            def stop(path, *args, **kwargs):
                write(path, *args, **kwargs)
                if path == launcher.resolve():
                    raise KeyboardInterrupt

            with patch.object(install_skills, 'atomic_write', stop), self.assertRaises(KeyboardInterrupt):
                install_skills.install(target, mode='upgrade')
            with self.assertRaisesRegex(ValueError, 'original pending installation'):
                install_skills.install(target, mode='apply', recover=True)
            install_skills.install(target, mode='upgrade', recover=True)
            install_skills.install(target, mode='validate')
            self.assertEqual(owner.read_bytes(), b'Owner edits')

    def test_retired_install_inputs_and_saved_provider_preference(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = ['--target', tmp, '--host', 'codex']
            self.assertEqual(run_installer([*args, '--init'])[0], 2)
            self.assertNotEqual(run_installer([*args, '--provider-guide', 'both'])[0], 0)
            self.assertEqual(run_installer(args)[0], 0)
            path = Path(tmp) / '.corebase-devflow/manifest.json'
            manifest = json.loads(path.read_text())
            manifest['hosts']['.agents']['provider_guide'] = 'both'
            path.write_text(json.dumps(manifest))
            before = path.read_bytes()
            rc, preview = run_installer([*args, '--dry-run'])
            self.assertEqual(rc, 0, preview)
            self.assertEqual(preview['initialization']['provider_guide'], 'gitnexus,context-mode')
            self.assertEqual(path.read_bytes(), before)

    def test_kit_version_mirrors(self):
        metadata = (ROOT / 'pyproject.toml').read_text(encoding='utf-8')
        project = metadata.split('[project]', 1)[1].split('\n[', 1)[0]
        self.assertEqual(re.findall(r'^version = "([^"]+)"$', project, re.M), [__version__])
        package = json.loads((ROOT / 'website/package.json').read_bytes())
        lock = json.loads((ROOT / 'website/package-lock.json').read_bytes())
        for record in (package, lock, lock['packages']['']):
            self.assertEqual(record['version'], __version__)

    def test_install_upgrade_claude_metadata_stack_detect_and_uninstall(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            # Simulate a Python project for stack auto-detection (6.1)
            (p / 'pyproject.toml').write_text('[project]\nname = "demo"\n', encoding='utf-8')

            rc, res = run_installer(['--target', tmp, '--host', 'codex', '--apply'])
            self.assertEqual(rc, 0, res)
            self.assertEqual(res['skill_count'], 16)
            self.assertEqual(json.loads((p / '.corebase-devflow/VERSION').read_text()), {'kit_version': __version__})
            self.assertTrue((p / '.corebase-devflow/.gitignore').is_file())
            self.assertIn('local.json', (p / '.corebase-devflow/.gitignore').read_text(encoding='utf-8'))
            self.assertTrue((p / '.corebase-devflow/bin/corebase-devflow.cmd').is_file())
            # Generic AGENTS.md copied verbatim; stack auto-detection lands in project-profile.md
            self.assertEqual((p / 'AGENTS.md').read_bytes(), (ROOT / 'AGENTS.md').read_bytes())
            self.assertIn('Python', (p / 'docs/project/project-profile.md').read_text(encoding='utf-8'))
            self.assertIn('corebase-devflow', (p / 'docs/index.md').read_text(encoding='utf-8'))

            # Second host: claude with disable-model-invocation & allowed-tools (7.3)
            rc, cl = run_installer(['--target', tmp, '--host', 'claude', '--apply'])
            self.assertEqual(rc, 0, cl)
            impl_skill = (p / '.claude/skills/devflow-development-implement/SKILL.md').read_text(encoding='utf-8')
            self.assertIn('disable-model-invocation: true', impl_skill)
            self.assertIn('allowed-tools:', impl_skill)
            verify_skill = (p / '.claude/skills/devflow-quality-verify/SKILL.md').read_text(encoding='utf-8')
            self.assertIn('Edit, Write', verify_skill)
            self.assertIn('Bash(./.corebase-devflow/bin/corebase-devflow:*)', verify_skill)
            inv_skill = (p / '.claude/skills/devflow-engineering-investigate/SKILL.md').read_text(encoding='utf-8')
            self.assertIn('disable-model-invocation: true', inv_skill)
            self.assertIn('allowed-tools: Read, Glob, Grep, Edit, Write, Bash', inv_skill)

            # Upgrade preserves custom project-profile edit and prunes removed skill folders (e.g., devflow-product-init)
            prof = p / 'docs/project/project-profile.md'
            prof.write_text(prof.read_text(encoding='utf-8') + '\nCustom note\n', encoding='utf-8')
            stale_rel = '.agents/skills/devflow-product-init/SKILL.md'
            stale_path = p / stale_rel
            stale_path.parent.mkdir(parents=True, exist_ok=True)
            stale_bytes = b'# legacy devflow-product-init\n'
            stale_path.write_bytes(stale_bytes)
            manifest_path = p / '.corebase-devflow/manifest.json'
            manifest_data = json.loads(manifest_path.read_text(encoding='utf-8'))
            manifest_data['hosts']['.agents']['files'][stale_rel] = hashlib.sha256(stale_bytes).hexdigest()
            manifest_path.write_text(json.dumps(manifest_data, indent=2, sort_keys=True) + '\n', encoding='utf-8')
            rc, up = run_installer(['--target', tmp, '--host', 'codex', '--upgrade'])
            self.assertEqual(rc, 0, up)
            self.assertIn('Custom note', prof.read_text(encoding='utf-8'))
            self.assertFalse(stale_path.exists())
            self.assertFalse(stale_path.parent.exists())

            # Validate installed launcher + doctor --fix-safe (6.8)
            (p / '.corebase-devflow/.gitignore').unlink()
            cache = p / '.corebase-devflow/cache'
            cache.mkdir(parents=True, exist_ok=True)
            (cache / 'corrupt.json').write_text('{bad json', encoding='utf-8')
            launcher = str(p / '.corebase-devflow/bin/corebase-devflow')
            doc_run = subprocess.run([launcher, 'doctor', '--project', tmp, '--fix-safe'],
                                     capture_output=True, text=True, check=False)
            self.assertEqual(doc_run.returncode, 0, doc_run.stderr or doc_run.stdout)
            doc_payload = json.loads(doc_run.stdout)
            self.assertTrue(doc_payload.get('fixed'))
            self.assertTrue((p / '.corebase-devflow/.gitignore').is_file())
            self.assertFalse((cache / 'corrupt.json').exists())

            # Uninstall codex preserves shared runtime while claude remains
            rc, un1 = run_installer(['--target', tmp, '--host', 'codex', '--uninstall'])
            self.assertEqual(rc, 0, un1)
            self.assertTrue((p / '.corebase-devflow/manifest.json').is_file())

            # Uninstall claude removes shared runtime
            rc, un2 = run_installer(['--target', tmp, '--host', 'claude', '--uninstall'])
            self.assertEqual(rc, 0, un2)
            self.assertFalse((p / '.corebase-devflow/manifest.json').exists())

    def test_existing_agents_md_is_preserved_on_apply(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            custom = b'# Custom Project AGENTS\nDo not overwrite.\n'
            (p / 'AGENTS.md').write_bytes(custom)
            rc, res = run_installer(['--target', tmp, '--host', 'codex', '--apply'])
            self.assertEqual(rc, 0, res)
            self.assertEqual((p / 'AGENTS.md').read_bytes(), custom)

    def test_opencode_declarative_host_surface_install_and_uninstall(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            rc, res = run_installer(['--target', tmp, '--host', 'opencode', '--apply'])
            self.assertEqual(rc, 0, res)
            self.assertEqual(res['host'], '.opencode')
            self.assertEqual(res['skill_count'], 16)
            skill_md = p / '.opencode/skills/devflow-engineering-investigate/SKILL.md'
            self.assertTrue(skill_md.is_file())
            self.assertNotIn('disable-model-invocation:', skill_md.read_text(encoding='utf-8'))
            rc, un = run_installer(['--target', tmp, '--host', 'opencode', '--uninstall'])
            self.assertEqual(rc, 0, un)
            self.assertFalse((p / '.corebase-devflow/manifest.json').exists())

    def test_preview_host_ownership(self):
        for host, directory in [('copilot', '.github'), ('cursor', '.cursor'), ('kiro', '.kiro'), ('kiro-cli', '.kiro')]:
            with self.subTest(host=host), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp) / directory
                root.mkdir()
                settings = root / 'settings.json'
                settings.write_text('{}')
                for mode in ('apply', 'validate', 'upgrade', 'uninstall'):
                    rc, result = run_installer(['--target', tmp, '--preview-host', host, '--' + mode])
                    self.assertEqual(rc, 0, result)
                    self.assertEqual(result['host'], directory)
                    self.assertEqual(settings.read_text(), '{}')
                    self.assertEqual(len(list(root.glob('skills/devflow-*/SKILL.md'))), 0 if mode == 'uninstall' else 16)

    def test_custom_paths_json_and_local_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            cfg_dir = p / '.corebase-devflow'
            cfg_dir.mkdir()
            (cfg_dir / 'paths.json').write_text(json.dumps({
                'docs_root': 'documentation',
                'artifacts_root': 'work-items',
            }), encoding='utf-8')
            (cfg_dir / 'local.json').write_text(json.dumps({
                'default_format': 'json', 'short_hash': True,
            }), encoding='utf-8')
            work = p / 'work-items/work/FEAT-009-custom'
            work.mkdir(parents=True)
            (work / 'requirements.md').write_text('# Custom\n\n## Scope\nHello\n', encoding='utf-8')

            run = subprocess.run(
                [sys.executable, '-m', 'devflow_runtime.context.cli', 'get',
                 '--project', tmp, '--file', 'work-items/work/FEAT-009-custom/requirements.md', '--heading', 'Scope'],
                env={'PYTHONPATH': str(ROOT / 'runtime'), 'PATH': '/usr/bin:/bin:/usr/local/bin'},
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(run.returncode, 0, run.stderr or run.stdout)
            # Historical local.json cannot override slim output.
            self.assertIn('# devflow-slim', run.stdout)
            self.assertIn('Hello', run.stdout)

    def test_doctor_project_flag_symlink_guard_manifest_scope_and_host_policy_persistence(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as other_cwd:
            p = Path(tmp)
            # Install claude with --no-host-policy, then validate and upgrade without repeating --no-host-policy
            rc, _ = run_installer(['--target', tmp, '--host', 'claude', '--apply', '--no-host-policy'])
            self.assertEqual(rc, 0)
            rc, _ = run_installer(['--target', tmp, '--host', 'claude', '--validate'])
            self.assertEqual(rc, 0)
            rc, _ = run_installer(['--target', tmp, '--host', 'claude', '--upgrade'])
            self.assertEqual(rc, 0)

            # Running doctor from outside project root via launcher honors --project
            launcher = p / '.corebase-devflow/bin/corebase-devflow'
            run = subprocess.run([str(launcher), 'doctor'], cwd=other_cwd, capture_output=True, text=True, check=False)
            self.assertEqual(run.returncode, 0, run.stderr or run.stdout)
            doc_out = json.loads(run.stdout)
            self.assertEqual(doc_out['status'], 'PASS', doc_out)

            # Doctor emits actionable remediation when a managed file is missing
            (p / '.corebase-devflow/VERSION').unlink()
            run_rem = subprocess.run([str(launcher), 'doctor'], cwd=other_cwd, capture_output=True, text=True, check=False)
            self.assertEqual(run_rem.returncode, 1)
            rem_out = json.loads(run_rem.stdout)
            missing_f = next(f for f in rem_out['findings'] if f['code'] == 'MISSING_MANAGED')
            self.assertIn('remediation', missing_f)
            rc_fix_ver, _ = run_installer(['--target', tmp, '--host', 'claude', '--upgrade'])
            self.assertEqual(rc_fix_ver, 0)

            # Dangling symlink at .corebase-devflow/.gitignore must not be written through by doctor --fix-safe
            gi = p / '.corebase-devflow/.gitignore'
            if gi.exists():
                gi.unlink()
            outside = Path(other_cwd) / 'escaped-gitignore'
            gi.symlink_to(outside)
            run_fix = subprocess.run([str(launcher), 'doctor', '--fix-safe'], cwd=other_cwd, capture_output=True, text=True, check=False)
            self.assertEqual(run_fix.returncode, 1, run_fix.stderr or run_fix.stdout)
            self.assertIn('Symlink path rejected: .corebase-devflow/.gitignore', run_fix.stdout)
            self.assertFalse(outside.exists())
            gi.unlink()
            # Restore .gitignore via --fix-safe now that symlink is removed
            run_restore = subprocess.run([str(launcher), 'doctor', '--fix-safe'], cwd=other_cwd, capture_output=True, text=True, check=False)
            self.assertEqual(run_restore.returncode, 0, run_restore.stderr or run_restore.stdout)

            # Multi-host uninstall reports clean conflict instead of FileNotFoundError when shared file is missing
            rc, _ = run_installer(['--target', tmp, '--host', 'codex', '--apply'])
            self.assertEqual(rc, 0)
            (p / '.corebase-devflow/VERSION').unlink()
            rc_un, un_out = run_installer(['--target', tmp, '--host', 'codex', '--uninstall'])
            self.assertNotEqual(rc_un, 0)
            self.assertIn('Installation blocked:', str(un_out))

            # Windows .cmd dispatch snippet strips leading subcommand cleanly
            import os
            env = dict(os.environ, PYTHONPATH=str(ROOT / 'runtime'), PYTHONDONTWRITEBYTECODE='1')
            win_sim = subprocess.run(
                [sys.executable, '-c',
                 "import runpy, sys; p = sys.argv.pop(1); sys.argv[1:2] = ['--project', p, sys.argv[1]]; runpy.run_module('devflow_runtime.doctor', run_name='__main__')",
                 tmp, 'doctor'],
                cwd=other_cwd, capture_output=True, text=True, env=env, check=False,
            )
            self.assertIn('MISSING_MANAGED', win_sim.stdout)


if __name__ == '__main__':
    unittest.main()
