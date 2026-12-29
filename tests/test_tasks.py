"""Canonical JSON task lifecycle and DAG tests."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'runtime'))

from devflow_runtime.quality import init_gates  # noqa: E402
from devflow_runtime.tasks.schema import dump  # noqa: E402


from task_support import SAMPLE_LEDGER


def run_task(argv):
    if argv[0] in ('show', 'list', 'start', 'progress', 'check', 'finish', 'block', 'verify') and '--format' not in argv:
        argv = [argv[0], '--format', 'json', *argv[1:]]
    run = subprocess.run(
        [sys.executable, '-m', 'devflow_runtime.tasks.cli', *argv],
        env={'PYTHONPATH': str(ROOT / 'runtime'), 'PATH': '/usr/bin:/bin:/usr/local/bin'},
        capture_output=True, text=True, check=False,
    )
    return run.returncode, json.loads(run.stdout) if run.stdout.strip() else {'stderr': run.stderr}


class TasksTests(unittest.TestCase):
    def test_slim_updates_preserve_history_and_reject_stale_tokens(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            work = project / 'artifacts/work/FEAT-001-demo'
            (work / 'evidence').mkdir(parents=True)
            (project / 'src').mkdir()
            (project / 'src/app.py').write_text('value = 1\n')
            ledger = work / 'implementation-tasks.json'
            ledger.write_bytes(dump(SAMPLE_LEDGER))
            common = ['--project', tmp, '--work-id', 'FEAT-001']
            initial = run_task(['validate', *common])[1]['expected']
            rc, plan = run_task(['approve', *common, '--actor', 'reviewer', '--note', 'Approved', '--expected', initial])
            self.assertEqual(rc, 0, plan)
            rc, grant = run_task(['authorize', *common, '--skill', 'devflow-development-implement',
                                  '--task-id', 'T001', '--actor', 'dev', '--note', 'Implement'])
            self.assertEqual(rc, 0, grant)
            args = ['T001', *common, '--format', 'slim', '--authorization', grant['authorization_path']]
            expected = plan['expected']

            def update(action, *extra):
                nonlocal expected
                rc, result = run_task([action, *args, '--expected', expected, *extra])
                self.assertEqual(rc, 0, result)
                self.assertNotIn('task', result)
                self.assertNotIn('checks', result)
                self.assertEqual(result['action'], action)
                expected = result['expected']
                self.assertEqual(json.dumps(result).count(expected), 1)
                return result

            self.assertEqual(update('start')['execution'], 'in_progress')
            original = ledger.read_bytes()
            rc, rejected = run_task(['block', *args, '--expected', plan['expected'], '--reason', 'stale'])
            self.assertEqual(rc, 1, rejected)
            self.assertEqual(rejected['error_code'], 'DF_ERR_STALE_DIGEST')
            self.assertEqual(ledger.read_bytes(), original)
            self.assertEqual(update('block', '--reason', 'review')['blockers'], ['review'])
            update('start')
            self.assertEqual(update('progress', '--changed-file', 'src/app.py')['changed_file_count'], 1)
            for identifier in ('RUN-001', 'RUN-002'):
                result = update('check', '--run', '--run-id', identifier, '--', sys.executable, '-c', 'print(1)')
                self.assertEqual(result['check']['id'], identifier)
                self.assertEqual(result['check']['exit_code'], 0)
                self.assertEqual(json.dumps(result).count(result['check']['revision']), 1)
            self.assertNotIn('RUN-001', json.dumps(result))
            full = run_task(['show', 'T001', *common])[1]
            checks = full['execution']['checks']
            self.assertEqual([c['id'] for c in checks], ['RUN-001', 'RUN-002'])
            (project / 'retry.json').write_text(json.dumps(checks[0]))
            retry = update('check', '--receipt', 'retry.json')
            self.assertEqual(retry['check']['id'], 'RUN-001')
            self.assertEqual(retry['check_count'], 2)
            finished = update('finish', '--revision', result['check']['revision'])
            self.assertEqual(finished['execution'], 'implemented')
            self.assertEqual(finished['verification'], 'not_run')

    def test_full_json_task_lifecycle_and_stale_reasons(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            work = project / 'artifacts/work/FEAT-001-demo'
            (work / 'evidence').mkdir(parents=True)
            (project / 'src').mkdir()
            (project / 'src/app.py').write_text('def ok():\n    return True\n', encoding='utf-8')
            (work / 'requirements.md').write_text('---\nwork_id: FEAT-001\n---\n# Req\nAC-001\n', encoding='utf-8')
            (work / 'implementation-tasks.json').write_bytes(dump(SAMPLE_LEDGER))

            rc, val = run_task(['validate', '--project', tmp, '--work-id', 'FEAT-001'])
            self.assertEqual(rc, 0, val)
            expected = val['expected']

            # Direct approval shorthand with PR URL provenance
            rc, approved = run_task([
                'approve', '--project', tmp, '--work-id', 'FEAT-001',
                '--actor', 'Lead Reviewer', '--note', 'Looks solid',
                '--pr-url', 'https://github.com/org/repo/pull/99',
                '--expected', expected,
            ])
            self.assertEqual(rc, 0, approved)
            expected = approved['expected']

            # Conflict summary on stale expected digest (5.9)
            rc_conflict, conflict = run_task([
                'approve', '--project', tmp, '--work-id', 'FEAT-001',
                '--actor', 'Lead Reviewer', '--note', 'Retry',
                '--expected', '0' * 64,
            ])
            self.assertEqual(rc_conflict, 1)
            self.assertEqual(conflict.get('error_code'), 'DF_ERR_STALE_DIGEST')

            # Authorize implementation
            (work / 'evidence/impl-auth.txt').write_text('Authorized\n', encoding='utf-8')
            (work / 'evidence/impl-auth.json').write_text(json.dumps({
                'work_id': 'FEAT-001', 'plan_revision': 1, 'tasks': ['T001'],
                'skill': 'devflow-development-implement',
                'operations': ['start', 'progress', 'check', 'finish', 'block'],
                'authority': 'explicit user instruction', 'actor': 'dev-1',
                'evidence': 'artifacts/work/FEAT-001-demo/evidence/impl-auth.txt',
            }), encoding='utf-8')

            rc, started = run_task([
                'start', 'T001', '--project', tmp, '--work-id', 'FEAT-001',
                '--expected', expected, '--authorization', 'artifacts/work/FEAT-001-demo/evidence/impl-auth.json',
            ])
            self.assertEqual(rc, 0, started)
            expected = started['expected']

            # task check --run -- <cmd> (5.1)
            rc, checked = run_task([
                'check', 'T001', '--project', tmp, '--work-id', 'FEAT-001',
                '--expected', expected, '--authorization', 'artifacts/work/FEAT-001-demo/evidence/impl-auth.json',
                '--run', '--run-id', 'RUN-001', '--', sys.executable, '-c', 'print("ok")',
            ])
            self.assertEqual(rc, 0, checked)
            self.assertEqual(checked['check']['result'], 'PASS')
            expected = checked['expected']
            ev_path = checked['check']['evidence']
            check_rev = checked['check']['revision']
            original_log = (work / ev_path).read_bytes()
            rc, duplicate = run_task([
                'check', 'T001', '--project', tmp, '--work-id', 'FEAT-001',
                '--expected', expected, '--authorization', 'artifacts/work/FEAT-001-demo/evidence/impl-auth.json',
                '--run', '--run-id', 'RUN-001', '--', sys.executable, '-c', 'print("replacement")',
            ])
            self.assertEqual(rc, 1, duplicate)
            self.assertEqual((work / ev_path).read_bytes(), original_log)

            rc, prog = run_task([
                'progress', 'T001', '--project', tmp, '--work-id', 'FEAT-001',
                '--changed-file', 'src/app.py',
                '--expected', expected, '--authorization', 'artifacts/work/FEAT-001-demo/evidence/impl-auth.json',
            ])
            self.assertEqual(rc, 0, prog)
            expected = prog['expected']

            finish_args = [
                'finish', 'T001', '--project', tmp, '--work-id', 'FEAT-001',
                '--revision', check_rev,
                '--expected', expected, '--authorization', 'artifacts/work/FEAT-001-demo/evidence/impl-auth.json',
            ]
            target = project / 'src/app.py'
            original_source = target.read_bytes()
            target.write_bytes(original_source + b'# scoped edit\n')
            rc, stale = run_task(finish_args)
            self.assertEqual(rc, 1, stale)
            self.assertIn('stale', stale['message'])
            target.write_bytes(original_source)
            rc, finished = run_task(finish_args)
            self.assertEqual(rc, 0, finished)
            expected = finished['expected']

            rc, next_step = run_task(['next', '--project', tmp, '--work-id', 'FEAT-001'])
            self.assertEqual(rc, 0, next_step)
            self.assertEqual(next_step['status'], 'ALL_IMPLEMENTED')
            self.assertIn('--task-id T001', next_step['suggested_commands'][0])

            report = work / 'verification-report.md'
            passing = (
                '---\nwork_id: FEAT-001\ntask_id: T001\n---\nVerdict: passed\n'
                '- Specification assessment: PASS\n- Engineering assessment: PASS\n'
                '| AC-001 | true | TEST-001 | PASS | none |\n'
                f'| TEST-001 | AC-001 | PASS | unittest | 0 | 2026-12-01T00:00:00Z | Python | {check_rev} | {ev_path} |\n'
            )
            (work / 'evidence/verify-auth.txt').write_text('Verify\n', encoding='utf-8')
            (work / 'evidence/verify-auth.json').write_text(json.dumps({
                'work_id': 'FEAT-001', 'plan_revision': 1, 'tasks': ['T001'],
                'skill': 'devflow-quality-verify', 'operations': ['verify', 'refresh'],
                'authority': 'independent reviewer', 'actor': 'reviewer-2',
                'evidence': 'artifacts/work/FEAT-001-demo/evidence/verify-auth.txt',
            }), encoding='utf-8')

            verify_args = [
                'verify', 'T001', '--project', tmp, '--work-id', 'FEAT-001',
                '--authorization', 'artifacts/work/FEAT-001-demo/evidence/verify-auth.json',
            ]
            def assess(token, verdict=None):
                args = [*verify_args, '--from-report', '--evidence', ev_path, '--expected', token]
                return run_task(args + (['--result', verdict] if verdict else []))

            report.write_text(passing, encoding='utf-8')
            self.assertEqual(assess(expected)[0], 1)
            for invalid in ('# Verified', passing.replace('passed', 'failed'), passing.replace('T001', 'T002'),
                            passing.replace(' | PASS | none', ' | FAIL | none'), passing.replace('AC-001 | true', 'missing | true'),
                            passing.replace('assessment: PASS', 'assessment: BLOCKED'), passing.replace(check_rev, 'old'),
                            passing.replace(ev_path, 'evidence/else.log'), passing.replace('PASS | unittest', 'NOT_RUN | unittest'),
                            passing + '### OCR delegation review\n- Review status: BLOCKED\n',
                            passing.replace('unittest | 0', 'unittest | 1')):
                report.write_text(invalid, encoding='utf-8')
                self.assertEqual(assess(expected, 'passed')[0], 1, invalid)

            auth = ['authorize', '--project', tmp, '--work-id', 'FEAT-001', '--actor', 'dev-1',
                    '--skill', 'devflow-development-implement', '--note', 'Correct T001']
            self.assertEqual(run_task(auth)[0], 1)
            self.assertEqual(run_task([*auth, '--all-tasks', '--rework'])[0], 1)
            for verdict, delivery in [('blocked', 'VERIFICATION_BLOCKED'), ('failed', 'REWORK_REQUIRED')]:
                outcome = 'FAIL' if verdict == 'failed' else 'BLOCKED'
                report.write_text(passing.replace('passed', verdict).replace('PASS', outcome), encoding='utf-8')
                rc, recorded = assess(expected, verdict)
                self.assertEqual(rc, 0, recorded)
                self.assertEqual(recorded['task']['verification']['status'], verdict)
                expected = recorded['expected']
                rc, nxt = run_task(['next', '--project', tmp, '--work-id', 'FEAT-001'])
                self.assertEqual(nxt['delivery_status'], delivery)
                self.assertTrue(nxt['blockers'])

            def change(action, *extra):
                return run_task([action, 'T001', '--project', tmp, '--work-id', 'FEAT-001',
                                 '--expected', expected, '--authorization', auth_ref, *extra])

            auth_ref = 'artifacts/work/FEAT-001-demo/evidence/impl-auth.json'
            self.assertEqual(change('start')[0], 1)
            rc, grant = run_task([*auth, '--task-id', 'T001', '--rework'])
            self.assertEqual(rc, 0, grant)
            auth_ref = grant['authorization_path']
            rc, reopened = change('start')
            self.assertEqual(rc, 0, reopened)
            self.assertEqual(reopened['task']['execution']['checks'], [])
            expected = reopened['expected']
            target.write_bytes(original_source + b'# corrected\n')
            rc, checked = change('check', '--run', '--', sys.executable, '-c', 'print("corrected")')
            self.assertEqual(rc, 0, checked)
            expected = checked['expected']
            revision = checked['check']['revision']
            rc, finished = change('finish', '--revision', revision)
            self.assertEqual(rc, 0, finished)
            expected = finished['expected']
            passing = passing.replace(check_rev, revision).replace(ev_path, checked['check']['evidence'])
            ev_path = checked['check']['evidence']
            report.write_text(passing, encoding='utf-8')
            rc, verified = assess(expected, 'passed')
            self.assertEqual(rc, 0, verified)
            self.assertEqual(verified['task']['verification']['status'], 'passed')
            _, done = run_task(['next', '--project', tmp, '--work-id', 'FEAT-001'])
            self.assertEqual(done['delivery_status'], 'VERIFIED')
            self.assertIsNone(done['recommended_next_manual_skill'])
            expected = verified['expected']
            from devflow_runtime.validators.check_cli import run_check
            trace = run_check(project, 'FEAT-001', include_trace=True)['task_trace'][0]
            self.assertEqual(trace['verification'], 'passed')
            self.assertEqual(trace['checks'][0]['evidence'], ev_path)
            self.assertEqual(change('start')[0], 1, 'A consumed rework grant cannot reopen corrected work')
            log = work / ev_path
            original_log = log.read_bytes()
            log.write_bytes(b'changed')
            self.assertEqual(run_check(project, 'FEAT-001', include_trace=True)['task_trace'][0]['verification'], 'stale')
            log.write_bytes(original_log)
            saved = json.loads((project / verified['task']['verification']['receipt']).read_text())
            (project / 'unchanged.json').write_text(json.dumps(saved))
            rc, slim = run_task([*verify_args, '--receipt', 'unchanged.json', '--expected', expected, '--format', 'slim'])
            self.assertEqual(rc, 0, slim)
            self.assertEqual(slim['verification'], 'passed')
            self.assertEqual(slim['report'], verified['task']['verification']['report'])
            self.assertNotIn('task', slim)
            expected = slim['expected']
            saved['ac']['AC-001'] = 'FAIL'
            (project / 'conflict.json').write_text(json.dumps(saved))
            rc, rejected = run_task([*verify_args, '--receipt', 'conflict.json', '--expected', expected])
            self.assertEqual(rc, 1, rejected)
            self.assertIn('disagree', rejected['message'])
            rc, history = run_task(['show', 'T001', '--project', tmp, '--work-id', 'FEAT-001', '--history'])
            self.assertIn('failed', [v['status'] for v in history['verification']['history']])
            self.assertEqual(history['execution']['history'][-1]['checks'][0]['id'], 'RUN-001')
            init_gates(project, 'python')
            rc, rejected = assess(expected, 'passed')
            self.assertEqual(rc, 1, rejected)
            self.assertIn('Required project quality gates', str(rejected))

            # Mutate source file -> verify stale_reasons exposed (8.5)
            (project / 'src/app.py').write_text('def ok():\n    return False\n', encoding='utf-8')
            rc, shown = run_task(['show', 'T001', '--project', tmp, '--work-id', 'FEAT-001'])
            self.assertEqual(rc, 0, shown)
            self.assertEqual(shown['verification']['status'], 'stale')
            self.assertTrue(shown['verification'].get('stale_reasons'))

    def test_task_next_and_task_graph_dag(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            work = project / 'artifacts/work/FEAT-002-dag'
            work.mkdir(parents=True)
            (work / 'requirements.md').write_text('# Req\nAC-001\nAC-002\n', encoding='utf-8')
            ledger = {
                'schema_version': '2', 'work_id': 'FEAT-002',
                'plan': {'revision': 1, 'approval': 'NOT_APPROVED',
                         'sources': {'requirements': 'requirements.md', 'design': None, 'tests': None}},
                'tasks': [
                    {
                        'id': 'T001', 'title': 'Core parser',
                        'spec': {'objective': 'Parse', 'ac': ['AC-001'], 'tests': ['TEST-001'], 'depends_on': [],
                                 'targets': ['src/p.py'], 'preserve': ['API'], 'exclude': [],
                                 'completion': ['Pass'], 'stop_conditions': ['Scope']},
                        'execution': {'status': 'implemented', 'changed_files': [], 'checks': [], 'blockers': [], 'revision': 'rev1'},
                        'verification': {'status': 'not_run', 'report': None, 'revision': None},
                    },
                    {
                        'id': 'T002', 'title': 'CLI integration',
                        'spec': {'objective': 'Wire CLI', 'ac': ['AC-002'], 'tests': ['TEST-002'], 'depends_on': ['T001'],
                                 'targets': ['src/c.py'], 'preserve': ['API'], 'exclude': [],
                                 'completion': ['Pass'], 'stop_conditions': ['Scope']},
                        'execution': {'status': 'pending', 'changed_files': [], 'checks': [], 'blockers': [], 'revision': None},
                        'verification': {'status': 'not_run', 'report': None, 'revision': None},
                    },
                    {
                        'id': 'T003', 'title': 'End-to-end polish',
                        'spec': {'objective': 'Polish', 'ac': ['AC-002'], 'tests': ['TEST-002'], 'depends_on': ['T002'],
                                 'targets': ['src/e.py'], 'preserve': ['API'], 'exclude': [],
                                 'completion': ['Pass'], 'stop_conditions': ['Scope']},
                        'execution': {'status': 'pending', 'changed_files': [], 'checks': [], 'blockers': [], 'revision': None},
                        'verification': {'status': 'not_run', 'report': None, 'revision': None},
                    },
                ],
            }
            (work / 'implementation-tasks.json').write_bytes(dump(ledger))

            rc, nxt = run_task(['next', '--project', tmp, '--work-id', 'FEAT-002'])
            self.assertEqual(rc, 0, nxt)
            self.assertEqual(nxt['status'], 'BLOCKED')
            self.assertEqual(len(nxt['suggested_commands']), 1)
            self.assertIn('task approve', nxt['suggested_commands'][0])
            self.assertEqual(nxt['task_id'], 'T002')
            self.assertEqual(nxt['ready_tasks'], ['T002'])
            self.assertEqual(nxt['blocked_tasks'], ['T003'])

            rc, gr = run_task(['graph', '--project', tmp, '--work-id', 'FEAT-002'])
            self.assertEqual(rc, 0, gr)
            self.assertEqual(len(gr['nodes']), 3)
            self.assertEqual(len(gr['edges']), 2)
            self.assertIn('[x] T001', gr['ascii'])
            self.assertIn('T001 --> T002', gr['mermaid'])

            # Default task show is slim and schema allows optional migration
            import os
            import subprocess
            env = dict(os.environ, PYTHONPATH=str(ROOT / 'runtime'), PYTHONDONTWRITEBYTECODE='1')
            slim = subprocess.run(
                [sys.executable, '-m', 'devflow_runtime.tasks.cli', 'show', 'T001', '--project', tmp, '--work-id', 'FEAT-002'],
                capture_output=True, text=True, env=env, check=False,
            )
            self.assertEqual(slim.returncode, 0, slim.stderr or slim.stdout)
            self.assertIn('plan=NOT_APPROVED', slim.stdout)

            ledger['migration'] = {
                'sources': [{'path': 'requirements.md', 'sha256': '0' * 64}],
                'unresolved': [],
            }
            (work / 'implementation-tasks.json').write_bytes(dump(ledger))
            rc_val, val_out = run_task(['validate', '--project', tmp, '--work-id', 'FEAT-002'])
            self.assertEqual(rc_val, 0, val_out)


if __name__ == '__main__':
    unittest.main()
