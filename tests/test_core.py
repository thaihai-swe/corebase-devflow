"""Offline regression suite: installer ownership, security, validation and releases."""
import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'tools' / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

installer = load('install_skills')
contracts = load('check_contracts')
artifacts = load('validate_artifacts')
releases = load('build_release')

class PackageContracts(unittest.TestCase):
    def test_package_contracts(self):
        self.assertEqual(contracts.check(ROOT), [])

    def test_skill_count(self):
        self.assertEqual(len(list((ROOT / 'skills').glob('*/SKILL.md'))), 16)

    def test_release_reproducibility(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / 'one.zip', Path(d) / 'two.zip'
            self.assertGreater(releases.build(ROOT, a), 100)
            releases.build(ROOT, b)
            self.assertEqual(hashlib.sha256(a.read_bytes()).digest(), hashlib.sha256(b.read_bytes()).digest())

class InstallerRegression(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def test_codex_alias_and_scaffolds(self):
        result = installer.install(self.root, 'codex')
        self.assertEqual(result['host'], '.agents')
        self.assertTrue((self.root / '.agents/skills/devflow-product-init/SKILL.md').is_file())
        self.assertTrue((self.root / 'AGENTS.md').is_file())
        self.assertTrue((self.root / 'docs/01-product/product-definition.md').is_file())
        self.assertTrue((self.root / 'docs/00-project/providers/gitnexus.md').is_file())
        self.assertEqual(installer.install(self.root, 'codex', 'validate')['status'], 'PASS')

    def test_claude_alias(self):
        installer.install(self.root, 'claude', initialize=False)
        self.assertTrue((self.root / '.claude/skills/devflow-quality-verify/SKILL.md').is_file())
        self.assertFalse((self.root / 'AGENTS.md').exists())

    def test_dry_run_has_no_side_effects(self):
        installer.install(self.root, 'codex', 'dry-run')
        self.assertEqual(list(self.root.iterdir()), [])

    def test_uninstall_preserves_project_owned_docs(self):
        installer.install(self.root, 'codex')
        doc = self.root / 'docs/01-product/product-definition.md'
        doc.write_text('user content')
        installer.install(self.root, 'codex', 'uninstall')
        self.assertEqual(doc.read_text(), 'user content')
        self.assertFalse((self.root / '.agents/.devflow-skills.json').exists())

    def test_modified_managed_file_blocks_upgrade_and_uninstall(self):
        installer.install(self.root, 'codex')
        skill = self.root / '.agents/skills/devflow-product-init/SKILL.md'
        skill.write_text('modified by user')
        for mode in ('apply', 'validate', 'uninstall'):
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                installer.install(self.root, 'codex', mode)
        self.assertEqual(skill.read_text(), 'modified by user')

    def test_unowned_conflict_protection(self):
        dst = self.root / '.agents/skills/devflow-product-init/SKILL.md'
        dst.parent.mkdir(parents=True)
        dst.write_text('user-owned')
        with self.assertRaises(ValueError):
            installer.install(self.root, 'codex')
        self.assertEqual(dst.read_text(), 'user-owned')

    def test_manifest_tampering_rejected(self):
        installer.install(self.root, 'codex')
        m = self.root / '.agents/.devflow-skills.json'
        m.write_text(json.dumps({'files': {'../outside': 'a' * 64}}))
        with self.assertRaises(ValueError):
            installer.install(self.root, 'codex', 'uninstall')

    def test_reject_unsafe_host_paths(self):
        for host in ('../escape', '/tmp/escape', '.git/hooks', 'docs/devflow', '.devflow/skills'):
            with self.subTest(host=host), self.assertRaises(ValueError):
                installer.install(self.root, host)

    def test_reject_symlink_escape(self):
        with tempfile.TemporaryDirectory() as outside:
            (self.root / '.agents').symlink_to(outside, target_is_directory=True)
            with self.assertRaises(ValueError):
                installer.install(self.root, 'codex')

    def test_no_target_directory_created(self):
        with self.assertRaises(ValueError):
            installer.install(self.root / 'missing', 'codex')

class ArtifactRegression(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.work = self.root / 'artifacts/FEAT-001'
        self.work.mkdir(parents=True)

    def put(self, name, text):
        (self.work / name).write_text(text)

    def test_missing_stage_flags_warning(self):
        findings = artifacts.check(self.root, 'FEAT-001')
        self.assertTrue(any('Missing stage artifact' in f['message'] for f in findings))

    def test_invalid_id_rejected(self):
        with self.assertRaises(ValueError):
            artifacts.check(self.root, '../../private')

    def test_ac_traceability_negative(self):
        self.put('feature-specification.md', 'Acceptance: AC-1 and AC-2')
        self.put('test-specification.md', '| AC-1 | TEST-1 |\n')
        findings = artifacts.check(self.root, 'FEAT-001')
        self.assertTrue(any('AC-2' in f['message'] for f in findings))

    def test_pass_without_provenance_fails(self):
        self.put('test-specification.md', '| AC-1 | TEST-1 |\n')
        self.put('verification-report.md', '| TEST-1 | AC-1 | PASS | pytest | | | | | |\n')
        findings = artifacts.check(self.root, 'FEAT-001')
        self.assertTrue(any(f['level'] == 'ERROR' and 'claims PASSED' in f['message'] for f in findings))

    def test_mismatched_work_id(self):
        self.put('feature-specification.md', '---\nwork_id: FEAT-999\nstatus: DRAFT\n---\n')
        findings = artifacts.check(self.root, 'FEAT-001')
        self.assertTrue(any('work_id does not match' in f['message'] for f in findings))

if __name__ == '__main__':
    unittest.main()
