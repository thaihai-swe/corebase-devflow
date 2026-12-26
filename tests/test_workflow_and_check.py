"""Unified check CLI, workflow helpers, resilient SRS delta preview, cross-work impact, and quality init tests."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'runtime'))

from devflow_runtime.workflow.living_specs import preview as delta_preview  # noqa: E402


def run_mod(mod: str, argv):
    if mod == 'devflow_runtime.validators.check_cli' and '--format' not in argv:
        argv = ['--format', 'json', *argv]
    run = subprocess.run(
        [sys.executable, '-m', mod, *argv],
        env={'PYTHONPATH': str(ROOT / 'runtime'), 'PATH': '/usr/bin:/bin:/usr/local/bin'},
        capture_output=True, text=True, check=False,
    )
    txt = run.stdout.strip()
    payload = json.loads(txt) if txt.startswith('{') else {'raw': run.stdout, 'stderr': run.stderr}
    return run.returncode, payload


class WorkflowAndCheckTests(unittest.TestCase):
    def test_combined_check_scores_all_findings_once(self):
        from devflow_runtime.validators import check_cli

        with tempfile.TemporaryDirectory() as tmp, patch.object(check_cli, 'check_work_artifacts') as work:
            docs = Path(tmp) / 'docs'
            docs.mkdir()
            note = docs / 'note.md'
            note.write_text('# Missing metadata', encoding='utf-8')
            for strict, expected in [(False, 'STRUCTURALLY_CHECKED'), (True, 'REVIEW_REQUIRED')]:
                work.return_value = [{'severity': 'INFO'}]
                result = check_cli.run_check(tmp, 'FEAT-001', include_docs=True, strict=strict)
                self.assertEqual(result['status'], expected)
                self.assertEqual(result['counts'], {'MUST_BLOCK': 0, 'SHOULD_WARN': 1, 'INFO': 1})
            note.write_text('---\nstatus: ACCEPTED\n\n---\n', encoding='utf-8')
            work.return_value = []
            result = check_cli.run_check(tmp, 'FEAT-001', include_docs=True)
            self.assertEqual(result['status'], 'REVIEW_REQUIRED')
            self.assertEqual(result['counts']['MUST_BLOCK'], 1)

    def test_slim_route_keeps_risk_and_authority_boundaries(self):
        module = 'devflow_runtime.workflow.cli'
        args = ['route', '--intent', 'fix', '--signal', 'localized', '--risk', 'billing']
        rc, full = run_mod(module, args + ['--format', 'json'])
        self.assertEqual(rc, 0)
        rc, slim = run_mod(module, args)
        self.assertEqual(rc, 0, slim)
        self.assertIn(full['safeguards']['billing'], slim['raw'])
        self.assertIn('No approval', slim['raw'])
        self.assertIn('Assured:', slim['raw'])
        self.assertLess(len(slim['raw']), len(json.dumps(full, separators=(',', ':'))))

    def test_route_combines_safeguards_without_prescribing_a_sequence(self):
        module = 'devflow_runtime.workflow.cli'
        rc, result = run_mod(module, ['route', '--format', 'json', '--intent', 'api', '--signal', 'unknown-cause',
                                      '--risk', 'billing', '--risk', 'security', '--risk', 'billing'])
        self.assertEqual(rc, 0, result)
        self.assertEqual(result['schema'], 'devflow-workflow-route')
        self.assertEqual(result['first_skill'], 'devflow-engineering-investigate')
        self.assertEqual(result['risk_flags'], ['billing', 'public-interface', 'security'])
        self.assertCountEqual(result['safeguards'], result['risk_flags'])
        self.assertNotIn('conditional_safeguards', result)
        self.assertTrue(any('owner authorization' in s for s in result['considerations']))
        self.assertEqual(run_mod(module, ['route', '--inspect', 'orders.py'])[0], 2)
        self.assertFalse(result['next_skill_auto_invoked'])
        self.assertTrue({'requested', 'recommended', 'depth', 'skills', 'reassessment'}.isdisjoint(result))
        for flag in ('--profile', '--previous-profile'):
            self.assertEqual(run_mod(module, ['route', flag, 'quick'])[0], 2)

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
            self.assertNotIn('next_manual_skill', created)
            self.assertNotIn('suggested_command', created)
            rc, status = run_mod('devflow_runtime.workflow.cli', ['status', '--project', tmp])
            self.assertEqual(rc, 0, status)
            self.assertIn('# workflow-status', status['raw'])
            self.assertNotIn('Manual action:', status['raw'])

            # Write requirements.md before recording stage omissions
            req = p / 'artifacts/work/BUG-001-off-by-one/requirements.md'
            req.write_text(
                '---\nwork_id: BUG-001\nstatus: ACCEPTED\napproval: APPROVED\nowner_skill: devflow-engineering-specify\n---\n\n'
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
            self.assertEqual(nxt['applicability']['test-specification.md'], 'UNRESOLVED')
            self.assertEqual(nxt['applicability']['implementation-tasks.json'], 'UNRESOLVED')
            self.assertEqual(nxt['recommended_next_manual_skill'], 'devflow-engineering-specify')

            rc, chk = run_mod('devflow_runtime.validators.check_cli', ['--project', tmp, '--work-id', 'BUG-001'])
            self.assertEqual(rc, 0, chk)
            self.assertEqual(chk['schema'], 'devflow-check')
            self.assertEqual(chk['approval'], 'NOT_EVALUATED')

            # Unverified work cannot archive yet -> REVIEW_REQUIRED (exit 3)
            rc, arch = run_mod('devflow_runtime.workflow.cli', ['archive-check', '--project', tmp, '--work-id', 'BUG-001'])
            self.assertEqual(rc, 3, arch)

    def test_modular_delta_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = 'docs/requirements/features/orders.md'
            (root / 'orders.py').write_text('pass\n')
            orders = root / path
            orders.parent.mkdir(parents=True)
            orders.write_text('## Capability Requirements\n- REQ-ORD-1: Return a receipt.\n')
            data = {'schema': 'devflow-requirement-delta', 'work_id': 'FEAT-001', 'target': path,
                    'base_digest': 'sha256:' + hashlib.sha256(orders.read_bytes()).hexdigest(),
                    'changes': [{'operation': 'modify', 'requirement_id': 'REQ-ORD-1',
                                 'before': '- REQ-ORD-1: Return a receipt.',
                                 'after': '- REQ-ORD-1: Return a signed receipt.',
                                 'reason': 'Clarify receipt', 'affected_refs': ['orders.py']}]}

            def preview():
                return delta_preview(root, 'FEAT-001', '```devflow-requirement-delta-json\n' + json.dumps(data) + '\n```')

            self.assertEqual(preview()['status'], 'PREVIEW_ONLY')
            self.assertNotIn('signed', orders.read_text())
            orders.with_name('other.md').write_bytes(orders.read_bytes())
            with self.assertRaisesRegex(ValueError, 'Duplicate requirement ID'):
                preview()
            data['target'] = 'docs/../AGENTS.md'
            with self.assertRaisesRegex(ValueError, 'Unknown requirements target'):
                preview()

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
            work_req = p / 'artifacts/work/FEAT-001-srs/requirements.md'
            work_req.parent.mkdir(parents=True)
            work_req.write_text('# Req\n', encoding='utf-8')

            req_doc = (
                '# Req\n\n```devflow-requirement-delta-json\n'
                + json.dumps({
                    'schema': 'devflow-requirement-delta',
                    'work_id': 'FEAT-001',
                    'base_digest': base_sha,
                    'changes': [{
                        'requirement_id': 'REQ-001',
                        'operation': 'modify',
                        'before': '- REQ-001: Sessions expire after 90 days.\n  Users must re-authenticate.',
                        'after': '- REQ-001: Sessions expire after 30 days.\n  Users must re-authenticate with MFA.',
                        'reason': 'Tighten session security',
                        'affected_refs': ['artifacts/work/FEAT-001-srs/requirements.md'],
                    }],
                })
                + '\n```\n'
            )
            prev = delta_preview(tmp, 'FEAT-001', req_doc)
            self.assertEqual(prev['status'], 'PREVIEW_ONLY')
            self.assertIn('30 days', prev['diff'])

            # A concurrent edit after preview must survive an attempted apply.
            from unittest.mock import patch
            from devflow_runtime.workflow import living_specs
            work_req.write_text(req_doc, encoding='utf-8')

            def edit_after_preview(*args, **kwargs):
                proposal = delta_preview(*args, **kwargs)
                srs.write_text(srs_text + 'Concurrent edit.\n', encoding='utf-8')
                return proposal

            with patch.object(living_specs, 'preview', edit_after_preview):
                with self.assertRaisesRegex(ValueError, 'changed during application'):
                    living_specs.apply_delta(p, 'FEAT-001', 'reviewer')
            self.assertIn('Concurrent edit.', srs.read_text())
            self.assertFalse(list(srs.parent.glob('.srs-*.tmp')))

            # Stale base SHA rejected
            stale = delta_preview(tmp, 'FEAT-001', req_doc.replace(base_sha, 'sha256:' + '0' * 64))
            self.assertEqual(stale['status'], 'STALE_BASE')

    def test_cross_work_impact_and_quality_init(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            w1 = p / 'artifacts/work/FEAT-001-base'
            w2 = p / 'artifacts/work/FEAT-002-child'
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
            self.assertIn('', req_text)
            self.assertIn('Token timeout on refresh.', req_text)
            self.assertNotIn('ghp_1234567890abcdef1234567890abcdef1234', req_text)
            self.assertIn(created['incident_sha256'], req_text)

    def test_verification_report_blocks_evidence_path_traversal_and_ci_receipt_resolves_under_work(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            work = p / 'artifacts/work/FEAT-009-sec'
            (work / 'evidence').mkdir(parents=True)
            (p / 'outside.log').write_text('not allowed\n', encoding='utf-8')
            (work / 'requirements.md').write_text(
                '---\nwork_id: FEAT-009\nstatus: DRAFT\nowner_skill: devflow-engineering-specify\nsource_refs: []\n\n---\n'
                '## Work identity and scope\n- Scope: sec\n## Behavioral specification\n- AC-001: safe\n'
                '## Risks, assumptions and blockers\n- none\n## Review and evidence status\n- NOT_RUN\n## Portable handoff\n- PARTIAL\n',
                encoding='utf-8',
            )
            (work / 'verification-report.md').write_text(
                '---\nwork_id: FEAT-009\nstatus: DRAFT\nowner_skill: devflow-quality-verify\nsource_refs: []\n\n---\n'
                '## Verification scope\n- FEAT-009\n## Executed evidence\n'
                '| TEST-001 | AC-001 | PASS | pytest | 0 | 2026-01-01T00:00:00Z | macOS | rev1 | ../../../outside.log |\n'
                '## Independent assessment\n- none\n## Portable handoff\n- PARTIAL\n',
                encoding='utf-8',
            )
            rc, chk = run_mod('devflow_runtime.validators.check_cli', ['--project', tmp, '--work-id', 'FEAT-009'])
            self.assertEqual(rc, 3, chk)
            codes = {f['code'] for f in chk['findings']}
            self.assertIn('UNSAFE_EVIDENCE', codes)

            # Regression: quality.check_observed resolves CI receipt against project root base for artifacts/work/<id>-<slug>
            import hashlib
            from devflow_runtime.quality import check_observed
            ci_log = work / 'evidence/ci-unit.log'
            ci_log.write_text('ok\n', encoding='utf-8')
            ci_receipt = p / 'ci-receipt.json'
            ci_receipt.write_text('{"job":"unit"}\n', encoding='utf-8')
            header_path = work / 'evidence/ci-header.json'
            header_path.write_text(json.dumps({
                'ci': {'evidence': 'evidence/ci-unit.log', 'sha256': hashlib.sha256(ci_log.read_bytes()).hexdigest()},
                'receipt': 'ci-receipt.json',
                'receipt_sha256': hashlib.sha256(ci_receipt.read_bytes()).hexdigest(),
            }), encoding='utf-8')
            check_entry = {
                'id': 'CI-UNIT',
                'command': 'CI unit',
                'result': 'PASS',
                'exit_code': 0,
                'revision': 'rev1',
                'evidence': 'evidence/ci-header.json',
                'sha256': hashlib.sha256(header_path.read_bytes()).hexdigest(),
            }
            self.assertEqual(check_observed(check_entry, work, 'rev1', base=p), 'PASS')

    def test_phase3_verification_report_exit_code_duplicate_url_and_lightweight_closure(self):
        from devflow_runtime.validators.artifacts import check_work_artifacts
        from devflow_runtime.workflow.helpers import close_check

        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            work = p / 'artifacts/work/FEAT-030-p3'
            (work / 'evidence').mkdir(parents=True)
            (work / 'evidence/t1.log').write_text('ok\n', encoding='utf-8')
            (work / 'requirements.md').write_text(
                '---\nwork_id: FEAT-030\nstatus: ACCEPTED\nowner_skill: devflow-engineering-specify\nsource_refs: []\napproval: APPROVED\n---\n'
                '## Work identity and scope\n- Scope\n## Behavioral specification\n- AC-001: Ok\n'
                '## Risks, assumptions and blockers\n- None\n## Review and evidence status\n- NOT_RUN\n## Portable handoff\n- Done\n',
                encoding='utf-8',
            )
            (work / 'verification-report.md').write_text(
                '---\nwork_id: FEAT-030\nstatus: DRAFT\nowner_skill: devflow-quality-verify\nsource_refs: []\n\n---\n'
                '## Verification scope\n- FEAT-030\n## Executed evidence\n'
                '| TEST-001 | AC-001 | PASS | pytest | 1 | 2026-12-01T00:00:00Z | macOS | rev1 | evidence/t1.log |\n'
                '| TEST-001 | AC-001 | FAIL | pytest | 1 | 2026-12-01T00:00:00Z | macOS | rev1 | evidence/t1.log |\n'
                '| TEST-002 | AC-001 | PASS | pytest | 0 | 2026-12-01T00:00:00Z | macOS | rev1 | http://insecure.example/log |\n'
                '## Independent assessment\n- none\n## Portable handoff\n- Done\n',
                encoding='utf-8',
            )
            findings = check_work_artifacts(p, 'FEAT-030')
            codes = {f['code'] for f in findings if f['severity'] == 'MUST_BLOCK'}
            self.assertIn('INVALID_PASS_EXIT_CODE', codes)
            self.assertIn('DUPLICATE_TEST_RESULT', codes)
            self.assertIn('UNSAFE_EVIDENCE_URL', codes)

            # Lightweight closure must block when verification-report.md contains FAIL rows
            cc = close_check(p, 'FEAT-030')
            self.assertEqual(cc['status'], 'REVIEW_REQUIRED')
            self.assertTrue(any('FAIL' in b for b in cc['blockers']), cc['blockers'])

    def test_phase4_quick_route_planned_tests_omission_next_step_and_backtick_close_check(self):
        from devflow_runtime.context.reuse import auto_reuse
        from devflow_runtime.workflow.helpers import close_check, init_work, next_step, set_omission

        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / 'docs/project').mkdir(parents=True)
            (p / 'docs/project/project-profile.md').write_text('# Profile\n', encoding='utf-8')
            (p / 'src').mkdir()
            (p / 'src/app.py').write_text('def ok(): return True\n', encoding='utf-8')
            init_q = init_work(p, 'BUG', 'quick-typo')
            wid = init_q['work_id']
            req = p / init_q['workspace'] / 'requirements.md'
            req.write_text('---\nstatus: NOT_STARTED\n---\n')
            set_omission(p, wid, 'test-specification.md', 'Bounded quick fix', ['src/app.py'])

            # 1. Unstarted requirements -> next_step recommends specify
            nxt1 = next_step(p, wid)
            self.assertEqual(nxt1['recommended_next_manual_skill'], 'devflow-engineering-specify')

            # 2. auto_reuse for implement excludes planned_tests when omitted in requirements.md
            reuse_q = auto_reuse(ROOT, p, wid, 'devflow-development-implement', from_skill=None)
            pt_dec = next(d for d in reuse_q['decisions'] if d['role'] == 'planned_tests')
            self.assertEqual(pt_dec['decision'], 'EXCLUDE')

            # 3. ACCEPTED requirements without ledger or report -> next_step recommends implement
            req.write_text(
                f'---\nwork_id: {wid}\nstatus: ACCEPTED\nowner_skill: devflow-engineering-specify\nsource_refs: []\napproval: APPROVED\n---\n'
                '## Work identity and scope\n- Fix typo\n## Behavioral specification\n- AC-001: Fixed\n'
                '## Stage applicability\n```devflow-stage-applicability-json\n'
                '{\n  "technical-design.md": {"reason": "Quick", "source_refs": ["src/app.py"]},\n'
                '  "test-specification.md": {"reason": "Quick", "source_refs": ["src/app.py"]},\n'
                '  "implementation-tasks.json": {"reason": "Quick", "source_refs": ["src/app.py"]}\n}\n```\n'
                '## Risks, assumptions and blockers\n- None\n## Review and evidence status\n- NOT_RUN\n## Portable handoff\n- Ready\n',
                encoding='utf-8',
            )
            nxt2 = next_step(p, wid)
            self.assertEqual(nxt2['recommended_next_manual_skill'], 'devflow-development-implement')

            # 4. Backtick-wrapped FAIL row & empty report both block lightweight close_check
            ver = p / 'artifacts/work/BUG-001-quick-typo/verification-report.md'
            ver.write_text(
                f'---\nwork_id: {wid}\nstatus: DRAFT\nowner_skill: devflow-quality-verify\nsource_refs: []\n\n---\n'
                '## Verification scope\n- Quick\n## Executed evidence\n'
                '| `TEST-001` | `AC-001` | `FAIL` | pytest | 1 | 2026-12-01T00:00:00Z | macOS | rev1 | evidence/t.log |\n'
                '## Independent assessment\n- Failed\n## Portable handoff\n- Blocked\n',
                encoding='utf-8',
            )
            cc_bt = close_check(p, wid)
            self.assertEqual(cc_bt['status'], 'REVIEW_REQUIRED')
            self.assertEqual(next_step(p, wid)['recommended_next_manual_skill'], 'devflow-quality-verify')


if __name__ == '__main__':
    unittest.main()
