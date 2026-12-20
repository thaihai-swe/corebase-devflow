import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'runtime'))
from devflow_runtime.validators.check_cli import run_check

SPEC = '''### Functional & non-functional requirements
| REQ-1 | Restore stock | MUST | Owner interview |
### Acceptance criteria
| AC-1 | Cancel restores three units | No duplicate | Replay | REQ-1 |
## Risks, assumptions and blockers
'''


class ReadinessTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.work = self.root / 'artifacts/work/FEAT-001-orders'
        self.work.mkdir(parents=True)

    def codes(self, spec=SPEC, enabled=True):
        (self.work / 'requirements.md').write_text(spec)
        result = run_check(self.root, 'FEAT-001', include_spec=enabled)
        return {f['code'] for f in result['findings'] if f['severity'] == 'MUST_BLOCK'}

    def test_spec(self):
        self.assertFalse(self.codes())
        self.assertFalse(self.codes('', False))
        self.assertIn('SPEC_EMPTY', self.codes('```\n' + SPEC + '```'))
        self.assertIn('SPEC_ID', self.codes(SPEC * 2))
        self.assertIn('SPEC_METHOD', self.codes(SPEC.replace('Replay', 'UNKNOWN')))
        self.assertIn('SPEC_SOURCE', self.codes(SPEC.replace('Owner interview', 'TBD')))
        self.assertIn('SPEC_DECISION', self.codes(SPEC + '| Limits | owner | price | Sam | OPEN |'))

    def test_spec_review(self):
        self.codes(SPEC + '| Limits | owner | price | Sam | OPEN |')
        def review():
            return run_check(self.root, 'FEAT-001', include_spec=True)['specification']
        self.assertEqual(review()['open_decisions'], ['Limits'])
        self.assertFalse(review()['plan_present'])
        self.assertEqual(review()['criteria']['AC-1'], {'requirements': ['REQ-1'], 'tests': []})
        plan = self.work / 'test-specification.md'
        plan.write_text('## Acceptance criteria coverage\n| TEST-1 | AC-1 | unit | Cancel | TBD | reset | NOT_RUN |')
        self.assertEqual(review()['criteria']['AC-1']['tests'], [])
        plan.write_text(plan.read_text().replace('TBD', 'Stock +3'))
        self.assertEqual(review()['criteria']['AC-1']['tests'], ['TEST-1'])
        self.assertNotIn('specification', run_check(self.root, 'FEAT-001'))

    def test_links(self):
        self.assertEqual(self.codes(SPEC.replace('REQ-1 |\n##', 'REQ-2 |\n##')),
                         {'SPEC_UNKNOWN_REQUIREMENT', 'SPEC_AC_GAP'})
        plan = self.work / 'test-specification.md'
        table = '## Acceptance criteria coverage\n| TEST-1 | AC-1 | unit | Cancel | Stock +3 | reset | NOT_RUN |'
        plan.write_text(table)
        self.assertFalse(self.codes())
        plan.write_text(table.replace('AC-1', 'AC-9') + '\nMention AC-1')
        self.assertEqual(self.codes(), {'SPEC_UNKNOWN_AC', 'SPEC_TEST_GAP'})
        plan.write_text(table.replace('Stock +3', 'UNKNOWN'))
        self.assertEqual(self.codes(), {'SPEC_TEST_ROW', 'SPEC_TEST_GAP'})

    def test_scoped_inventory(self):
        from devflow_runtime.workflow.overview import inventory
        module = self.root / 'services/books'
        module.mkdir(parents=True)
        (module / 'openapi.yaml').touch()
        (module / 'pytest.ini').touch()
        (module / 'contracts').symlink_to(self.root)
        result = inventory(self.root, 'services/books')
        self.assertEqual(result['observed']['contracts'], ['services/books/openapi.yaml'])
        self.assertEqual(result['observed']['practices'], ['services/books/pytest.ini'])
        self.assertIn('services/books/contracts', result['unknown'])
        for name in ('..', 'missing', 'services/books/contracts', '.git'):
            with self.assertRaises(ValueError):
                inventory(self.root, name)

    def test_learning_review(self):
        import hashlib
        from devflow_runtime.validators.check_cli import run_check_docs
        doc = self.root / 'docs/project/memory/FEAT-001.md'
        doc.parent.mkdir(parents=True)
        src = self.root / 'policy.md'
        src.write_bytes(b'original')
        digest = hashlib.sha256(src.read_bytes()).hexdigest()
        text = f'''---
type: KnowledgeRecord
status: ACCEPTED
approval: APPROVED
sources:
  - path: policy.md
    sha256: sha256:{digest}
---
## Correction follow-up
| Retry | src/ | Replay test | Owner | 0 | 2 |
'''
        def records(body, path='src/a'):
            doc.write_text(body)
            return run_check_docs(self.root, knowledge_map=True, scope=[path])['knowledge_map'].get('corrections', [])
        self.assertEqual(records(text, 'src2/a'), [])
        self.assertEqual(records(text)[0]['use'], 'INSPECT_SOURCE')
        self.assertEqual(records(text.replace('APPROVED', 'NOT_APPROVED'))[0]['use'], 'REVIEW_REQUIRED')
        self.assertEqual(records(text.replace('0 | 2', '1 | 2'))[0]['use'], 'REVIEW_REQUIRED')
        self.assertEqual(records(text.replace('0 | 2', '3 | 2')), [])
        src.write_bytes(b'changed')
        self.assertEqual(records(text)[0]['use'], 'REVIEW_REQUIRED')

    def test_intents(self):
        from devflow_runtime.workflow.router import route
        self.assertEqual(route(intent='fix')['scope'], 'unconfirmed')
        self.assertEqual(route(signals=['localized'], intent='fix')['scope'], 'localized')
        for intent in ('api', 'migration'):
            self.assertIn('migration' if intent == 'migration' else 'public-interface', route(intent=intent)['safeguards'])
        self.assertEqual(route(intent='new-product')['first_skill'], 'devflow-product-discover')
        advised = route(risk_flags=['billing'], signals=['localized'], intent='investigate')
        self.assertEqual(advised['first_skill'], 'devflow-engineering-investigate')
        self.assertIn('billing', advised['safeguards'])
        self.assertIn('billing', advised['starting_prompt'])
        self.assertFalse(advised['next_skill_auto_invoked'])

    def test_conditional_design(self):
        nfr = SPEC.replace('REQ-1', 'NFR-1')
        self.assertIn('NFR_GAP', self.codes(nfr))
        nfr += '### Quality targets\n| NFR-1 | 50 clients | p95 | 1s | load test |\n'
        design = self.work / 'technical-design.md'
        text = '''### Contract changes
| /books | API | Mobile | COMPATIBLE | AC-1 | Replay |
### Delivery units
| UNIT-1 | Stock | AC-1 | NONE | UNPLANNED | Replay |
'''
        design.write_text(text)
        self.assertFalse(self.codes(nfr))
        design.write_text(text.replace('NONE', 'UNIT-1').replace('Mobile', 'UNKNOWN'))
        self.assertEqual(self.codes(nfr), {'UNIT_DEPENDENCY', 'CONTRACT_GAP'})
        self.assertIn('RELATED_WORK', self.codes(nfr + '### Related repositories\n| api | FEAT-1 | main | Stock | Team |'))

    def test_parallel(self):
        from copy import deepcopy
        from task_support import SAMPLE_LEDGER
        from devflow_runtime.tasks.projections import parallel_ready
        ledger = deepcopy(SAMPLE_LEDGER)
        first = ledger['tasks'][0]
        second = deepcopy(first)
        second['id'] = 'T002'
        second['spec']['targets'] = ['src2/file.py']
        ledger['tasks'].append(second)
        def pending():
            return parallel_ready(ledger, self.work, self.root)['eligible_pending']
        self.assertEqual(pending(), [])
        ledger['plan']['approval'] = 'APPROVED'
        self.assertEqual(pending(), ['T001', 'T002'])
        second['spec']['depends_on'] = ['T001']
        self.assertEqual(pending(), ['T001'])
        second['spec']['depends_on'] = []
        second['spec']['targets'] = ['SRC']
        self.assertFalse(pending())
        second['execution']['status'] = 'in_progress'
        self.assertFalse(pending())
        second['spec']['targets'] = ['src2/file.py']
        self.assertEqual(pending(), ['T001'])
        (self.work / 'changes.tmp').touch()
        self.assertFalse(pending())

    def test_release(self):
        from devflow_runtime.validators.release import check_release, PRE, POST
        report = self.root / 'artifacts/releases/R1-books/release-readiness.md'
        report.parent.mkdir(parents=True)
        def review(gates, post=False):
            report.write_text('## Operational evidence\n' + ''.join(f'| {g} | Ops | CI-12 | PASS |\n' for g in gates))
            return check_release(self.root, 'R1-books', post)[0]
        self.assertFalse(review(PRE))
        self.assertEqual(len(review(PRE, True)), 4)
        self.assertFalse(review(PRE + POST, True))
        self.assertTrue(review(PRE + ('rollback',)))
        self.assertTrue(review(PRE[1:]))
        with self.assertRaises(ValueError):
            check_release(self.root, '../outside')

    def test_team_projection(self):
        from devflow_runtime.validators.check_cli import run_check_docs
        docs = self.root / 'docs/project'
        for team in ('orders', 'billing'):
            folder = docs / 'teams' / team
            folder.mkdir(parents=True)
            (folder / 'conventions.md').write_text(f'---\nteam: {team}\nstatus: DRAFT\n---\n## Standards Index\n'
                                                   f'| {team} | * | missing.md | fixture | PROPOSED | UNKNOWN | retry |\n')
        (docs / 'profile.md').write_text('---\nstatus: DRAFT\n---\n')
        graph = run_check_docs(self.root, knowledge_map=True, team='orders')['knowledge_map']
        self.assertEqual([r['id'] for r in graph['standards']], ['orders'])
        self.assertEqual(len(graph['documents']), 2)
        with self.assertRaises(ValueError):
            run_check_docs(self.root, knowledge_map=True, team='../outside')

    def test_engineering_coverage(self):
        from devflow_runtime.workflow.overview import engineering_status
        self.codes(SPEC.replace('## Risks', '| AC-2 | Retry | Twice | Count | REQ-1 |\n## Risks'))
        data = {'tasks': [{'id': name, 'spec': {'ac': ['AC-1', 'AC-9']}} for name in ('T001', 'T002')]}
        for state in ('passed', 'failed', 'stale', 'blocked', 'not_run'):
            report = engineering_status(self.root, 'FEAT-001', data, {'T001': 'passed', 'T002': state})
            self.assertEqual(report['verification'][state], ['AC-1'])
            self.assertEqual(report['verification']['unmapped'], ['AC-2'])
            self.assertEqual(report['undeclared_criteria'], ['AC-9'])
            self.assertEqual(report['release']['status'], 'NOT_EVALUATED')

    def test_installed_commands(self):
        import json
        import subprocess
        from task_support import SAMPLE_LEDGER
        kit = Path(__file__).resolve().parents[1]
        subprocess.run(['bash', str(kit / 'install.sh'), '--target', str(self.root)],
                       check=True, capture_output=True)
        (self.work / 'requirements.md').write_text(SPEC.replace('AC-1', 'AC-001'))
        (self.work / 'implementation-tasks.json').write_text(json.dumps(SAMPLE_LEDGER))
        def run(*args, code=0):
            proc = subprocess.run(['./.corebase-devflow/bin/corebase-devflow', *args], cwd=self.root,
                                  capture_output=True, text=True)
            self.assertEqual(proc.returncode, code, proc.stdout + proc.stderr)
            return json.loads(proc.stdout)
        self.assertFalse(run('task', 'parallel-ready', '--work-id', 'FEAT-001', code=3)['eligible_pending'])
        item = run('workflow', 'status', '--work-id', 'FEAT-001', '--format', 'json')['items'][0]
        self.assertEqual(item['tasks']['mapped_acs_verified'], 0)
        self.assertEqual(item['tasks']['mapped_acs'], 1)
        report = self.root / 'artifacts/releases/R1-books/release-readiness.md'
        report.parent.mkdir(parents=True)
        report.write_text('## Operational evidence\n')
        self.assertFalse(run('check', '--release', 'R1-books', '--format', 'json', code=3)['evidence_verified'])
        args = ('workflow', 'status', '--engineering', '--work-id', 'FEAT-001', '--format', 'json')
        before = {p: p.read_bytes() for p in self.work.iterdir()}
        result = run(*args, '--release', 'R1-books', code=3)
        item = result['items'][0]
        self.assertEqual(item['engineering']['release']['status'], 'REVIEW_REQUIRED')
        self.assertEqual(item['engineering']['verification']['not_run'], ['AC-001'])
        self.assertIsNone(item['recommended_next_manual_skill'])
        self.assertFalse(result['state_mutated'])
        self.assertEqual(before, {p: p.read_bytes() for p in self.work.iterdir()})
        run('workflow', 'status', '--engineering', code=1)
        run(*args, '--release', '../outside', code=1)
