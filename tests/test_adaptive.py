"""Read-only adoption, resumption, reference project and evaluation regressions."""
import copy
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'runtime'), str(ROOT / 'tools')]
from task_support import SAMPLE_LEDGER
from devflow_runtime.context.retrieval import retrieve_sources
from devflow_runtime.context.formatters import render_slim
from devflow_runtime.knowledge import KnowledgeMap
from devflow_runtime.tasks.execution import RESERVATION
from devflow_runtime.tasks.freshness import freshness_details, upstream_digest
from devflow_runtime.tasks.lifecycle import require_dependencies
from devflow_runtime.tasks.projections import next_ready_task
from devflow_runtime.tasks.schema import dump, validate
from devflow_runtime.workflow.helpers import close_check, resume
from devflow_runtime.workflow.overview import inventory
from devflow_runtime.workflow.router import route
from evaluate_pilot import METHOD_ARMS, dry_run_fixture, evaluate


class AdaptiveTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.work = self.root / 'artifacts/work/FEAT-001-orders'
        (self.work / 'evidence').mkdir(parents=True)
        (self.work / 'requirements.md').write_text('# Orders\nAC-001: Validate orders.\n')
        self.data = copy.deepcopy(SAMPLE_LEDGER)

    def test_adaptive(self):
        self.assertFalse(route()['omission_review'])
        self.assertTrue(route(signals=['localized'])['omission_review'])
        for signal in ('limited-tests', 'external-dependency', 'ambiguous', 'cross-module', 'unknown-cause'):
            self.assertFalse(route(signals=['localized', signal])['omission_review'])
        route_info = route(risk_flags=['security'], signals=['unknown-cause', 'architecture'])
        self.assertEqual(route_info['first_skill'], 'devflow-engineering-investigate')
        self.assertTrue(route_info['conditional_safeguards'])
        self.assertFalse(route_info['next_skill_auto_invoked'])

    def test_discovery_and_conflict(self):
        (self.root / 'README.md').write_text('Existing')
        (self.root / 'package.json').write_text('{}')
        self.assertEqual(inventory(self.root)['observed']['build'], ['package.json'])
        self.assertEqual((self.root / 'README.md').read_text(), 'Existing')
        knowledge = KnowledgeMap(self.root)
        for name, revision in (('a.md', 'a'), ('b.md', 'b')):
            knowledge.source(name, 'README.md', 'sha256:' + revision * 64, 'source')
        self.assertIn('KNOWLEDGE_BASELINE_CONFLICT', [i['code'] for i in knowledge.findings])

    def test_resume_detects_interrupted_and_unlinked_evidence(self):
        ledger = self.work / 'implementation-tasks.json'
        ledger.write_bytes(dump(self.data))
        log = self.work / 'evidence/RUN-1.log'
        log.write_bytes(RESERVATION)
        (log.parent / 'RUN-2.log').write_text('independent evidence')
        result = resume(self.root, 'FEAT-001')
        self.assertEqual(result['status'], 'REVIEW_REQUIRED')
        item = result['items'][0]
        self.assertEqual([f['code'] for f in item['recovery']], ['UNFINISHED_CHECK', 'UNLINKED_EVIDENCE'])
        self.assertFalse(item['recovery'][1]['blocking'])
        self.assertEqual(item['delta'], 'NOT_DECLARED')
        self.assertEqual(result['git']['working_tree'], 'UNKNOWN')
        self.assertTrue(any('RUN-1.log' in msg for msg in close_check(self.root, 'FEAT-001')['blockers']))
        self.assertEqual(log.read_bytes(), RESERVATION)
        self.assertEqual(ledger.read_bytes(), dump(self.data))

    def chain(self):
        first = self.data['tasks'][0]
        second, third = copy.deepcopy(first), copy.deepcopy(first)
        second['id'], third['id'] = 'T002', 'T003'
        second['spec']['depends_on'] = ['T001']
        third['spec']['depends_on'] = ['T002']
        self.data['tasks'] += [second, third]
        for task in (first, second):
            task['execution'].update(status='implemented', revision='A')
        third['execution']['status'] = 'in_progress'
        return first, second, third

    def test_transitive_block(self):
        first, _, third = self.chain()
        self.assertEqual(next_ready_task(self.data, self.work, self.root)['ready_tasks'], ['T003'])
        first['verification']['status'] = 'stale'
        ready = next_ready_task(self.data, self.work, self.root)
        self.assertNotIn('T003', ready['ready_tasks'])
        self.assertEqual(ready['task_issues']['T003'][0]['path'], 'T001')
        with self.assertRaisesRegex(ValueError, 'T001'):
            require_dependencies(third, self.data, self.work, self.root)

    def test_changed_ancestor_after_reverification(self):
        first, _, third = self.chain()
        third['verification'].update(status='passed', upstream_digest=upstream_digest(third, self.data))
        with patch('devflow_runtime.tasks.freshness.local_freshness', side_effect=lambda *a, **kw: (True, [])):
            first['execution']['revision'] = 'B'
            ok, reasons = freshness_details(third, self.work, self.root, _state=(self.data, self.work))
            self.assertFalse(ok)
            self.assertEqual(reasons[0]['path'], 'depends_on')

    def test_digest_format(self):
        review = self.data['tasks'][0]['verification']
        review['upstream_digest'] = 'sha256:' + 'a' * 64
        validate(self.data, self.work, self.root)
        review['upstream_digest'] = 'bad'
        with self.assertRaisesRegex(ValueError, 'digest'):
            validate(self.data, self.work, self.root)

    def test_matched_methods(self):
        data = dry_run_fixture()
        data['runs'] = [dict(data['runs'][0], approach=arm, run_id=arm) for arm in METHOD_ARMS]
        baseline = evaluate(data)['matched_groups'][0]['baseline']
        self.assertIn('first_pass_acceptance_rate', baseline)
        self.assertEqual(baseline['metrics']['uncached_input_tokens']['measured_trials'], 1)
        data['runs'].pop()
        self.assertFalse(evaluate(data)['matched_groups'])

    def test_reference_context(self):
        root = ROOT / 'tests/fixtures/orders'
        self.assertIn('docs/requirements.md', inventory(root)['observed']['knowledge'])
        selected = [{'path': 'src/orders.py', 'symbol': 'cancel', 'reason': 'transition'},
                    {'path': 'src/client.js', 'symbol': 'cancellationNotice', 'reason': 'consumer'}]
        result = retrieve_sources(root, selected + selected)
        slim = render_slim(result)
        self.assertTrue(result['mandatory_context_complete'])
        self.assertIn('def cancel(', slim)
        self.assertIn('function cancellationNotice(', slim)
        self.assertNotIn('def reserve(', slim)
        self.assertEqual(len(result['deduplicated']), 2)

    def test_observed_scope(self):
        from devflow_runtime.workflow.impact import analyze
        (self.work / 'implementation-tasks.json').write_bytes(dump(self.data))
        result = analyze(self.root, 'FEAT-001', changed=['src/app.py', 'src/app.py.bak'], task_id='T001')
        self.assertEqual(result['scope_review']['outside_targets'], ['src/app.py.bak'])
        self.assertEqual(result['scope_review']['authorship'], 'UNKNOWN')

    def test_reference_mutations(self):
        project = self.root / 'orders'
        shutil.copytree(ROOT / 'tests/fixtures/orders', project)
        source = project / 'src/orders.py'
        baseline = source.read_text()
        for old, new, failure in [('', '', ''),
                                  ('type(qty) is not int', 'not isinstance(qty, int)', 'test_invalid_quantity'),
                                  ('available>=?', 'available>?', 'test_exact_stock'),
                                  ('(qty, sku)', '(1, sku)', 'test_paid_replay'),
                                  (" AND state='reserved'", '', 'test_shipped'),
                                  ("available+? WHERE sku=?", "available+? WHERE ? IS NOT NULL", 'test_isolate_orders'),
                                  ('CREATE TABLE events (order_id', 'CREATE TABLE events (id', 'test_existing_consumer_contract'),
                                  ('        return db.execute', '        db.commit()\n        return db.execute', 'test_reservation_rollback'),
                                  ('if paid:', 'if True:', 'test_unpaid'),
                                  ('        if paid:', '        db.commit()\n        if paid:', 'test_rollback')]:
            with self.subTest(mutation=failure):
                source.write_text(baseline.replace(old, new))
                check = subprocess.run([sys.executable, '-B', '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'check_*.py'],
                                       cwd=project, capture_output=True, text=True, timeout=10)
                self.assertEqual(check.returncode, int(bool(failure)), check.stderr)
                self.assertIn('FAIL: ' + failure if failure else 'OK', check.stderr)

    def test_inspected_route(self):
        from devflow_runtime.workflow.discovery import inspect_route
        subprocess.run(['git', 'init', '-q'], cwd=self.root, check=True)
        (self.root / 'orders.py').write_text('from . import db\n# refund with permission\n')
        (self.root / 'test_orders.py').write_text('')
        subprocess.run(['git', 'add', 'test_orders.py'], cwd=self.root, check=True)
        advice = inspect_route(self.root, ['orders.py'], risk_flags=['migration'], signals=['localized'])
        self.assertEqual(advice['declared_risks'], ['migration'])
        self.assertEqual(advice['risk_flags'], ['authorization', 'billing', 'migration'])
        self.assertEqual(advice['related_tracked_names'], ['test_orders.py'])
        self.assertFalse(advice['omission_review'])
        self.assertFalse(advice['next_skill_auto_invoked'])
        self.assertNotIn('refund with permission', str(advice))
        for path in ('../outside.py', 'missing.py'):
            with self.assertRaises((ValueError, OSError)):
                inspect_route(self.root, [path])
