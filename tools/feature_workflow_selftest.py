"""Offline artifact-first workflow checks; no live skill invocation or approval."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from install_skills import install
from validate_artifacts import check, resolve_feature_workspace
from engineering_assurance import consistency


class FeatureWorkflowTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.feature = self.root / 'artifacts/FEAT-001-login'
        self.feature.mkdir(parents=True)
        (self.feature / 'requirements.md').write_text(
            '# FEAT-001\n\n## Work identity and scope\nType: feature\n'
            '\n## Behavioral specification\nAC-LOGIN-01: Reject invalid credentials.\n')

    def milestone(self, text=None):
        path = self.root / 'artifacts/milestones/M1-auth'
        path.mkdir(parents=True, exist_ok=True)
        (path / 'milestone-plan.md').write_text(
            text if text is not None else '| FEAT-001 | artifacts/FEAT-001-login |\n')
        return path

    def test_standalone_feature_needs_no_milestone(self):
        self.assertEqual(resolve_feature_workspace(self.root, 'FEAT-001'), self.feature)
        self.assertFalse((self.root / 'milestones').exists())
        self.assertFalse((self.root / 'artifacts/milestones').exists())
        findings = check(self.root, 'FEAT-001')
        self.assertFalse(any(x['level'] == 'ERROR' for x in findings), findings)
        self.assertFalse(any('milestone' in x['message'].lower() for x in findings))

    def test_milestone_membership_does_not_move_or_rename_work(self):
        before = (self.feature / 'requirements.md').read_bytes()
        self.milestone()
        self.assertEqual(resolve_feature_workspace(self.root, 'FEAT-001', 'M1'), self.feature)
        self.assertEqual((self.feature / 'requirements.md').read_bytes(), before)
        self.assertFalse(any(x['level'] == 'ERROR' for x in check(self.root, 'FEAT-001', 'M1')))
        self.milestone('| FEAT-0010 | artifacts/FEAT-001-login |')
        with self.assertRaisesRegex(ValueError, 'does not reference work ID'):
            resolve_feature_workspace(self.root, 'FEAT-001', 'M1')
        self.milestone('FEAT-001 but missing its canonical path')
        with self.assertRaisesRegex(ValueError, 'canonical work path'):
            resolve_feature_workspace(self.root, 'FEAT-001', 'M1')

    def test_ambiguous_work_id_fails_even_with_milestone(self):
        (self.root / 'artifacts/FEAT-001-duplicate').mkdir()
        self.milestone()
        for milestone in (None, 'M1'):
            with self.assertRaisesRegex(ValueError, 'Ambiguous work workspace'):
                resolve_feature_workspace(self.root, 'FEAT-001', milestone)

    def test_defect_and_preserved_ids_are_supported(self):
        for work_id in ('BUG-001', 'EN-001', 'M1-F01'):
            folder = self.root / ('artifacts/' + work_id + '-change')
            folder.mkdir()
            (folder / 'requirements.md').write_text(
                '# ' + work_id + '\n## Work identity and scope\n## Behavioral specification\nAC-01')
            self.assertFalse(any(x['level'] == 'ERROR' for x in check(self.root, work_id)))

    def test_missing_requirements_and_symlinks_rejected(self):
        req = self.feature / 'requirements.md'
        req.unlink()
        self.assertTrue(any(x['level'] == 'ERROR' for x in check(self.root, 'FEAT-001')))
        req.symlink_to('/etc/hosts')
        self.assertTrue(any(x['level'] == 'ERROR' for x in check(self.root, 'FEAT-001')))
        (self.root / 'artifacts/BUG-001-link').symlink_to(self.feature, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, 'Unsafe'):
            resolve_feature_workspace(self.root, 'BUG-001')
        with self.assertRaises(ValueError):
            resolve_feature_workspace(self.root, '../escape')
        self.milestone()
        plan = self.root / 'artifacts/milestones/M1-auth/milestone-plan.md'
        plan.unlink()
        plan.symlink_to('/etc/hosts')
        with self.assertRaisesRegex(ValueError, 'unsafe'):
            resolve_feature_workspace(self.root, 'FEAT-001', 'M1')

    def test_legacy_content_not_migrated_or_selected_silently(self):
        old = self.root / 'milestones/M1/features/M1-F01/feature.md'
        old.parent.mkdir(parents=True)
        old.write_text('Previously approved legacy work')
        with self.assertRaisesRegex(ValueError, 'not migrated automatically'):
            resolve_feature_workspace(self.root, 'M1-F01')
        self.assertEqual(old.read_text(), 'Previously approved legacy work')

    def test_planned_tests_do_not_prove_execution(self):
        (self.feature / 'test-specification.md').write_text('| AC-LOGIN-01 | TEST-LOGIN-01 |\n')
        (self.feature / 'verification-report.md').write_text(
            '| TEST-LOGIN-01 | AC-LOGIN-01 | PASSED | pytest | UNKNOWN | NOT_RUN | UNKNOWN | UNKNOWN | N/A |\n')
        self.assertTrue(any(x['level'] == 'ERROR' and 'without' in x['message']
                            for x in check(self.root, 'FEAT-001')))

    def test_assurance_uses_standalone_requirements(self):
        (self.feature / 'technical-design.md').write_text('AC-LOGIN-01')
        (self.feature / 'test-specification.md').write_text('AC-LOGIN-01')
        findings, present = consistency(self.root, 'FEAT-001')
        self.assertEqual(findings, [])
        self.assertIn('requirements.md', present)
        self.assertNotIn('feature.md', present)

    def test_installed_cli_validates_without_milestone(self):
        install(self.root, 'codex', initialize=False)
        launcher = self.root / '.corebase-devflow/bin/corebase-devflow'
        for route in (['validate', 'artifacts', '--work-id', 'FEAT-001', '--json'],
                      ['assurance', 'consistency', '--work-id', 'FEAT-001']):
            result = subprocess.run([str(launcher)] + route, text=True, capture_output=True, timeout=15)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            data = json.loads(result.stdout)
            if route[0] == 'validate':
                self.assertEqual(data['work_id'], 'FEAT-001')
                self.assertEqual(data['structural_status'], 'PASS')


if __name__ == '__main__':
    unittest.main(verbosity=2)
