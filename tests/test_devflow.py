"""Deterministic package tests. Run with Python 3.9+ standard library."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'tools' / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


install = load('install_skills')
contracts = load('check_contracts')
artifact = load('validate_artifacts')
release = load('build_release')


class PackageTests(unittest.TestCase):
    def test_package_contracts(self):
        self.assertEqual(contracts.check(ROOT), [])

    def test_sixteen_skills(self):
        self.assertEqual(len(list((ROOT / 'skills').glob('*/SKILL.md'))), 16)

    def test_all_skill_templates_have_handoff(self):
        for template in (ROOT / 'skills').glob('*/templates/*.md'):
            self.assertIn('## Portable handoff', template.read_text())
            self.assertTrue(template.read_text().startswith('---\n'))

    def test_scoped_docs_do_not_ship_stale_commands(self):
        self.assertIn('skills-first', (ROOT / 'engineer-docs/product/product-overview.md').read_text())
        self.assertFalse((ROOT / 'engineer-docs/archive').exists())
        self.assertFalse((ROOT / 'engineer-docs/guides/runtime-workflow.md').exists())

    def test_reproducible_distribution(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / 'a.zip', Path(d) / 'b.zip'
            count = release.build(ROOT, a)
            self.assertGreater(count, 100)
            release.build(ROOT, b)
            self.assertEqual(hashlib.sha256(a.read_bytes()).digest(), hashlib.sha256(b.read_bytes()).digest())
            with zipfile.ZipFile(a) as z:
                paths = z.namelist()
                self.assertTrue(any(p.endswith('/README.md') for p in paths))
                self.assertFalse(any('__MACOSX' in p or '.DS_Store' in p for p in paths))
                self.assertFalse(any('infographics/' in p for p in paths))
                self.assertTrue(any(p.endswith('tests/test_devflow.py') for p in paths))


class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.target = Path(self.tmp.name) / 'repo'
        self.target.mkdir()

    def test_fresh_install_and_validate(self):
        answer = install.install(self.target)
        self.assertEqual(answer['status'], 'PASS')
        self.assertEqual(answer['skill_count'], 16)
        self.assertTrue((self.target / '.agents/skills/devflow-quality-verify/SKILL.md').is_file())
        self.assertTrue((self.target / 'docs/00-project/code-design.md').is_file())
        self.assertEqual(install.install(self.target, mode='validate')['status'], 'PASS')

    def test_dry_run_has_no_write(self):
        answer = install.install(self.target, mode='dry-run')
        self.assertEqual(answer['mode'], 'dry-run')
        self.assertEqual(list(self.target.iterdir()), [])

    def test_no_init_skips_project_docs(self):
        install.install(self.target, initialize=False)
        self.assertFalse((self.target / 'docs').exists())
        self.assertTrue((self.target / '.agents/shared').is_dir())

    def test_no_clobber_project_owned(self):
        f = self.target / 'AGENTS.md'
        f.write_text('project instructions\n')
        install.install(self.target)
        install.install(self.target)
        self.assertEqual(f.read_text(), 'project instructions\n')

    def test_uninstall_preserves_project_docs(self):
        install.install(self.target)
        project = self.target / 'docs/00-project/project-context.md'
        project.write_text('user owns this\n')
        install.install(self.target, mode='uninstall')
        self.assertEqual(project.read_text(), 'user owns this\n')
        self.assertFalse((self.target / '.agents/.devflow-skills.json').exists())
        self.assertFalse((self.target / '.agents/skills/devflow-quality-verify/SKILL.md').exists())

    def test_modified_skill_blocks_uninstall(self):
        install.install(self.target)
        skill = self.target / '.agents/skills/devflow-quality-verify/SKILL.md'
        skill.write_text('modified\n')
        with self.assertRaisesRegex(ValueError, 'Installation blocked'):
            install.install(self.target, mode='uninstall')
        self.assertTrue((self.target / '.agents/.devflow-skills.json').exists())

    def test_unowned_path_blocks_install(self):
        f = self.target / '.agents/skills/devflow-product-init/SKILL.md'
        f.parent.mkdir(parents=True)
        f.write_text('unowned')
        with self.assertRaisesRegex(ValueError, 'Installation blocked'):
            install.install(self.target)
        self.assertFalse((self.target / '.agents/.devflow-skills.json').exists())

    def test_protected_nested_host(self):
        for name in ('.git', '.git/devflow', '.devflow/devflow', 'docs/.agents',
                     '../external', '/tmp/absolute', '.', 'artifacts/skills'):
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    install.install(self.target, host=name, mode='dry-run')

    def test_nested_custom_host_allowed(self):
        self.assertEqual(install.install(self.target, host='.claude')['status'], 'PASS')

    def test_symlink_host_escape(self):
        external = Path(self.tmp.name) / 'elsewhere'
        external.mkdir()
        (self.target / '.agents').symlink_to(external, target_is_directory=True)
        with self.assertRaises(ValueError):
            install.install(self.target)

    def test_tampered_manifest_fails_validation(self):
        install.install(self.target)
        f = self.target / '.agents/.devflow-skills.json'
        f.write_text('{"files":{"../escape":"' + '0' * 64 + '"}}')
        with self.assertRaises(ValueError):
            install.install(self.target, mode='dry-run')

    def test_manifest_schema_rejected(self):
        f = self.target / '.agents/.devflow-skills.json'
        f.parent.mkdir()
        f.write_text('{"files":["not a mapping"]}')
        with self.assertRaisesRegex(ValueError, 'schema'):
            install.install(self.target, mode='dry-run')


class ArtifactValidatorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.path = self.root / 'artifacts' / 'FEAT-001'
        self.path.mkdir(parents=True)

    def write(self, name, content):
        (self.path / name).write_text(content)

    def test_missing_work_folder_is_error(self):
        findings = artifact.check(self.root, 'FEAT-002')
        self.assertEqual(findings[0]['level'], 'ERROR')

    def test_invalid_id_rejected(self):
        with self.assertRaises(ValueError):
            artifact.check(self.root, '../escape')

    def test_partial_work_has_warnings_not_errors(self):
        self.assertFalse(any(f['level'] == 'ERROR' for f in artifact.check(self.root, 'FEAT-001')))
        self.assertTrue(any(f['level'] == 'WARNING' for f in artifact.check(self.root, 'FEAT-001')))

    def test_ac_gap_reported(self):
        head = '---\nwork_id: FEAT-001\nstatus: DRAFT\nowner: engineering\nsource_refs: [docs/a.md]\nlast_reviewed: 2026-01-01\n---\n'
        self.write('feature-specification.md', head + 'AC-001 and AC-002')
        self.write('test-specification.md', head + 'TEST-001 covers AC-001')
        found = artifact.check(self.root, 'FEAT-001')
        self.assertTrue(any('AC-002' in f['message'] for f in found))
        self.assertFalse(any('AC-001' in f['message'] for f in found))

    def test_wrong_work_id_is_error(self):
        self.write('technical-design.md', '---\nwork_id: FEAT-999\nstatus: DRAFT\n---\n# Design\n')
        self.assertTrue(any(f['level'] == 'ERROR' and 'work_id' in f['message']
                            for f in artifact.check(self.root, 'FEAT-001')))

    def test_local_link_warns(self):
        self.write('technical-design.md', '# Design\n[missing](./does-not-exist.md)')
        self.assertTrue(any('Broken local' in f['message'] for f in artifact.check(self.root, 'FEAT-001')))


if __name__ == '__main__':
    unittest.main()
