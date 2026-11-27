"""Pure-stdlib YAML reader and canonical JSON task lifecycle tests."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'runtime'))

from devflow_runtime.tasks.schema import dump, validate  # noqa: E402
from devflow_runtime.tasks.yaml_reader import load_yaml_subset  # noqa: E402


SAMPLE_LEDGER = {
    'schema_version': '2',
    'work_id': 'FEAT-001',
    'plan': {
        'revision': 1,
        'approval': 'NOT_APPROVED',
        'sources': {'requirements': 'requirements.md', 'design': None, 'tests': None},
    },
    'tasks': [
        {
            'id': 'T001',
            'title': 'Add validator',
            'spec': {
                'objective': 'Validate input payload',
                'ac': ['AC-001'],
                'tests': ['TEST-001'],
                'depends_on': [],
                'targets': ['src/app.py'],
                'preserve': ['Existing public API'],
                'exclude': ['migrations/'],
                'completion': ['Unit test passes'],
                'stop_conditions': ['Scope expands'],
            },
            'execution': {
                'status': 'pending',
                'changed_files': [],
                'checks': [],
                'blockers': [],
                'revision': None,
            },
            'verification': {'status': 'not_run', 'report': None, 'revision': None},
        }
    ],
}


def run_task(argv):
    run = subprocess.run(
        [sys.executable, '-m', 'devflow_runtime.tasks.cli', *argv],
        env={'PYTHONPATH': str(ROOT / 'runtime'), 'PATH': '/usr/bin:/bin:/usr/local/bin'},
        capture_output=True, text=True, check=False,
    )
    return run.returncode, json.loads(run.stdout) if run.stdout.strip() else {'stderr': run.stderr}


class TasksAndYamlTests(unittest.TestCase):
    def test_pure_stdlib_yaml_reader_parses_schema_v2(self):
        yaml_text = """
schema_version: "2"
work_id: FEAT-001
plan:
  revision: 1
  approval: NOT_APPROVED
  sources:
    requirements: requirements.md
    design: null
    tests: null
tasks:
  - id: T001
    title: "Add validator"
    spec:
      objective: Validate input
      ac: [AC-001]
      tests:
        - TEST-001
      depends_on: []
      targets: [src/app.py]
      preserve: [API]
      exclude: []
      completion: [Tests pass]
      stop_conditions: [Scope change]
    execution:
      status: pending
      changed_files: []
      checks: []
      blockers: []
      revision: null
    verification:
      status: not_run
      report: null
      revision: null
"""
        parsed = load_yaml_subset(yaml_text)
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp) / 'artifacts/FEAT-001-demo'
            work.mkdir(parents=True)
            (work / 'requirements.md').write_text('# Req\n', encoding='utf-8')
            validate(parsed, work)
        self.assertEqual(parsed['work_id'], 'FEAT-001')
        self.assertEqual(parsed['tasks'][0]['spec']['ac'], ['AC-001'])

    def test_yaml_reader_rejects_unsafe_constructs(self):
        for bad in (
            'a: &anchor 1\nb: *anchor\n',
            'x: !!python/object/apply:os.system ["echo hi"]\n',
            'a: 1\na: 2\n',
            '\tindented: true\n',
        ):
            with self.assertRaises(ValueError, msg=f'Should reject: {bad!r}'):
                load_yaml_subset(bad)

    def test_full_json_task_lifecycle_and_stale_reasons(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            work = project / 'artifacts/FEAT-001-demo'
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
                'evidence': 'artifacts/FEAT-001-demo/evidence/impl-auth.txt',
            }), encoding='utf-8')

            rc, started = run_task([
                'start', 'T001', '--project', tmp, '--work-id', 'FEAT-001',
                '--expected', expected, '--authorization', 'artifacts/FEAT-001-demo/evidence/impl-auth.json',
            ])
            self.assertEqual(rc, 0, started)
            expected = started['expected']

            # task check --run -- <cmd> (5.1)
            rc, checked = run_task([
                'check', 'T001', '--project', tmp, '--work-id', 'FEAT-001',
                '--expected', expected, '--authorization', 'artifacts/FEAT-001-demo/evidence/impl-auth.json',
                '--run', '--run-id', 'RUN-001', '--', sys.executable, '-c', 'print("ok")',
            ])
            self.assertEqual(rc, 0, checked)
            self.assertEqual(checked['check']['result'], 'PASS')
            expected = checked['expected']
            ev_path = checked['check']['evidence']
            check_rev = checked['check']['revision']

            rc, prog = run_task([
                'progress', 'T001', '--project', tmp, '--work-id', 'FEAT-001',
                '--changed-file', 'src/app.py',
                '--expected', expected, '--authorization', 'artifacts/FEAT-001-demo/evidence/impl-auth.json',
            ])
            self.assertEqual(rc, 0, prog)
            expected = prog['expected']

            rc, finished = run_task([
                'finish', 'T001', '--project', tmp, '--work-id', 'FEAT-001',
                '--revision', check_rev,
                '--expected', expected, '--authorization', 'artifacts/FEAT-001-demo/evidence/impl-auth.json',
            ])
            self.assertEqual(rc, 0, finished)
            expected = finished['expected']

            # Write verification report and run task verify --from-report (5.2)
            (work / 'verification-report.md').write_text('---\nwork_id: FEAT-001\n---\n# Verified\n', encoding='utf-8')
            (work / 'evidence/verify-auth.txt').write_text('Verify\n', encoding='utf-8')
            (work / 'evidence/verify-auth.json').write_text(json.dumps({
                'work_id': 'FEAT-001', 'plan_revision': 1, 'tasks': ['T001'],
                'skill': 'devflow-quality-verify', 'operations': ['verify', 'refresh'],
                'authority': 'independent reviewer', 'actor': 'reviewer-2',
                'evidence': 'artifacts/FEAT-001-demo/evidence/verify-auth.txt',
            }), encoding='utf-8')

            rc, verified = run_task([
                'verify', 'T001', '--project', tmp, '--work-id', 'FEAT-001',
                '--from-report', '--evidence', ev_path,
                '--expected', expected, '--authorization', 'artifacts/FEAT-001-demo/evidence/verify-auth.json',
            ])
            self.assertEqual(rc, 0, verified)
            self.assertEqual(verified['task']['verification']['status'], 'passed')

            # Mutate source file -> verify stale_reasons exposed (8.5)
            (project / 'src/app.py').write_text('def ok():\n    return False\n', encoding='utf-8')
            rc, shown = run_task(['show', 'T001', '--project', tmp, '--work-id', 'FEAT-001'])
            self.assertEqual(rc, 0, shown)
            self.assertEqual(shown['verification']['status'], 'stale')
            self.assertTrue(shown['verification'].get('stale_reasons'))

    def test_task_next_and_task_graph_dag(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            work = project / 'artifacts/FEAT-002-dag'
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
            self.assertEqual(nxt['status'], 'READY')
            self.assertEqual(nxt['task_id'], 'T002')
            self.assertEqual(nxt['ready_tasks'], ['T002'])
            self.assertEqual(nxt['blocked_tasks'], ['T003'])

            rc, gr = run_task(['graph', '--project', tmp, '--work-id', 'FEAT-002'])
            self.assertEqual(rc, 0, gr)
            self.assertEqual(len(gr['nodes']), 3)
            self.assertEqual(len(gr['edges']), 2)
            self.assertIn('[x] T001', gr['ascii'])
            self.assertIn('T001 --> T002', gr['mermaid'])


if __name__ == '__main__':
    unittest.main()
