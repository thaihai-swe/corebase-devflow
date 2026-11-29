"""Installer v2 (--apply, --upgrade, --validate, --uninstall), VERSION, paths.json, local.json, and doctor --fix-safe tests."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INSTALLER = str(ROOT / 'tools/install_skills.py')


def run_installer(argv):
    run = subprocess.run([sys.executable, INSTALLER, *argv], capture_output=True, text=True, check=False)
    return run.returncode, json.loads(run.stdout) if run.stdout.strip().startswith('{') else {'raw': run.stdout, 'stderr': run.stderr}


class InstallerAndDoctorTests(unittest.TestCase):
    def test_install_upgrade_claude_metadata_stack_detect_and_uninstall(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            # Simulate a Python project for stack auto-detection (6.1)
            (p / 'pyproject.toml').write_text('[project]\nname = "demo"\n', encoding='utf-8')

            rc, res = run_installer(['--target', tmp, '--host', 'codex', '--apply'])
            self.assertEqual(rc, 0, res)
            self.assertEqual(res['skill_count'], 16)
            self.assertTrue((p / '.corebase-devflow/VERSION').is_file())
            self.assertTrue((p / '.corebase-devflow/.gitignore').is_file())
            self.assertIn('local.json', (p / '.corebase-devflow/.gitignore').read_text(encoding='utf-8'))
            self.assertTrue((p / '.corebase-devflow/bin/corebase-devflow.cmd').is_file())
            # Generic AGENTS.md copied verbatim; stack auto-detection lands in project-profile.md
            self.assertEqual((p / 'AGENTS.md').read_bytes(), (ROOT / 'AGENTS.md').read_bytes())
            self.assertIn('Python', (p / 'docs/project/project-profile.md').read_text(encoding='utf-8'))
            self.assertIn('corebase-devflow', (p / 'docs/README.md').read_text(encoding='utf-8'))

            # Second host: claude with disable-model-invocation & allowed-tools (7.3)
            rc, cl = run_installer(['--target', tmp, '--host', 'claude', '--apply', '--no-init'])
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
                'default_format': 'slim', 'short_hash': True,
            }), encoding='utf-8')
            work = p / 'work-items/FEAT-009-custom'
            work.mkdir(parents=True)
            (work / 'requirements.md').write_text('# Custom\n\n## Scope\nHello\n', encoding='utf-8')

            run = subprocess.run(
                [sys.executable, '-m', 'devflow_runtime.context.cli', 'get',
                 '--project', tmp, '--file', 'work-items/FEAT-009-custom/requirements.md', '--heading', 'Scope'],
                env={'PYTHONPATH': str(ROOT / 'runtime'), 'PATH': '/usr/bin:/bin:/usr/local/bin'},
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(run.returncode, 0, run.stderr or run.stdout)
            # local.json default_format=slim produces the compact plain-text envelope
            self.assertIn('# devflow-slim-v1', run.stdout)
            self.assertIn('Hello', run.stdout)


if __name__ == '__main__':
    unittest.main()
