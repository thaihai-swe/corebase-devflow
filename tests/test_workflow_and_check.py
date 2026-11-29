"""Unified check CLI, workflow helpers, resilient SRS delta preview, cross-work impact, and quality init tests."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'runtime'))

from devflow_runtime.workflow.living_specs import preview as delta_preview  # noqa: E402


def run_mod(mod: str, argv):
    run = subprocess.run(
        [sys.executable, '-m', mod, *argv],
        env={'PYTHONPATH': str(ROOT / 'runtime'), 'PATH': '/usr/bin:/bin:/usr/local/bin'},
        capture_output=True, text=True, check=False,
    )
    txt = run.stdout.strip()
    payload = json.loads(txt) if txt.startswith('{') else {'raw': run.stdout, 'stderr': run.stderr}
    return run.returncode, payload


class WorkflowAndCheckTests(unittest.TestCase):
    def test_workflow_route_cost_and_risk_escalation(self):
        rc, debug = run_mod('devflow_runtime.workflow.cli', ['route', '--profile', 'debug'])
        self.assertEqual(rc, 0)
        self.assertEqual(debug['recommended'], 'debug')
        self.assertEqual(debug['skills'][0], 'devflow-engineering-investigate')

        rc, quick = run_mod('devflow_runtime.workflow.cli', ['route', '--profile', 'quick'])
        self.assertEqual(rc, 0)
        self.assertEqual(quick['recommended'], 'quick')
        self.assertEqual(quick['expected_manual_invocations'], 3)
        self.assertIn('estimated_artifact_count', quick)

        rc, escalated = run_mod('devflow_runtime.workflow.cli', ['route', '--profile', 'quick', '--risk', 'security'])
        self.assertEqual(rc, 0)
        self.assertEqual(escalated['recommended'], 'high-risk')
        self.assertIn('security', escalated['risk_flags'])

    def test_init_work_set_omission_next_check_and_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / 'src').mkdir()
            (p / 'src/fix.py').write_text('x = 1\n', encoding='utf-8')

            rc, created = run_mod('devflow_runtime.workflow.cli', [
                'init-work', '--project', tmp, '--type', 'BUG', '--slug', 'off-by-one',
            ])
            self.assertEqual(rc, 0, created)
            self.assertEqual(created['work_id'], 'BUG-001')

            # Write requirements.md before recording stage omissions
            req = p / 'artifacts/work/BUG-001-off-by-one/requirements.md'
            req.write_text(
                '---\nwork_id: BUG-001\nstatus: DRAFT\nowner_skill: devflow-engineering-specify\n---\n\n'
                '# BUG-001\n\n## Work identity and scope\nFix\n\n## Behavioral specification\nAC-001\n\n'
                '## Risks, assumptions and blockers\nNone\n\n## Review and evidence status\nNOT_RUN\n\n'
                '## Portable handoff\nReady\n',
                encoding='utf-8',
            )

            rc, omit = run_mod('devflow_runtime.workflow.cli', [
                'set-omission', '--project', tmp, '--work-id', 'BUG-001',
                '--stage', 'technical-design.md', '--reason', 'One-line fix',
                '--source-ref', 'src/fix.py',
            ])
            self.assertEqual(rc, 0, omit)

            rc, nxt = run_mod('devflow_runtime.workflow.cli', ['next', '--project', tmp, '--work-id', 'BUG-001'])
            self.assertEqual(rc, 0, nxt)
            self.assertEqual(nxt['recommended_next_manual_skill'], 'devflow-engineering-tests')

            rc, chk = run_mod('devflow_runtime.validators.check_cli', ['--project', tmp, '--work-id', 'BUG-001'])
            self.assertEqual(rc, 0, chk)
            self.assertEqual(chk['schema'], 'devflow-check-v2')
            self.assertEqual(chk['approval'], 'NOT_EVALUATED')

            # Unverified work cannot archive yet -> REVIEW_REQUIRED (exit 3)
            rc, arch = run_mod('devflow_runtime.workflow.cli', ['archive-check', '--project', tmp, '--work-id', 'BUG-001'])
            self.assertEqual(rc, 3, arch)

    def test_resilient_multiline_srs_delta_preview(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            srs = p / 'docs/product/requirements.md'
            srs.parent.mkdir(parents=True)
            srs_text = (
                '# Software Requirements\n\n'
                '- REQ-001: Sessions expire after 90 days.\n'
                '  Users must re-authenticate.\n'
                '- REQ-002: Log all logins.\n'
            )
            srs.write_text(srs_text, encoding='utf-8')
            base_sha = 'sha256:' + hashlib.sha256(srs_text.encode('utf-8')).hexdigest()
            work_req = p / 'artifacts/FEAT-001-srs/requirements.md'
            work_req.parent.mkdir(parents=True)
            work_req.write_text('# Req\n', encoding='utf-8')

            req_doc = (
                '# Req\n\n```devflow-requirement-delta-json\n'
                + json.dumps({
                    'schema': 'devflow-requirement-delta-v1',
                    'work_id': 'FEAT-001',
                    'base_digest': base_sha,
                    'changes': [{
                        'requirement_id': 'REQ-001',
                        'operation': 'modify',
                        'before': '- REQ-001: Sessions expire after 90 days.\n  Users must re-authenticate.',
                        'after': '- REQ-001: Sessions expire after 30 days.\n  Users must re-authenticate with MFA.',
                        'reason': 'Tighten session security',
                        'affected_refs': ['artifacts/FEAT-001-srs/requirements.md'],
                    }],
                })
                + '\n```\n'
            )
            prev = delta_preview(tmp, 'FEAT-001', req_doc)
            self.assertEqual(prev['status'], 'PREVIEW_ONLY')
            self.assertIn('30 days', prev['diff'])

            # Stale base SHA rejected
            stale = delta_preview(tmp, 'FEAT-001', req_doc.replace(base_sha, 'sha256:' + '0' * 64))
            self.assertEqual(stale['status'], 'STALE_BASE')

    def test_cross_work_impact_and_quality_init(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            w1 = p / 'artifacts/FEAT-001-base'
            w2 = p / 'artifacts/FEAT-002-child'
            w1.mkdir(parents=True)
            w2.mkdir(parents=True)
            (w1 / 'requirements.md').write_text('---\nwork_id: FEAT-001\n---\n# Base\nAC-001\n', encoding='utf-8')
            (w2 / 'requirements.md').write_text(
                '---\nwork_id: FEAT-002\ndepends_on_work: [FEAT-001]\n---\n# Child\nAC-002\n',
                encoding='utf-8',
            )
            rc, imp = run_mod('devflow_runtime.workflow.impact', [
                'analyze', '--project', tmp, '--work-id', 'FEAT-001', '--changed-id', 'AC-001',
            ])
            # Unknown boundary (no task ledger) returns exit 3 REVIEW_REQUIRED with cross_work_dependents surfaced
            self.assertEqual(rc, 3, imp)
            self.assertTrue(any('FEAT-002' in str(item) for item in imp.get('cross_work_dependents', [])))

            rc, qinit = run_mod('devflow_runtime.quality', ['init', '--project', tmp, '--stack', 'python'])
            self.assertEqual(rc, 0, qinit)
            self.assertTrue((p / '.corebase-devflow/config/quality-gates.json').is_file())
            rc, qval = run_mod('devflow_runtime.quality', ['validate', '--project', tmp])
            self.assertEqual(rc, 0, qval)

    def test_init_work_from_incident_seeds_redacted_draft_and_blocks_unsafe_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            inc = p / 'incidents/inc-42.md'
            inc.parent.mkdir(parents=True)
            inc.write_text(
                '# Incident 42\nToken timeout on refresh.\nAPI_KEY=ghp_1234567890abcdef1234567890abcdef1234\n',
                encoding='utf-8',
            )
            (p / '.env').write_text('SECRET=topsecret\n', encoding='utf-8')

            # Traversal and sensitive files rejected before creating workspace
            rc_bad1, _ = run_mod('devflow_runtime.workflow.cli', [
                'init-work', '--project', tmp, '--type', 'BUG', '--slug', 'bad-path', '--from-incident', '../outside.md',
            ])
            self.assertEqual(rc_bad1, 1)
            rc_bad2, _ = run_mod('devflow_runtime.workflow.cli', [
                'init-work', '--project', tmp, '--type', 'BUG', '--slug', 'bad-env', '--from-incident', '.env',
            ])
            self.assertEqual(rc_bad2, 1)
            self.assertFalse((p / 'artifacts/work/BUG-001-bad-path').exists())
            self.assertFalse((p / 'artifacts/work/BUG-001-bad-env').exists())

            # Valid incident seeds BUG-001 draft requirements.md with redacted excerpt & NOT_APPROVED
            rc, created = run_mod('devflow_runtime.workflow.cli', [
                'init-work', '--project', tmp, '--type', 'BUG', '--slug', 'refresh-timeout',
                '--from-incident', 'incidents/inc-42.md',
            ])
            self.assertEqual(rc, 0, created)
            self.assertEqual(created['work_id'], 'BUG-001')
            self.assertEqual(created['seeded_from_incident'], 'incidents/inc-42.md')
            req_text = (p / created['seeded_requirements']).read_text(encoding='utf-8')
            self.assertIn('approval: NOT_APPROVED', req_text)
            self.assertIn('Token timeout on refresh.', req_text)
            self.assertNotIn('ghp_1234567890abcdef1234567890abcdef1234', req_text)
            self.assertIn(created['incident_sha256'], req_text)


if __name__ == '__main__':
    unittest.main()
