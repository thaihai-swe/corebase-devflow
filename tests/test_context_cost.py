"""Budget, incremental scope, conflict, evidence and matched comparison regressions."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'runtime'), str(ROOT / 'tools')]
from devflow_runtime.context.assembly import assemble_context, save_seen
from devflow_runtime.context.formatters import render_slim
from devflow_runtime.context.retrieval import retrieve_sources
from devflow_runtime.context.sources import read_source
from evaluate_pilot import dry_run_fixture, evaluate


class ContextCostTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def assemble(self, paths, skill='design', selectors=(), shared=True):
        decisions = []
        for path in paths:
            digest = read_source(self.root, path)[1]
            source = {'decision': 'READ_SECTION', 'path': path, 'actual_digest': digest}
            decisions.append({'role': path, 'decision': 'READ_SECTION', 'necessity': 'required', 'sources': [source]})
        delivered = {}
        plan = {'status': 'STRUCTURALLY_READY', 'decisions': decisions}
        with patch('devflow_runtime.context.assembly.auto_reuse', return_value=plan):
            result = assemble_context(ROOT, self.root, 'FEAT-001', skill, session='session1',
                                      shared_delta=shared, delivered=delivered, detail_selectors=selectors)
        if delivered:
            save_seen(self.root, 'FEAT-001', 'session1', delivered)
        return result

    def test_assembly_reads_contract_and_unchanged_requirements_once_per_request(self):
        work = self.root / 'artifacts/work/FEAT-001-demo'
        work.mkdir(parents=True)
        requirements = work / 'requirements.md'
        original = Path.open
        reads = []

        def observe(path, *args, **kwargs):
            reads.append(path.name)
            return original(path, *args, **kwargs)

        for value in ('first', 'other'):
            requirements.write_text('# Requirements\nAC-001: ' + value)
            reads.clear()
            with patch.object(Path, 'open', observe):
                result = assemble_context(ROOT, self.root, 'FEAT-001', 'devflow-engineering-design',
                                          not_applicable=('architecture_constraints', 'existing_code_and_tests'))
            self.assertTrue(result['mandatory_context_complete'])
            self.assertEqual(reads.count('contract.json'), 1)
            self.assertEqual(reads.count('requirements.md'), 1)
            self.assertIn('AC-001: ' + value, str(result))

    def test_optional_starter_check_shares_retrieval_snapshot(self):
        source = self.root.resolve() / 'docs/notes.md'
        source.parent.mkdir()
        source.write_text('# Notes\nCurrent information')
        path = 'docs/notes.md'
        decision = {'role': 'notes', 'necessity': 'optional', 'decision': 'READ_SECTION',
                    'sources': [{'decision': 'READ_SECTION', 'path': path,
                                 'actual_digest': read_source(self.root, path)[1]}]}
        plan = {'status': 'STRUCTURALLY_READY', 'decisions': [decision]}
        with patch('devflow_runtime.context.assembly.auto_reuse', return_value=plan), \
                patch.object(Path, 'open', autospec=True, side_effect=Path.open) as opened:
            result = assemble_context(ROOT, self.root, 'FEAT-001', 'design')
        self.assertIn('Current information', render_slim(result))
        self.assertEqual(sum(call.args[0] == source for call in opened.call_args_list), 1)

    def test_cross_skill_and_conflict(self):
        for name in ('a.md', 'b.md'):
            (self.root / name).write_text('AC-1: Clients must send timestamps.')
        self.assemble(['a.md'])
        result = self.assemble(['a.md'], 'tests')
        self.assertEqual(result['runtime_metrics']['unchanged_delta_count'], 1)
        (self.root / 'b.md').write_text('AC-1: Clients shall not send timestamps.')
        result = self.assemble(['a.md', 'b.md'], 'tests')
        self.assertFalse(result['mandatory_context_complete'])
        self.assertIn('Opposing requirements', render_slim(result))
        self.assertEqual(self.assemble(['a.md'], 'tests', shared=False)['selected_selector_count'], 1)

    def test_verification_never_inherits_or_publishes_shared_excerpts(self):
        (self.root / 'a.md').write_text('AC-001: Current evidence')
        self.assemble(['a.md'])
        for _ in range(2):
            review = self.assemble(['a.md'], 'devflow-quality-verify')
            self.assertIn('Current evidence', render_slim(review))
        (self.root / 'a.md').write_text('AC-001: Revised evidence')
        self.assemble(['a.md'], 'devflow-quality-verify')
        self.assertIn('Revised evidence', render_slim(self.assemble(['a.md'])))

    def test_nested_symbols_share_lines_only_within_one_render(self):
        (self.root / 'x.py').write_text('class C:\n    def run(self):\n        return 42\n')
        for names in (('C', 'run'), ('run', 'C')):
            result = retrieve_sources(self.root, [{'path': 'x.py', 'symbol': name, 'reason': 'test'} for name in names])
            for _ in range(2):
                text = render_slim(result)
                self.assertEqual(text.count('return 42'), 1)
                self.assertIn('above L2-3', text)
                self.assertIn('class C:', text)
            self.assertEqual(sum(len(s['excerpt']['lines']) for s in result['sources']), 5)

    def test_local_dependency_change(self):
        (self.root / 'pkg').mkdir()
        (self.root / 'pkg/a.py').write_text('from .b import value\ndef compute():\n    return value')
        dep = self.root / 'pkg/b.py'
        dep.write_text('value = 1')
        def assemble():
            return self.assemble(['pkg/a.py'], selectors=[('symbol', 'pkg/a.py=compute')])
        self.assertEqual(assemble()['selected_selector_count'], 1)
        self.assertEqual(assemble()['selected_selector_count'], 0)
        dep.write_text('value = 2')
        self.assertEqual(assemble()['selected_selector_count'], 1)

    def test_partial_symbol_not_reused(self):
        (self.root / 'x.py').write_text('def compute():\n' + '    pass\n' * 30)
        result = retrieve_sources(self.root, [{'path': 'x.py', 'reason': 'test', 'symbol': 'compute'}])
        self.assertFalse(result['mandatory_context_complete'])
        for _ in range(2):
            result = self.assemble(['x.py'], selectors=[('symbol', 'x.py=compute')])
            self.assertEqual(result['selected_selector_count'], 1)
            self.assertTrue(result['runtime_metrics']['continuation_required'])

    def test_scope_review_policy_section_is_complete_without_other_sections(self):
        result = retrieve_sources(ROOT, [{'path': 'shared/policies/task-workflow.md',
                                         'heading': 'Scope review', 'reason': 'scope'}])
        self.assertTrue(result['mandatory_context_complete'])
        text = render_slim(result)
        self.assertIn('report uncertain attribution for human review', text)
        self.assertNotIn('## Verification report contract', text)

    def test_stale_task_summary_matches_assembly_without_replaying_snapshots(self):
        task = {'schema': 'devflow-task-context', 'task_id': 'T001', 'work_id': 'FEAT-001',
                'status': 'RETRIEVED', 'readiness': 'REVIEW_REQUIRED', 'expected': 'a' * 64,
                'verification': {'status': 'stale', 'stale_reasons': [
                    {'path': f'{i}.py', 'reason': 'changed', 'actual': 'b' * 64} for i in range(6)]},
                'material_sources': [{'path': 'not-needed.md'}], 'blockers': ['stale evidence']}
        for value in (task, {'task_context': task, 'status': 'REVIEW_REQUIRED'}):
            text = render_slim(value)
            self.assertIn('REVIEW_REQUIRED', text)
            self.assertIn('0.py', text)
            self.assertIn('1 more stale findings', text)
            self.assertIn('task show', text)
            self.assertNotIn('details=JSON', text)
            self.assertNotIn('request JSON', text)
            self.assertEqual(text.count('stale evidence'), 1)
            self.assertEqual(text.count('a' * 64), 1)
            self.assertNotIn('b' * 64, text)
            self.assertNotIn('not-needed.md', text)

    def test_evidence_slim(self):
        row = {'id': 'C1', 'result': 'FAIL', 'source_state': 'MISSING', 'command': 'verbose command'}
        result = render_slim({'schema': 'devflow-context-evidence', 'status': 'REVIEW_REQUIRED',
                              'outcome_counts': {'FAIL': 1, 'PASS': 1}, 'task_id': 'T001', 'verification': 'failed',
                              'omitted_check_count': 0, 'checks': [
                                  {'id': 'C2', 'result': 'PASS', 'source_state': 'CURRENT_AS_CHECKED'}, row]})
        self.assertLess(result.index('C1 FAIL'), result.index('C2 PASS'))
        self.assertIn('C1 FAIL MISSING', result)
        self.assertNotIn('verbose command', result)

    def test_three_arm_comparison(self):
        data = dry_run_fixture()
        data['runs'] = data['runs'][:3]
        data['runs'][1]['approach'] = 'lightweight'
        data['runs'][2]['approach'] = 'structured'
        self.assertIn('structured', evaluate(data)['matched_groups'][0])
        data['runs'].pop()
        self.assertFalse(evaluate(data)['matched_groups'])

    def test_matched_tool_pilot(self):
        data = dry_run_fixture()
        arms = ('baseline', 'devflow', 'context_mode', 'gitnexus', 'external_review')
        data['runs'] = [dict(data['runs'][0], approach=arm, run_id=arm) for arm in arms]
        self.assertTrue(set(arms).issubset(evaluate(data)['matched_groups'][0]))
        data['runs'].pop(2)
        result = evaluate(data)
        self.assertFalse(result['matched_groups'])
        self.assertEqual(result['unmatched_groups'][0]['context_mode_trials'], 0)
