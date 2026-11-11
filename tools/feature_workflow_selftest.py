"""Offline regression tests for unified milestone-feature record resolution and integrity.

No tests are represented as real host invocations or user approvals.
"""
from __future__ import annotations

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
        self.root = Path(temp.name)
        self.milestone = self.root / 'milestones/M1-core-runtime'
        self.feature = self.milestone / 'features/M1-F01-run-lifecycle'
        self.feature.mkdir(parents=True)
        (self.milestone / 'milestone-plan.md').write_text(
            '# Milestone Plan M1\n\nM1-F01-run-lifecycle', encoding='utf-8')
        (self.feature / 'feature.md').write_text(
            '# Feature M1-F01 — Run Lifecycle\n\n## Feature identity and planning allocation\n'
            '\nM1-F01, REQ-001, MR-001\n\n## Behavioral specification\n\n'
            '| REQ ID | AC ID | Assertion |\n|---|---|---|\n'
            '| REQ-001 | AC-M1-F01-01 | Deterministic state transitions |\n', encoding='utf-8')

    def test_one_canonical_feature_not_two(self):
        self.assertEqual(resolve_feature_workspace(self.root,'M1-F01'),self.feature)
        self.assertFalse((self.root/'artifacts').exists())
        self.assertFalse((self.root/'development-steps').exists())
        self.assertFalse(any(f['level']=='ERROR' for f in check(self.root, 'M1-F01')))

    def test_ambiguous_work_id_fails_closed(self):
        other=self.root/'milestones/M2-next/features/M1-F01-duplicate'
        other.mkdir(parents=True)
        self.assertTrue(any('Ambiguous feature' in f['message'] for f in check(self.root,'M1-F01')))
        self.assertEqual(resolve_feature_workspace(self.root,'M1-F01','M1'),self.feature)
        with self.assertRaises(ValueError):resolve_feature_workspace(self.root,'M1-F01','M3')

    def test_missing_feature_not_pass(self):
        self.assertTrue(any(f['level']=='ERROR' for f in check(self.root,'M1-F99')))
        (self.feature/'feature.md').unlink()
        self.assertTrue(any('Missing or unsafe canonical feature' in f['message'] for f in check(self.root,'M1-F01')))

    def test_symlink_rejected(self):
        (self.feature/'feature.md').unlink()
        (self.feature/'feature.md').symlink_to('/etc/hosts')
        self.assertTrue(any('unsafe' in f['message'].lower() for f in check(self.root,'M1-F01')))
        (self.feature/'feature.md').unlink()
        (self.feature/'feature.md').write_text('# valid')
        fake=self.root/'milestones/M1-core-runtime/features/M1-F02-other'
        fake.symlink_to(self.feature,target_is_directory=True)
        self.assertTrue(any(f['level']=='ERROR' for f in check(self.root,'M1-F02')))

    def test_planned_and_verification_evidence_do_not_equate(self):
        (self.feature/'test-specification.md').write_text(
            '| AC ID | Planned test |\n|---|---|\n| AC-M1-F01-01 | TEST-M1-F01-01 |\n')
        (self.feature/'verification-report.md').write_text(
            '| Test ID | AC ID | Status | Command | Exit | UTC | Environment | Revision | Evidence |\n'
            '|---|---|---|---|---|---|---|---|---|\n'
            '| TEST-M1-F01-01 | AC-M1-F01-01 | PASSED | pytest | UNKNOWN | NOT_RUN | UNKNOWN | UNKNOWN | N/A |\n')
        result=check(self.root,'M1-F01')
        self.assertTrue(any(x['level']=='ERROR' and 'without' in x['message'] for x in result))

    def test_assurance_looks_inside_feature(self):
        (self.feature/'technical-design.md').write_text('# Design\nAC-M1-F01-01')
        (self.feature/'test-specification.md').write_text('# Tests\nAC-M1-F01-01')
        findings,present=consistency(self.root,'M1-F01')
        self.assertEqual(findings, [])
        self.assertIn('feature.md',present)
        self.assertNotIn('feature-specification.md',present)

    def test_installed_cli_checks_selected_feature(self):
        install(self.root, 'codex', initialize=False)
        launcher=self.root/'.corebase-devflow/bin/corebase-devflow'
        result=subprocess.run([str(launcher),'validate','artifacts',
                               '--feature-id','M1-F01','--milestone-id','M1','--json'],
                              text=True,capture_output=True,timeout=15)
        self.assertEqual(result.returncode,0,result.stdout+'\n'+result.stderr)
        data=json.loads(result.stdout)
        self.assertEqual(data['feature_id'],'M1-F01')
        self.assertEqual(data['structural_status'],'PASS')
        result=subprocess.run([str(launcher),'assurance','consistency','--work-id','M1-F01',
                               '--milestone-id','M1'],text=True,capture_output=True,timeout=15)
        self.assertEqual(result.returncode,0,result.stdout+'\n'+result.stderr)


if __name__=='__main__':
    unittest.main(verbosity=2)
