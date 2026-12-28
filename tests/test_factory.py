import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'runtime'))
from devflow_runtime.workflow.status import workspace_status
from task_support import SAMPLE_LEDGER


class FactoryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.work = self.root / 'artifacts/work/FEAT-001-orders'
        self.work.mkdir(parents=True)
        self.ledger = self.work / 'implementation-tasks.json'

    def workflow(self, *args, expected=0):
        result = subprocess.run(['sh', str(ROOT / 'runtime/bin/corebase-devflow'), 'workflow', *args],
                                cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def test_snapshot_scope_and_freshness(self):
        data = copy.deepcopy(SAMPLE_LEDGER)
        task = data['tasks'][0]
        task['execution']['status'] = 'implemented'
        task['verification']['status'] = 'stale'
        data['tasks'].append(dict(copy.deepcopy(task), id='T002'))
        self.ledger.write_text(json.dumps(data))
        broken = self.work.parent / 'BUG-002-broken'
        broken.mkdir()
        (broken / self.ledger.name).write_text('{')
        (self.work.parent / 'EN-003-small').mkdir()
        before = {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        result = self.workflow('status', '--format', 'json')
        summary = result['factory']
        self.assertEqual(summary['active'], 3)
        self.assertEqual(summary['readable_ledgers'], 1)
        self.assertEqual(summary['tasks']['stale'], 2)
        self.assertEqual(summary['tasks']['verified_passed'], 0)
        self.assertEqual(summary['tasks']['mapped_acs'], 1)
        self.assertEqual(summary['tasks']['mapped_acs_verified'], 0)
        self.assertEqual(summary['attention']['stale_evidence'], ['FEAT-001'])
        self.assertEqual(summary['attention']['inconsistent'], ['BUG-002'])
        self.assertIn('EN-003', summary['attention']['missing_inputs'])
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()})
        self.assertNotIn('factory', workspace_status(self.root, 'FEAT-001'))

    def test_no_denominator_is_not_a_pass(self):
        summary = workspace_status(self.root)['factory']
        self.assertIsNone(summary['tasks'])
        self.assertEqual(summary['readable_ledgers'], 0)
        self.assertEqual(summary['outcomes']['first_pass_acceptance'], 'NOT_MEASURED')
        self.work.rmdir()
        self.assertEqual(workspace_status(self.root)['factory']['active'], 0)

    def test_review_candidates_are_scoped_and_do_not_grant_approval(self):
        self.assertEqual(self.workflow('improvements')['proposals'], [])
        data = copy.deepcopy(SAMPLE_LEDGER)
        data['tasks'][0]['execution']['status'] = 'implemented'
        data['tasks'][0]['verification']['status'] = 'stale'
        self.ledger.write_text(json.dumps(data))
        broken = self.work.parent / 'BUG-002-broken'
        broken.mkdir()
        (broken / self.ledger.name).write_text('{private content')
        results = self.workflow('improvements', expected=3)
        self.assertEqual([p['signal'] for p in results['proposals']], ['inconsistent', 'stale_evidence'])
        self.assertNotIn('private content', json.dumps(results))
        scoped = self.workflow('improvements', '--work-id', 'FEAT-001', expected=3)
        proposal, = scoped['proposals']
        self.assertEqual(proposal['sources'], [{'work_id': 'FEAT-001', 'path': 'artifacts/work/FEAT-001-orders',
                                                 'task_ids': ['T001']}])
        self.assertEqual(proposal['decision'], 'PROPOSED')
        self.assertFalse(scoped['state_mutated'] or scoped['next_skill_auto_invoked'])
        self.assertEqual(json.loads(self.ledger.read_text()), data)

    def test_risk_plan_is_advisory_not_a_task_ledger(self):
        quick = self.workflow('plan', '--intent', 'fix', '--signal', 'localized')
        self.assertEqual(quick['profile'], 'quick')
        self.assertNotIn('implementation-tasks.json', [a['id'] for a in quick['activities']])
        plan = self.workflow('plan', '--intent', 'investigate', '--risk', 'billing', '--risk', 'security')
        self.assertEqual(plan['profile'], 'assured')
        self.assertEqual(plan['activities'][0]['skill'], 'devflow-engineering-investigate')
        self.assertEqual(set(plan['safeguards']), {'billing', 'security'})
        seen = set()
        for node in plan['activities']:
            self.assertTrue(set(node['after']) <= seen)
            self.assertNotIn(node['id'], seen)
            seen.add(node['id'])
        self.assertIn('owner_review', seen)
        self.assertIn('independent_verification', seen)
        self.assertFalse(plan['next_skill_auto_invoked'] or plan['state_mutated'])
        self.assertFalse(list(self.work.iterdir()))

    def test_replan_respects_omissions_and_interruptions(self):
        args = ('plan', '--work-id', 'FEAT-001')
        initial = self.workflow(*args, expected=3)
        self.assertIn('missing_inputs', initial['attention'])
        (self.root / 'decision.md').write_text('Bounded fix')
        omissions = {name: {'reason': 'bounded fix', 'source_refs': ['decision.md']} for name in
                     ('implementation-tasks.json', 'test-specification.md', 'technical-design.md')}
        (self.work / 'requirements.md').write_text('---\nstatus: ACCEPTED\napproval: APPROVED\n---\n# Fix\n'
                                                    '```devflow-stage-applicability-json\n' + json.dumps(omissions) + '\n```\n')
        current = self.workflow(*args)
        self.assertEqual(set(current['omitted']), set(omissions))
        self.assertEqual(current['recommended_next_manual_skill'], 'devflow-development-implement')
        self.assertFalse(set(omissions).intersection(row['id'] for row in current['activities']))
        changed = self.workflow(*args, '--risk', 'billing', expected=3)
        self.assertIn('reassess_omissions', changed['attention'])
        self.assertIsNone(changed['recommended_next_manual_skill'])
        (self.work / 'pending.tmp').touch()
        paused = self.workflow(*args, '--intent', 'investigate', expected=3)
        self.assertIsNone(paused['recommended_next_manual_skill'])
        self.assertIn('interrupted_write', paused['attention'])
        self.assertEqual(paused['activities'][0]['id'], 'reconcile')
        self.assertTrue((self.work / 'pending.tmp').exists())
        self.workflow('plan', '--work-id', 'BUG-999', expected=1)

    def test_inconsistent_work_never_generates_implementation_plan(self):
        self.ledger.write_text('{')
        result = self.workflow('plan', '--work-id', 'FEAT-001', expected=3)
        self.assertEqual([step['id'] for step in result['activities']], ['reconcile'])
        self.assertIsNone(result['recommended_next_manual_skill'])

    def test_plan_uses_the_current_task_graph_without_authorizing_it(self):
        data = copy.deepcopy(SAMPLE_LEDGER)
        second = copy.deepcopy(data['tasks'][0])
        second['id'] = 'T002'
        second['spec']['depends_on'] = ['T001']
        data['tasks'].append(second)
        self.ledger.write_text(json.dumps(data))
        result = self.workflow('plan', '--work-id', 'FEAT-001', '--risk', 'billing', expected=3)
        self.assertEqual(result['task_dependencies'], {'T001': [], 'T002': ['T001']})
        self.assertIn('plan_approval', result['attention'])
        self.assertEqual(result['authorization'], 'NOT_EVALUATED')
        self.assertIn('risk_review', [row['id'] for row in result['activities']])
        self.assertEqual(json.loads(self.ledger.read_text()), data)
        self.workflow('plan', '--intent', 'fix', '--work-id', '', expected=1)
