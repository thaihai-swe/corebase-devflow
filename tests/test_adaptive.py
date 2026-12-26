"""Read-only adoption, resumption, reference project and evaluation regressions."""
import copy
import io
from contextlib import redirect_stdout
import json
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
from devflow_runtime.context.sources import safe_file
from devflow_runtime.tasks import store
from devflow_runtime.tasks.execution import RESERVATION
from devflow_runtime.tasks.freshness import verification_freshness
from devflow_runtime.workflow.cli import main as workflow_main
from devflow_runtime.workflow.status import workspace_status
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

    def test_ledger_write_limit_counts_serialized_utf8_bytes(self):
        ledger = self.work / 'implementation-tasks.json'
        raw = json.dumps(self.data, separators=(',', ':')).encode()
        ledger.write_bytes(raw)
        self.data['tasks'][0]['title'] += '界'
        size = len(dump(self.data))

        def change(data):
            data['tasks'][0]['title'] += '界'

        with patch.object(store, 'MAX_TASK_BYTES', size - 1):
            with self.assertRaisesRegex(ValueError, 'exceeds'):
                store.mutate(ledger, self.root, store.digest(raw), change)
            self.assertEqual(ledger.read_bytes(), raw)
        with patch.object(store, 'MAX_TASK_BYTES', size):
            result = store.mutate(ledger, self.root, store.digest(raw), change)
            self.assertEqual(store.load(ledger, self.root), result)
            self.assertEqual(ledger.stat().st_size, size)

    def test_malformed_evaluation_is_not_current(self):
        task = self.data['tasks'][0]
        path = self.work / 'evidence/evaluation.json'
        task['verification'].update(status='passed', receipt=path.relative_to(self.root).as_posix())
        for record in (None, [], {}, {'evidence': None}, {'evidence': [None]},
                       {'evidence': [{'path': [], 'sha256': 'invalid'}]}):
            with self.subTest(record=record):
                path.write_text(json.dumps(record))
                state, reasons = verification_freshness(task, self.work, self.root, inspect_path=safe_file)
                self.assertEqual(state, 'CHANGED')
                self.assertEqual(reasons[0]['reason'], 'Malformed evaluation receipt')

    def test_existing_route_uses_current_advice_not_new_product_default(self):
        (self.work / 'requirements.md').write_text('')
        current = workspace_status(self.root, 'FEAT-001')['items'][0]
        result = route(project=self.root, work_id='FEAT-001', intent='new-product', risk_flags=['billing'])
        self.assertEqual(result['first_skill'], current['recommended_next_manual_skill'])
        self.assertEqual(result['first_skill'], 'devflow-engineering-specify')
        investigation = route(project=self.root, work_id='FEAT-001', intent='investigate')
        self.assertEqual(investigation['first_skill'], 'devflow-engineering-investigate')
        self.assertIsNone(investigation['suggested_command'])
        self.assertIn('billing', result['safeguards'])
        self.assertFalse(result['state_mutated'])
        with self.assertRaises(ValueError):
            route(project=self.root, work_id='FEAT-999')

    def test_proportional_advice_does_not_authorize_or_omit_stages(self):
        for intent, signals, risks, advice in (
            ('fix', ['localized'], [], 'Quick'), ('fix', ['localized', 'limited-tests'], [], 'Standard'),
            ('fix', ['localized'], ['billing'], 'Assured'), ('api', ['localized'], [], 'Assured'),
            ('feature', ['cross-module'], [], 'Assured'), ('feature', [], [], 'Standard'),
        ):
            result = route(intent=intent, signals=signals, risk_flags=risks)
            self.assertTrue(result['considerations'][-1].startswith(advice + ':'))
            self.assertEqual(result['authorization'], 'NOT_EVALUATED')
            self.assertFalse(result['next_skill_auto_invoked'])
            self.assertNotIn('omission_review', result)

    def test_adaptive(self):
        for signals in ([], ['localized'], ['localized', 'limited-tests']):
            self.assertNotIn('omission_review', route(signals=signals))
        route_info = route(risk_flags=['security'], signals=['unknown-cause', 'architecture'])
        self.assertEqual(route_info['first_skill'], 'devflow-engineering-investigate')
        self.assertIn('security', route_info['safeguards'])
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

    def test_root_and_module_inventory_keep_ownership_scoped(self):
        (self.root / 'CODEOWNERS').write_text('* @team')
        (self.root / 'api').mkdir()
        (self.root / 'api/openapi.yaml').write_text('openapi: 3.0.0')
        before = sorted(self.root.rglob('*'))
        root = inventory(self.root)['observed']
        module = inventory(self.root, 'api')['observed']
        self.assertEqual(root['practices'], ['CODEOWNERS'])
        self.assertFalse(root['contracts'])
        self.assertFalse(module['practices'])
        self.assertEqual(module['contracts'], ['api/openapi.yaml'])
        self.assertEqual(before, sorted(self.root.rglob('*')))

    def test_slim_health_and_recorded_changes_are_not_approval(self):
        self.data['tasks'][0]['execution'].update(changed_files=['src/app.py'], blockers=['Confirm owner'])
        ledger = self.work / 'implementation-tasks.json'
        original = dump(self.data)
        ledger.write_bytes(original)
        (self.work.parent / 'FEAT-002-other').mkdir()
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(workflow_main(['status', '--project', str(self.root)]), 0)
        self.assertIn('Readable ledgers: 1/2', out.getvalue())
        self.assertIn('Verified tasks in readable ledgers: 0/1', out.getvalue())
        self.assertNotIn('src/app.py', out.getvalue())
        with redirect_stdout(io.StringIO()) as out:
            rc = workflow_main(['resume', '--project', str(self.root), '--work-id', 'FEAT-001'])
        self.assertIn(rc, (0, 3), out.getvalue())
        self.assertIn('recorded_changes={"T001":["src/app.py"]}', out.getvalue())
        self.assertIn('recorded_blockers=["Confirm owner"]', out.getvalue())
        self.assertIn('Approval has not been checked', out.getvalue())
        self.assertEqual(ledger.read_bytes(), original)

    def workflow_output(self, *args):
        with redirect_stdout(io.StringIO()) as out:
            code = workflow_main([*args, '--project', str(self.root)])
        return code, out.getvalue().strip()

    def test_large_resume_preserves_blockers_and_complete_json(self):
        tasks = []
        self.data['tasks'] = tasks
        for i in range(55):
            task = copy.deepcopy(SAMPLE_LEDGER['tasks'][0])
            task['id'] = f'T{i + 1:03}'
            path = 'src/' + 'feature_' * 18 + str(i) + '.py'
            task['spec']['targets'] = [path]
            task['execution']['changed_files'] = [path]
            tasks.append(task)
        tasks[-1]['execution']['blockers'] = ['Confirm owner', 'Bearer ' + 'x' * 20]
        ledger = self.work / 'implementation-tasks.json'
        ledger.write_bytes(dump(self.data))
        args = ('resume', '--work-id', 'FEAT-001')
        code, slim = self.workflow_output(*args)
        full_code, full = self.workflow_output(*args, '--format', 'json')
        self.assertEqual(code, full_code)
        self.assertLessEqual(len(slim.encode()), 8192)
        self.assertIn('Confirm owner', slim)
        self.assertIn('55 file entries across 55 tasks', slim)
        self.assertIn('--format json', slim)
        self.assertIn('T001: "src/feature_', slim)
        self.assertNotIn('T055: "src/feature_', slim)
        self.assertNotIn('x' * 20, slim + full)
        self.assertEqual(json.loads(full)['items'][0]['recorded_changes'],
                         {t['id']: t['execution']['changed_files'] for t in tasks})
        tasks[-1]['execution']['blockers'] = ['Unresolved ' * 800]
        ledger.write_bytes(dump(self.data))
        code, slim = self.workflow_output(*args)
        self.assertEqual(code, 3)
        self.assertTrue(slim.startswith('REVIEW_REQUIRED: resume exceeds 8 KiB'), slim[:150])

    def test_health_counts_stale_tasks_and_excludes_unreadable_ledgers(self):
        ledgers = []
        for i in (1, 2):
            wid = f'FEAT-{i:03}'
            work = self.work.parent / (wid + '-orders')
            work.mkdir(exist_ok=True)
            data = copy.deepcopy(self.data)
            data['work_id'] = wid
            data['tasks'][0]['execution']['status'] = 'implemented'
            data['tasks'][0]['verification']['status'] = 'stale'
            ledgers.append(work / 'implementation-tasks.json')
            ledgers[-1].write_bytes(dump(data))
        code, view = self.workflow_output('status')
        self.assertEqual(code, 0)
        self.assertIn('Stale tasks: 2 | Readable ledgers: 2/2', view)
        self.assertIn('Verified tasks in readable ledgers: 0/2', view)
        for ledger in ledgers:
            ledger.write_text('{')
        code, view = self.workflow_output('status')
        self.assertEqual(code, 0)
        self.assertIn('Work needing review: 2/2', view)
        self.assertIn('Readable ledgers: 0/2', view)
        self.assertNotIn('Verified tasks in readable ledgers:', view)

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
        routed = route(project=self.root, work_id='FEAT-001', intent='feature')
        dashboard = workspace_status(self.root, 'FEAT-001')['items'][0]
        self.assertEqual(dashboard['continuation_status'], routed['status'])
        self.assertIsNone(routed['first_skill'])
        for key in ('recovery', 'reason', 'blockers', 'suggested_command'):
            self.assertEqual(item[key], routed[key])
            self.assertEqual(item[key], dashboard[key])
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

    def test_cross_language_symbol_selection_and_deduplication(self):
        (self.root / 'docs').mkdir()
        (self.root / 'docs/requirements.md').write_text('# Requirements\n')
        self.assertIn('docs/requirements.md', inventory(self.root)['observed']['knowledge'])
        (self.root / 'api.py').write_text('def unrelated(): pass\n\ndef publish(): pass\n')
        (self.root / 'client.js').write_text('export function receive(data) { return data; }\n')
        selected = [{'path': 'api.py', 'symbol': 'publish', 'reason': 'producer'},
                    {'path': 'client.js', 'symbol': 'receive', 'reason': 'consumer'}]
        result = retrieve_sources(self.root, selected + selected)
        slim = render_slim(result)
        self.assertTrue(result['mandatory_context_complete'])
        self.assertIn('def publish(', slim)
        self.assertIn('function receive(', slim)
        self.assertNotIn('def unrelated(', slim)
        self.assertEqual(len(result['deduplicated']), 2)

    def test_impact_resolves_one_snapshot_and_reports_only_affected_link_gaps(self):
        from devflow_runtime.workflow import impact
        from devflow_runtime.context import sources
        (self.work / 'implementation-tasks.json').write_bytes(dump(self.data))
        req = self.work / 'requirements.md'
        req.write_text('REQ-001: AC-001\nAC-001: Validate.\nAC-002: Other.\nTEST-001: Validate.\n')
        with patch.object(sources, '_read_source', wraps=sources._read_source) as read:
            result = impact.analyze(self.root, 'FEAT-001', identifiers=['REQ-001'])
        self.assertEqual(read.call_count, 1)
        self.assertEqual(result['impact_summary']['criteria_without_test_links'], ['id:AC-001'])
        req.write_text(req.read_text() + 'TEST-001 | AC-001\n')
        linked = impact.analyze(self.root, 'FEAT-001', identifiers=['REQ-001'])
        self.assertEqual(linked['impact_summary']['criteria_without_test_links'], [])
        self.assertEqual(linked['approval'], 'NOT_EVALUATED')

    def test_impact_custom_heading_and_concurrent_edit(self):
        from devflow_runtime.workflow import impact
        self.data['tasks'][0]['spec']['tests'] = ['Retry behavior']
        (self.work / 'implementation-tasks.json').write_bytes(dump(self.data))
        req = self.work / 'requirements.md'
        req.write_text('AC-001: Validate.\n## Retry behavior\nOnly one effect.\n')
        result = impact.analyze(self.root, 'FEAT-001')
        self.assertNotIn('Definition missing or ambiguous: Retry behavior', result['unknown_boundaries'])
        req.write_text('AC-001: Validate.\n## Retry behavior\n')
        empty = impact.analyze(self.root, 'FEAT-001')
        self.assertIn('Definition missing or ambiguous: Retry behavior', empty['unknown_boundaries'])
        resolve = impact.reference

        def edited(*args, **kwargs):
            req.write_text('AC-001: Changed.\n')
            return resolve(*args, **kwargs)

        with patch.object(impact, 'reference', side_effect=edited):
            with self.assertRaisesRegex(ValueError, 'Source changed'):
                impact.analyze(self.root, 'FEAT-001')

    def test_observed_scope(self):
        from devflow_runtime.workflow.impact import analyze
        (self.work / 'implementation-tasks.json').write_bytes(dump(self.data))
        result = analyze(self.root, 'FEAT-001', changed=['src/app.py', 'src/app.py.bak'], task_id='T001')
        self.assertEqual(result['scope_review']['outside_targets'], ['src/app.py.bak'])
        self.assertEqual(result['scope_review']['authorship'], 'UNKNOWN')

    def test_closure_observes_each_task_once(self):
        from devflow_runtime.validators import artifacts
        (self.work / 'implementation-tasks.json').write_bytes(dump(self.data))
        with patch.object(artifacts, 'load_task_file', wraps=artifacts.load_task_file) as load, \
                patch.object(artifacts, 'freshness_details', wraps=artifacts.freshness_details) as fresh:
            self.assertTrue(close_check(self.root, 'FEAT-001')['blockers'])
        self.assertEqual(load.call_count, 1)
        self.assertEqual(fresh.call_count, len(self.data['tasks']))
        from devflow_runtime.workflow import overview, status
        with patch.object(overview, 'recovery_findings', wraps=overview.recovery_findings) as scan, \
                patch('devflow_runtime.workflow.recovery.recovery_findings', side_effect=AssertionError('repeat scan')):
            item = status.workspace_status(self.root, 'FEAT-001')['items'][0]
        self.assertIn('parallel', item)
        self.assertEqual(scan.call_count, 1)
