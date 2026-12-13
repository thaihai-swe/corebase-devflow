"""Extended coverage for task authorize/block/refresh/revise, workflow status, providers, context metrics, and handoff prompt mode."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'runtime'))

from devflow_runtime.context.metrics import context_metrics  # noqa: E402
from devflow_runtime.providers import inspect_providers  # noqa: E402
from devflow_runtime.tasks.schema import dump  # noqa: E402
from devflow_runtime.workflow.helpers import workspace_status  # noqa: E402


def run_mod(mod: str, argv):
    run = subprocess.run(
        [sys.executable, '-m', mod, *argv],
        env={'PYTHONPATH': str(ROOT / 'runtime'), 'PATH': '/usr/bin:/bin:/usr/local/bin'},
        capture_output=True, text=True, check=False,
    )
    txt = run.stdout.strip()
    payload = json.loads(txt) if txt.startswith('{') else {'raw': run.stdout, 'stderr': run.stderr}
    return run.returncode, payload


class ExtendedCoverageTests(unittest.TestCase):
    def test_task_authorize_block_refresh_revise_and_workflow_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            work = p / 'artifacts/FEAT-001-ext'
            (work / 'evidence').mkdir(parents=True)
            (p / 'src').mkdir()
            (p / 'src/mod.py').write_text('x = 1\n', encoding='utf-8')
            (work / 'requirements.md').write_text('---\nwork_id: FEAT-001\n---\n# Req\nAC-001\n', encoding='utf-8')
            ledger = {
                'schema_version': '2', 'work_id': 'FEAT-001',
                'plan': {'revision': 1, 'approval': 'NOT_APPROVED',
                         'sources': {'requirements': 'requirements.md', 'design': None, 'tests': None}},
                'tasks': [{
                    'id': 'T001', 'title': 'Initial task',
                    'spec': {'objective': 'Implement x', 'ac': ['AC-001'], 'tests': ['TEST-001'],
                             'depends_on': [], 'targets': ['src/mod.py'], 'preserve': ['API'],
                             'exclude': [], 'completion': ['Tests pass'], 'stop_conditions': ['Scope change']},
                    'execution': {'status': 'pending', 'changed_files': [], 'checks': [], 'blockers': [], 'revision': None},
                    'verification': {'status': 'not_run', 'report': None, 'revision': None},
                }],
            }
            (work / 'implementation-tasks.json').write_bytes(dump(ledger))

            rc, val = run_mod('devflow_runtime.tasks.cli', ['validate', '--project', tmp, '--work-id', 'FEAT-001'])
            self.assertEqual(rc, 0, val)
            expected = val['expected']

            # Approve plan
            rc, app = run_mod('devflow_runtime.tasks.cli', [
                'approve', '--project', tmp, '--work-id', 'FEAT-001',
                '--actor', 'Reviewer', '--note', 'Approved', '--expected', expected,
            ])
            self.assertEqual(rc, 0, app)
            expected = app['expected']

            # Use task authorize CLI helper (no manual JSON authoring!)
            rc, auth = run_mod('devflow_runtime.tasks.cli', [
                'authorize', '--project', tmp, '--work-id', 'FEAT-001',
                '--skill', 'devflow-development-implement', '--actor', 'Dev Lead',
                '--note', 'Authorized for T001', '--task-id', 'T001',
            ])
            self.assertEqual(rc, 0, auth)
            auth_path = auth['authorization_path']
            self.assertTrue((p / auth_path).is_file())

            # Start then block T001
            rc, st = run_mod('devflow_runtime.tasks.cli', [
                'start', 'T001', '--project', tmp, '--work-id', 'FEAT-001',
                '--expected', expected, '--authorization', auth_path,
            ])
            self.assertEqual(rc, 0, st)
            expected = st['expected']

            rc, blk = run_mod('devflow_runtime.tasks.cli', [
                'block', 'T001', '--project', tmp, '--work-id', 'FEAT-001',
                '--reason', 'Waiting on upstream API contract',
                '--expected', expected, '--authorization', auth_path,
            ])
            self.assertEqual(rc, 0, blk)
            self.assertEqual(blk['task']['execution']['status'], 'blocked')
            expected = blk['expected']

            # workflow status dashboard summarizes active work item
            dash = workspace_status(tmp)
            self.assertEqual(dash['work_count'], 1)
            self.assertEqual(dash['items'][0]['tasks']['blocked'], 1)
            self.assertEqual(dash['items'][0]['work_id'], 'FEAT-001')

            # Revise plan while preserving execution history
            rc, auth_rev = run_mod('devflow_runtime.tasks.cli', [
                'authorize', '--project', tmp, '--work-id', 'FEAT-001',
                '--skill', 'devflow-development-tasks', '--actor', 'Tech Lead',
                '--note', 'Update T001 objective',
            ])
            self.assertEqual(rc, 0, auth_rev)
            revised_ledger = json.loads((work / 'implementation-tasks.json').read_text(encoding='utf-8'))
            revised_ledger['plan']['revision'] = 2
            revised_ledger['plan']['approval'] = 'NOT_APPROVED'
            revised_ledger['plan'].pop('approval_ref', None)
            revised_ledger['tasks'][0]['spec']['objective'] = 'Implement updated x'
            prop_path = work / 'evidence/proposal.json'
            prop_path.write_text(json.dumps(revised_ledger), encoding='utf-8')

            rc, rev = run_mod('devflow_runtime.tasks.cli', [
                'revise', '--project', tmp, '--work-id', 'FEAT-001',
                '--proposal', prop_path.relative_to(p).as_posix(),
                '--expected', expected, '--authorization', auth_rev['authorization_path'],
            ])
            self.assertEqual(rc, 0, rev)

    def test_providers_and_context_metrics_telemetry(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / 'notes.md').write_text('# Notes\nLine two\nLine three\n', encoding='utf-8')
            prov = inspect_providers(tmp)
            self.assertIsInstance(prov, list)
            self.assertGreaterEqual(len(prov), 3)
            self.assertTrue(all(not item['active'] for item in prov))

            metrics = context_metrics(tmp, {
                'excerpts': [{'path': 'notes.md', 'start_line': 1, 'end_line': 3}],
                'host_telemetry': {
                    'model_id': 'claude-sonnet',
                    'provider_id': 'anthropic',
                    'host_id': 'claude-code',
                    'cache_accounting': 'total-input',
                    'input_tokens': 1000,
                    'cached_tokens': 600,
                    'cache_write_tokens': 150,
                    'output_tokens': 200,
                    'turns': 3,
                    'actual_cost': 0.05,
                    'currency': 'USD',
                    'completed_tasks': 1,
                    'accepted_tasks': 1,
                },
            })
            self.assertEqual(metrics['host_reported_uncached_input_tokens'], 250)
            self.assertEqual(metrics['actual_cost_per_accepted_task'], 0.05)

            # Inconsistent cache counters rejected
            with self.assertRaises(ValueError):
                context_metrics(tmp, {
                    'excerpts': [{'path': 'notes.md', 'start_line': 1, 'end_line': 2}],
                    'host_telemetry': {
                        'model_id': 'claude-sonnet',
                        'cache_accounting': 'total-input',
                        'input_tokens': 100,
                        'cached_tokens': 80,
                        'cache_write_tokens': 50,
                    },
                })

    def test_handoff_prompt_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / 'artifacts/FEAT-002-prompt'
            work.mkdir(parents=True)
            (work / 'requirements.md').write_text('---\nwork_id: FEAT-002\nstatus: DRAFT\n---\n# Req\n', encoding='utf-8')
            run = subprocess.run(
                [sys.executable, '-m', 'devflow_runtime.context.cli', 'handoff',
                 '--project', tmp, '--compact-summary', '--work-id', 'FEAT-002', '--prompt'],
                env={'PYTHONPATH': str(ROOT / 'runtime'), 'PATH': '/usr/bin:/bin:/usr/local/bin'},
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(run.returncode, 0, run.stderr or run.stdout)
            self.assertIn('Resume CoreBase DevFlow work `FEAT-002`', run.stdout)
            self.assertIn('workflow next --work-id FEAT-002', run.stdout)

    def test_docs_frontmatter_lifecycle_apply_and_check_docs(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            # Install full foundation into temp project
            rc, _ = run_mod('devflow_runtime.doctor', ['doctor', '--project', tmp])
            # Run installer directly to scaffold YAML-frontmatter starters
            inst = subprocess.run(
                [sys.executable, str(ROOT / 'tools/install_skills.py'), '--target', tmp, '--host', 'codex', '--apply'],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(inst.returncode, 0, inst.stderr or inst.stdout)

            # check --docs passes cleanly on freshly installed starters
            rc, chk = run_mod('devflow_runtime.validators.check_cli', ['--project', tmp, '--docs'])
            self.assertEqual(rc, 0, chk)
            self.assertEqual(chk['status'], 'STRUCTURALLY_CHECKED')

            # Replace placeholders in project-profile.md, transition NOT_STARTED -> DRAFT -> IN_REVIEW -> ACCEPTED --apply
            prof = p / 'docs/project/project-profile.md'
            prof.write_text(
                '---\nstatus: NOT_STARTED\nowner: devflow-product-discover\nsource_refs: []\napproval: NOT_APPROVED\n---\n\n'
                '# Project Profile\n\n## Project identity and scope\n- Project name: Demo\n',
                encoding='utf-8',
            )
            for state, extra in (('DRAFT', []), ('IN_REVIEW', []), ('ACCEPTED', ['--authority', 'Alice'])):
                rc, res = run_mod('devflow_runtime.doctor', [
                    'lifecycle', '--project', tmp, '--file', 'docs/project/project-profile.md',
                    '--propose', state, '--apply', *extra,
                ])
                self.assertEqual(rc, 0, res)
                self.assertTrue(res['proposals'][0]['applied'])
            updated = prof.read_text(encoding='utf-8')
            self.assertIn('status: ACCEPTED', updated)
            self.assertIn('approval: APPROVED', updated)
            self.assertIn('reviewed_by: Alice', updated)

            # Broken relative link inside docs/ is flagged by check --docs --strict
            (p / 'docs/project/glossary.md').write_text(
                '---\nstatus: DRAFT\nowner: project maintainers\nsource_refs: []\napproval: NOT_APPROVED\n---\n\n'
                '# Glossary\nSee [missing](does-not-exist.md).\n',
                encoding='utf-8',
            )
            rc, chk2 = run_mod('devflow_runtime.validators.check_cli', ['--project', tmp, '--docs', '--strict'])
            self.assertEqual(rc, 3, chk2)
            self.assertTrue(any(f['code'] == 'BROKEN_DOC_LINK' for f in chk2['findings']))

            # Verify --format slim on check --docs and workflow status
            chk_slim = subprocess.run(
                [sys.executable, '-m', 'devflow_runtime.validators.check_cli', '--project', tmp, '--docs', '--format', 'slim'],
                env={'PYTHONPATH': str(ROOT / 'runtime'), 'PATH': '/usr/bin:/bin:/usr/local/bin'},
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(chk_slim.returncode, 0, chk_slim.stderr)
            self.assertIn('# devflow-check-v2 | status=STRUCTURALLY_CHECKED', chk_slim.stdout)
            self.assertIn('BROKEN_DOC_LINK', chk_slim.stdout)

            wf_slim = subprocess.run(
                [sys.executable, '-m', 'devflow_runtime.workflow.cli', 'status', '--project', tmp, '--format', 'slim'],
                env={'PYTHONPATH': str(ROOT / 'runtime'), 'PATH': '/usr/bin:/bin:/usr/local/bin'},
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(wf_slim.returncode, 0, wf_slim.stderr)
            self.assertIn('# workflow-status | active=0', wf_slim.stdout)

    def test_assemble_delta_omits_unchanged_sources_and_check_flag(self):
        env = {'PYTHONPATH': str(ROOT / 'runtime'), 'PATH': '/usr/bin:/bin:/usr/local/bin'}

        def assemble(project, *extra):
            run = subprocess.run(
                [sys.executable, '-m', 'devflow_runtime.context.cli', 'assemble', '--project', project,
                 '--work-id', 'FEAT-001', '--skill', 'devflow-engineering-design', '--format', 'slim', *extra],
                env=env, capture_output=True, text=True, check=False,
            )
            return run.stdout

        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / 'artifacts/work/FEAT-001-demo'
            work.mkdir(parents=True)
            req = work / 'requirements.md'
            req.write_text(
                '---\nwork_id: FEAT-001\nstatus: DRAFT\nowner_skill: devflow-engineering-specify\n'
                'source_refs: []\napproval: NOT_APPROVED\n---\n\n# Req\n\n## Work identity and scope\nScope\n\n'
                '## Behavioral specification\nAC-001 marker-one\n\n## Risks, assumptions and blockers\nNone\n\n'
                '## Review and evidence status\nNOT_RUN\n\n## Portable handoff\nReady\n',
                encoding='utf-8',
            )
            plain = assemble(tmp)
            self.assertIn('marker-one', plain)
            self.assertNotIn('unchanged_since_last_assemble', plain)
            self.assertFalse((Path(tmp) / '.corebase-devflow/cache/seen').exists())  # --delta is opt-in

            limited = assemble(tmp, '--delta', '--session-id', 'codex-1', '--check', '--max-response-bytes', '2048', '--format', 'compact')
            self.assertNotIn('marker-one', limited)
            self.assertFalse((Path(tmp) / '.corebase-devflow/cache/seen').exists())
            first = assemble(tmp, '--delta', '--session-id', 'codex-1', '--check')
            self.assertIn('marker-one', first)
            self.assertIn('# check blocks=0', first)
            second = assemble(tmp, '--delta', '--session-id', 'codex-1')
            self.assertNotIn('marker-one', second)
            self.assertEqual(second.count('unchanged_since_last_assemble='), 1)
            self.assertEqual(second.count('requirements.md(sha256:'), 1)  # deduplicated across roles
            self.assertIn('marker-one', assemble(tmp, '--delta'))
            self.assertIn('marker-one', assemble(tmp, '--delta', '--session-id', 'claude-1'))

            req.write_text(req.read_text(encoding='utf-8').replace('marker-one', 'marker-two'), encoding='utf-8')
            third = assemble(tmp, '--delta', '--session-id', 'claude-1')
            self.assertIn('marker-two', third)
            self.assertNotIn('unchanged_since_last_assemble', third)

    def test_open_code_review_provider_modes_and_evidence_capture(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            work = p / 'artifacts/work/FEAT-009-ocr'
            work.mkdir(parents=True)
            cfg = p / '.corebase-devflow/config/tool-providers.md'
            cfg.parent.mkdir(parents=True, exist_ok=True)
            # 1. Disabled by default -> check reports active=False
            cfg.write_text('---\nproviders:\n  review:\n    active: none\n    mode: optional\n---\n', encoding='utf-8')
            rc, chk = run_mod('devflow_runtime.providers', ['check', '--root', tmp, '--provider', 'open-code-review'])
            self.assertEqual(rc, 0, chk)
            self.assertFalse(chk['provider']['active'])

            # 2. Enabled as optional with missing binary -> DEFERRED (exit 0)
            cfg.write_text('---\nproviders:\n  review:\n    active: open-code-review\n    mode: optional\n---\n', encoding='utf-8')
            rc, def_res = run_mod('devflow_runtime.providers', [
                'run', '--root', tmp, '--provider', 'open-code-review',
                '--action', 'delegate-preview', '--work-id', 'FEAT-009', '--trust-project-registry',
            ])
            if not chk['provider']['available']:
                self.assertEqual(rc, 0, def_res)
                self.assertEqual(def_res['status'], 'DEFERRED')

            # 3. Enabled as required with missing binary -> BLOCKED (exit 3)
            cfg.write_text('---\nproviders:\n  review:\n    active: open-code-review\n    mode: required\n---\n', encoding='utf-8')
            rc, blk_res = run_mod('devflow_runtime.providers', [
                'run', '--root', tmp, '--provider', 'open-code-review',
                '--action', 'delegate-preview', '--work-id', 'FEAT-009', '--trust-project-registry',
            ])
            if not chk['provider']['available']:
                self.assertEqual(rc, 3, blk_res)
                self.assertEqual(blk_res['status'], 'BLOCKED')

            # 4. Mock executable in PATH -> saves redacted evidence receipt with SHA-256
            bin_dir = p / 'fakebin'
            bin_dir.mkdir()
            ocr_bin = bin_dir / 'ocr'
            ocr_bin.write_text('#!/bin/sh\necho "review ok token=ghp_1234567890abcdef1234567890abcdef1234"\n', encoding='utf-8')
            ocr_bin.chmod(0o755)
            run = subprocess.run(
                [sys.executable, '-m', 'devflow_runtime.providers', 'run',
                 '--root', tmp, '--provider', 'open-code-review', '--action', 'delegate-preview',
                 '--work-id', 'FEAT-009', '--trust-project-registry'],
                env={'PYTHONPATH': str(ROOT / 'runtime'), 'PATH': f'{bin_dir}:/usr/bin:/bin'},
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(run.returncode, 0, run.stderr or run.stdout)
            payload = json.loads(run.stdout)
            self.assertEqual(payload['status'], 'PASS')
            self.assertTrue(payload['sha256'].startswith('sha256:'))
            ev_file = p / payload['evidence_path']
            self.assertTrue(ev_file.is_file())
            ev_text = ev_file.read_text(encoding='utf-8')
            self.assertNotIn('ghp_1234567890abcdef', ev_text)
            self.assertIn('REDACTED', ev_text)

    def test_e2_apply_delta_archive_quick_init_doctor_check_all_and_empty_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            # Install full foundation (includes .corebase-devflow/config/README.md)
            inst = subprocess.run(
                [sys.executable, str(ROOT / 'tools/install_skills.py'), '--target', tmp, '--host', 'codex', '--apply'],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(inst.returncode, 0, inst.stderr or inst.stdout)
            self.assertTrue((p / '.corebase-devflow/config/README.md').is_file())

            # Quick init-work pre-seeds requirements.md with technical-design.md omission
            rc, qw = run_mod('devflow_runtime.workflow.cli', [
                'init-work', '--project', tmp, '--type', 'BUG', '--slug', 'fast-fix', '--quick',
            ])
            self.assertEqual(rc, 0, qw)
            self.assertTrue(qw['quick_mode'])
            req_path = p / qw['seeded_requirements']
            self.assertIn('technical-design.md', req_path.read_text(encoding='utf-8'))

            # doctor --check-all combines doctor + docs + workspace status
            rc, doc_all = run_mod('devflow_runtime.doctor', ['doctor', '--project', tmp, '--check-all'])
            self.assertEqual(rc, 0, doc_all)
            self.assertEqual(doc_all['workspace']['work_count'], 1)

            # Empty evidence file cited by PASS row is rejected with EMPTY_EVIDENCE
            work_dir = p / qw['workspace']
            (work_dir / 'evidence').mkdir(exist_ok=True)
            (work_dir / 'evidence/test-001.log').write_text('', encoding='utf-8')
            (work_dir / 'verification-report.md').write_text(
                '---\nwork_id: BUG-001\nstatus: DRAFT\nowner_skill: devflow-quality-verify\n---\n\n'
                '# Verification\n\n## Verification scope\nScope\n\n## Executed evidence\n'
                '| TEST-001 | AC-001 | PASS | pytest | 0 | 2026-01-01T00:00:00Z | py3 | abc123 | evidence/test-001.log |\n\n'
                '## Independent assessment\nBlocked\n\n## Portable handoff\nDone\n',
                encoding='utf-8',
            )
            rc, chk_ev = run_mod('devflow_runtime.validators.check_cli', ['--project', tmp, '--work-id', 'BUG-001'])
            self.assertEqual(rc, 3, chk_ev)
            self.assertTrue(any(f['code'] == 'EMPTY_EVIDENCE' for f in chk_ev['findings']))

            # Populate evidence + test-spec so archive becomes eligible, then test apply-delta & archive
            (work_dir / 'evidence/test-001.log').write_text('1 passed\n', encoding='utf-8')
            (work_dir / 'test-specification.md').write_text(
                '---\nwork_id: BUG-001\nstatus: DRAFT\n---\n# Tests\n## Test scope\nS\n## Test scenarios\nTEST-001 AC-001\n'
                '## Traceability\nAC-001\n## Portable handoff\nReady\n',
                encoding='utf-8',
            )
            # Test workflow apply-delta + impacted_work_items
            srs = p / 'docs/product/requirements.md'
            srs_text = (
                '---\nstatus: DRAFT\nowner: devflow-product-define\nsource_refs: []\napproval: NOT_APPROVED\n---\n\n'
                '# Software Requirements\n\n## Functional Requirements\n'
                '- REQ-001: Sessions expire after 90 days.\n'
            )
            srs.write_text(srs_text, encoding='utf-8')
            import hashlib
            base_sha = 'sha256:' + hashlib.sha256(srs_text.encode('utf-8')).hexdigest()
            rc, w2 = run_mod('devflow_runtime.workflow.cli', ['init-work', '--project', tmp, '--type', 'FEAT', '--slug', 'downstream'])
            self.assertEqual(rc, 0, w2)
            (p / w2['workspace'] / 'requirements.md').write_text('# Req\nReferences REQ-001.\n', encoding='utf-8')

            delta_block = json.dumps({
                'schema': 'devflow-requirement-delta-v1',
                'work_id': 'BUG-001',
                'base_digest': base_sha,
                'changes': [{
                    'requirement_id': 'REQ-001',
                    'operation': 'modify',
                    'before': '- REQ-001: Sessions expire after 90 days.',
                    'after': '- REQ-001: Sessions expire after 30 days.',
                    'reason': 'Tighten timeout',
                    'affected_refs': [qw['seeded_requirements']],
                }],
            })
            req_path.write_text(req_path.read_text(encoding='utf-8') + f'\n```devflow-requirement-delta-json\n{delta_block}\n```\n', encoding='utf-8')
            rc, applied = run_mod('devflow_runtime.workflow.cli', [
                'apply-delta', '--project', tmp, '--work-id', 'BUG-001', '--actor', 'Alice', '--note', 'Approved',
            ])
            self.assertEqual(rc, 0, applied)
            self.assertEqual(applied['status'], 'APPLIED')
            self.assertIn('30 days', srs.read_text(encoding='utf-8'))
            self.assertEqual(len(applied['impacted_work_items']), 1)

            # Remove delta fence (or reconcile) and archive BUG-001 with --apply
            req_clean = req_path.read_text(encoding='utf-8').split('```devflow-requirement-delta-json')[0]
            req_path.write_text(req_clean, encoding='utf-8')
            from devflow_runtime.workflow.helpers import close_check
            self.assertEqual(close_check(p, 'BUG-001')['status'], 'REVIEW_REQUIRED')
            report = work_dir / 'verification-report.md'
            passing = report.read_text().replace(
                'Blocked', 'Verdict: passed\n- Specification assessment: PASS\n- Engineering assessment: PASS\n'
                '| AC-001 | expires | TEST-001 | PASS | none |',
            )
            report.write_text(passing.replace('PASS | none', 'FAIL | none'))
            self.assertEqual(close_check(p, 'BUG-001')['status'], 'REVIEW_REQUIRED')
            report.write_text(passing)
            rc, arch = run_mod('devflow_runtime.workflow.cli', [
                'archive', '--project', tmp, '--work-id', 'BUG-001', '--actor', 'Alice', '--apply',
            ])
            self.assertEqual(rc, 0, arch)
            self.assertEqual(arch['status'], 'ARCHIVED')
            self.assertTrue((p / arch['to_path']).is_dir())
            self.assertFalse((p / arch['from_path']).exists())


if __name__ == '__main__':
    unittest.main()
