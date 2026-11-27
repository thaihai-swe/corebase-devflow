"""Extended coverage for task authorize/block/refresh/revise, workflow status, providers, context metrics, and release packager."""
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

    def test_release_packager_builds_verified_zip_and_smoke_installs(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = subprocess.run(
                [sys.executable, str(ROOT / 'tools/package_release.py'), '--out-dir', tmp],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(run.returncode, 0, run.stderr or run.stdout)
            payload = json.loads(run.stdout)
            self.assertEqual(payload['status'], 'OK')
            self.assertEqual(payload['smoke_install'], 'PASS')
            self.assertTrue(Path(payload['archive']).is_file())
            self.assertTrue(Path(payload['sha256_file']).is_file())
            self.assertGreater(payload['file_count'], 100)

    def test_workflow_suggest_and_handoff_prompt_mode(self):
        rc, sug = run_mod('devflow_runtime.workflow.cli', [
            'suggest', '--goal', 'Fix OAuth token expiry bug in auth middleware',
        ])
        self.assertEqual(rc, 0, sug)
        self.assertEqual(sug['recommended_skill'], 'devflow-engineering-specify')
        self.assertIn('security', sug['detected_risk_flags'])
        self.assertEqual(sug['recommended_profile'], 'high-risk')

        rc, adr = run_mod('devflow_runtime.workflow.cli', [
            'suggest', '--goal', 'Compare Redis vs Postgres for session locking ADR',
        ])
        self.assertEqual(rc, 0, adr)
        self.assertEqual(adr['recommended_skill'], 'devflow-architecture-decision')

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


if __name__ == '__main__':
    unittest.main()
