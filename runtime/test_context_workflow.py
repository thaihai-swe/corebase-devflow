"""Offline regression checks for scoped context retrieval and engineering handoffs.

Runs with Python standard library; fixtures are isolated temporary project files.
Does not execute AI hosts or constitute an end-to-end live engineering pilot.
"""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

RUNTIME = Path(__file__).resolve().parent
sys.path.insert(0, str(RUNTIME / 'context_harness'))
sys.path.insert(0, str(RUNTIME / 'validators'))
sys.path.insert(0, str(RUNTIME))
from cli import plan, retrieve_sources, resume
from context_index import index_sources
from validate_artifacts import check as check_artifacts
from check_contracts import load_contract

KIT = RUNTIME.parent

class ContextAndWorkflowRegression(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.project = Path(self.tmp.name)
        (self.project / 'artifacts/FEAT-001-example').mkdir(parents=True)
        self.req = 'artifacts/FEAT-001-example/requirements.md'
        (self.project / self.req).write_text('# Requirements\n\n## AC-001\nAccount owner sees matching entries.\n', encoding='utf8')
        (self.project / 'example.py').write_text('def filter_entries(items):\n    return [item for item in items if item]\n', encoding='utf8')

    def request(self, **overrides):
        data = {'objective': 'Design bounded transaction filtering',
                'bindings': {'work_requirements': {'paths': [self.req]},
                             'acceptance_criteria': {'paths': [self.req]},
                             'architecture_constraints': {'applicable': False, 'reason': 'No system-level constraints for isolated fixture'},
                             'existing_code_and_tests': {'applicable': False, 'reason': 'Greenfield isolated fixture'}}}
        data.update(overrides)
        return data

    def test_required_and_declared_context_resolves(self):
        result = plan(KIT, self.project, 'devflow-engineering-design', 'FEAT-001', self.request())
        self.assertEqual(result['context_assurance']['coverage_status'], 'READY_AS_DECLARED')
        self.assertEqual(result['status'], 'STRUCTURALLY_READY')
        self.assertEqual(result['semantic_sufficiency'], 'NOT_EVALUATED')
        self.assertIs(result['next_skill_auto_invoked'], False)

    def test_heading_retrieval_exact_section(self):
        (self.project / self.req).write_text('# Requirements\n## AC-001\nFirst behavior\n## AC-002\nSecond behavior\n', encoding='utf8')
        result = retrieve_sources(self.project, [{'path':self.req,'heading':'AC-002','reason':'exact heading'}])
        item = result['sources'][0]
        self.assertIn('Second behavior', str(item['excerpt']))
        self.assertNotIn('First behavior', str(item['excerpt']))

    def test_heading_ambiguity_is_not_guessed(self):
        (self.project / self.req).write_text('# Requirements\n## AC-001\nFirst\n## AC-001\nSecond\n',encoding='utf8')
        result = retrieve_sources(self.project, [{'path':self.req,'heading':'AC-001','reason':'duplicate'}])
        self.assertEqual(result['sources'][0]['status'], 'AMBIGUOUS')
        self.assertFalse(result['mandatory_context_complete'])

    def test_context_budget_fails_closed(self):
        (self.project / self.req).write_text('# Requirements\n' + ('a' * 250 + '\n') * 8,encoding='utf8')
        result = retrieve_sources(self.project, [{'path':self.req,'reason':'limited input'}],
                                  {'max_context_bytes':1024})
        self.assertEqual(result['status'], 'PARTIAL')
        self.assertFalse(result['mandatory_context_complete'])
        self.assertEqual(result['continuation']['selector_offset'],0)

    def test_index_reuses_unchanged_digest_and_refreshes_changed_source(self):
        first = index_sources(self.project,[self.req, 'example.py'], True)
        self.assertEqual(first['reused_cached_parses'], 0)
        second = index_sources(self.project,[self.req, 'example.py'])
        self.assertEqual(second['reused_cached_parses'], 2)
        (self.project / self.req).write_text('# New title\n## NEW-001\nChanged\n', encoding='utf8')
        updated = index_sources(self.project,[self.req,'example.py'])
        self.assertEqual(updated['reused_cached_parses'],1)
        self.assertEqual(updated['sources'][0]['items'][0]['name'],'New title')

    def test_index_rejects_protected_paths(self):
        with self.assertRaises(ValueError):
            index_sources(self.project,['../bad.py'])

    def test_missing_required_source_blocks(self):
        request = self.request()
        request['bindings'].pop('work_requirements')
        result = plan(KIT, self.project, 'devflow-engineering-design', 'FEAT-001', request)
        self.assertEqual(result['status'], 'REVIEW_REQUIRED')
        self.assertEqual(result['context_assurance']['coverage_status'], 'BLOCKED')

    def test_unresolved_conditional_source_blocks(self):
        request = self.request()
        request['bindings'].pop('existing_code_and_tests')
        result = plan(KIT, self.project, 'devflow-engineering-design', 'FEAT-001', request)
        self.assertEqual(result['status'], 'REVIEW_REQUIRED')
        self.assertTrue(any('conditional applicability unresolved' in s for s in result['context_assurance']['blocking_questions']))

    def test_starter_source_blocks(self):
        (self.project / self.req).write_text('# Requirements\n**Status:** NOT_STARTED\n\nUNKNOWN\n', encoding='utf8')
        result = plan(KIT, self.project, 'devflow-engineering-design', 'FEAT-001', self.request())
        self.assertEqual(result['status'], 'REVIEW_REQUIRED')

    def test_changed_digest_is_stale(self):
        old = 'sha256:' + hashlib.sha256((self.project / self.req).read_bytes()).hexdigest()
        (self.project / self.req).write_text('# Requirements\n## AC-001\nNew behavior\n', encoding='utf8')
        result = retrieve_sources(self.project, [{'path':self.req,'reason':'recheck requirements','expected_digest':old}])
        self.assertEqual(result['status'], 'REVIEW_REQUIRED')
        self.assertEqual(result['sources'][0]['status'], 'STALE')
        self.assertEqual(result['sources'][0]['source_state'], 'CHANGED')

    def test_project_escape_rejected(self):
        with self.assertRaises(ValueError):
            retrieve_sources(self.project, [{'path':'../secret.md','reason':'unsafe'}])

    def test_unbound_retrieval_rejected(self):
        request = self.request(retrievals=[{'role':'work_requirements','path':'example.py','reason':'unbound'}])
        with self.assertRaises(ValueError):
            plan(KIT, self.project, 'devflow-engineering-design', 'FEAT-001', request)

    def test_source_excerpt_returns_provenance(self):
        result = retrieve_sources(self.project, [{'path':self.req, 'reason':'review acceptance'}])
        self.assertEqual(result['status'], 'RETRIEVED')
        self.assertTrue(result['sources'][0].get('sha256'))

    def test_source_missing_not_success(self):
        result = retrieve_sources(self.project, [{'path':'missing.md','reason':'required design input'}])
        self.assertNotEqual(result['status'], 'RETRIEVED')
        self.assertEqual(result['sources'][0]['status'], 'MISSING')

    def test_workflow_missing_stage_is_not_inferred_complete(self):
        findings = check_artifacts(self.project, 'FEAT-001')
        self.assertTrue(any('Missing stage artifact' in v['message'] for v in findings))

    def test_workflow_uncovered_ac_detected(self):
        work = self.project / 'artifacts/FEAT-001-example'
        (work / 'requirements.md').write_text('# FEAT-001 Requirements\n\n## Work identity and scope\nScoped feature\n\n## Behavioral specification\nAC-001 verifies filtering\nAC-002 verifies access denial\n', encoding='utf8')
        (work / 'test-specification.md').write_text('# Tests\n| Test ID | AC ID | Result |\n| --- | --- | --- |\n| TEST-001 | AC-001 | Expected output |\n', encoding='utf8')
        findings = check_artifacts(self.project, 'FEAT-001')
        self.assertTrue(any('AC-002' in v['message'] for v in findings))

    def test_pass_without_evidence_is_error(self):
        work = self.project / 'artifacts/FEAT-001-example'
        (work / 'requirements.md').write_text('# FEAT-001 Requirements\n\n## Work identity and scope\nScope\n\n## Behavioral specification\nAC-001 assertion\n', encoding='utf8')
        (work / 'test-specification.md').write_text('# Tests\n| Test ID | AC ID | Result |\n| --- | --- | --- |\n| TEST-001 | AC-001 | expected |\n', encoding='utf8')
        (work / 'verification-report.md').write_text('# Verification\n| TEST-001 | AC-001 | PASS | pytest | UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN | missing.log |\n', encoding='utf8')
        findings = check_artifacts(self.project, 'FEAT-001')
        self.assertTrue(any(v['level']=='ERROR' and 'claims PASSED without' in v['message'] for v in findings))

    def test_pass_with_nonexistent_evidence_is_error(self):
        work = self.project / 'artifacts/FEAT-001-example'
        (work / 'requirements.md').write_text('# FEAT-001 Requirements\n\n## Work identity and scope\nScope\n\n## Behavioral specification\nAC-001 assertion\n', encoding='utf8')
        (work / 'test-specification.md').write_text('# Tests\n| TEST-001 | AC-001 | expected |\n', encoding='utf8')
        (work / 'verification-report.md').write_text('# Verification\n| TEST-001 | AC-001 | PASS | pytest | 0 | 2026-11-20T10:00:00Z | isolated | abcdef123 | missing.log |\n', encoding='utf8')
        findings = check_artifacts(self.project, 'FEAT-001')
        self.assertTrue(any(v['level']=='ERROR' and 'evidence file is missing' in v['message'] for v in findings))

    def test_six_stage_manual_workflow_handoffs(self):
        stages = ['devflow-engineering-specify', 'devflow-engineering-design',
                  'devflow-engineering-tests', 'devflow-development-tasks',
                  'devflow-development-implement', 'devflow-quality-verify']
        for current, next_skill in zip(stages, stages[1:]):
            contract = load_contract(KIT, current)
            self.assertIn(next_skill, contract['handoff']['suggested_next'])
            self.assertFalse(contract['handoff']['auto_invoke'])
            self.assertEqual(contract['invocation']['mode'], 'manual')
            self.assertFalse(contract['invocation']['auto_next'])
        for stage in stages:
            self.assertTrue(load_contract(KIT, stage)['outputs'])

    def test_six_stage_templates_exist(self):
        stages = ['devflow-engineering-specify', 'devflow-engineering-design',
                  'devflow-engineering-tests', 'devflow-development-tasks',
                  'devflow-development-implement', 'devflow-quality-verify']
        for stage in stages:
            directory = KIT / 'skills' / stage
            self.assertTrue((directory / 'SKILL.md').is_file())
            self.assertTrue((directory / 'references/procedure.md').is_file())
            self.assertTrue(any((directory / 'templates').iterdir()))

    def test_no_undeclared_role(self):
        request = self.request()
        request['bindings']['made_up_role']={'paths':[self.req]}
        with self.assertRaises(ValueError):
            plan(KIT, self.project, 'devflow-engineering-design', 'FEAT-001', request)



class WorkflowPreflightRegression(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.project = Path(self.tmp.name)
        self.work = self.project / 'artifacts' / 'FEAT-001-example'
        self.work.mkdir(parents=True)
        (self.work / 'requirements.md').write_text(
            '# FEAT-001 Requirements\n\n## Work identity and scope\nBounded change\n\n'
            '## Behavioral specification\nAC-001 must hold\n', encoding='utf-8')
        (self.project / 'src.py').write_text('value = 1\n', encoding='utf-8')

    def test_preflight_never_claims_test_or_approval(self):
        from workflow import preflight
        result = preflight(self.project, 'FEAT-001', 'quick')
        self.assertFalse(result['tests_executed'])
        self.assertEqual(result['approval'], 'NOT_EVALUATED')
        self.assertFalse(result['state_mutated'])
        self.assertFalse(result['next_skill_auto_invoked'])
        self.assertIn('artifact_findings', result)

    def test_preflight_changed_and_missing_sources(self):
        from workflow import preflight
        stale = 'sha256:' + '0' * 64
        result = preflight(self.project, 'FEAT-001', expected_sources={
            'src.py': stale, 'missing.md': stale})
        self.assertEqual(result['status'], 'REVIEW_REQUIRED')
        states = {s['path']: s['state'] for s in result['source_checks']}
        self.assertEqual(states, {'missing.md': 'MISSING', 'src.py': 'CHANGED'})

    def test_preflight_rejects_unsafe_path(self):
        from workflow import preflight
        with self.assertRaises(ValueError):
            preflight(self.project, 'FEAT-001', expected_sources={'../escaped': 'sha256:' + '0'*64})

    def test_high_risk_never_auto_approves(self):
        from workflow import preflight
        result = preflight(self.project, 'FEAT-001', mode='high-risk')
        self.assertEqual(result['status'], 'REVIEW_REQUIRED')
        self.assertTrue(any('human/security approvals' in msg for msg in result['blockers']))

    def test_change_impact_preserves_missing_plan_uncertainty(self):
        from workflow import preflight
        result = preflight(self.project, 'FEAT-001', mode='quick', changed_files=['src.py'])
        self.assertEqual(result['status'], 'REVIEW_REQUIRED')
        self.assertTrue(result['impact']['unknown_boundaries'])
        self.assertFalse(result['impact']['state_mutated'])


# Cross-skill reuse tests are in a dedicated class to keep the original fixtures stable.
class CrossSkillReuseRegression(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.project = Path(self.tmp.name)
        folder = self.project / 'artifacts' / 'FEAT-001'
        folder.mkdir(parents=True)
        self.req = 'artifacts/FEAT-001/requirements.md'
        (self.project / self.req).write_text('# Requirements\n\n## AC-001\nOnly account owner may filter.\n', encoding='utf8')
        self.digest = 'sha256:' + hashlib.sha256((self.project / self.req).read_bytes()).hexdigest()

    def payload(self, digest=None):
        return {'handoff': {'work_id': 'FEAT-001', 'producing_skill': 'devflow-engineering-specify',
                            'source_refs': [
                              {'path': self.req, 'role': 'work_requirements', 'digest': digest or self.digest},
                              {'path': self.req, 'role': 'acceptance_criteria', 'digest': digest or self.digest}]},
                'bindings': {'architecture_constraints': {'applicable': False, 'reason':'Isolated fixture'},
                             'existing_code_and_tests': {'applicable': False, 'reason':'No prior code'}}}

    def run_reuse(self, request):
        from context_reuse import reuse_plan
        return reuse_plan(KIT, self.project, 'devflow-engineering-design', 'FEAT-001', request)

    def test_unchanged_sources_reuse_without_reloading(self):
        result = self.run_reuse(self.payload())
        self.assertEqual(result['status'], 'STRUCTURALLY_READY')
        self.assertEqual(result['reuse_reference_count'], 2)
        self.assertEqual(result['retrieval_selectors'], [])
        self.assertEqual(result['semantic_sufficiency'], 'NOT_EVALUATED')

    def test_specific_details_require_inspection(self):
        request = self.payload()
        request['detail_roles'] = ['acceptance_criteria']
        request['bindings']['acceptance_criteria'] = {'heading': 'AC-001'}
        result = self.run_reuse(request)
        self.assertEqual(result['retrieval_selectors'][0]['heading'], 'AC-001')
        self.assertEqual(result['reuse_reference_count'], 1)

    def test_changed_sources_are_never_reused(self):
        (self.project / self.req).write_text('# Changed requirements\n', encoding='utf8')
        result = self.run_reuse(self.payload())
        self.assertEqual(result['status'], 'REVIEW_REQUIRED')
        self.assertTrue(all(d['decision'] == 'REFRESH' for d in result['decisions'][:2]))

    def test_missing_source_is_blocked(self):
        (self.project / self.req).unlink()
        result = self.run_reuse(self.payload())
        self.assertEqual(result['status'], 'REVIEW_REQUIRED')
        self.assertTrue(any(d['decision'] == 'BLOCK' for d in result['decisions']))

    def test_no_handoff_requires_explicit_binding(self):
        result = self.run_reuse({'bindings': self.payload()['bindings']})
        self.assertEqual(result['status'], 'REVIEW_REQUIRED')
        self.assertTrue(any('work_requirements' in s for s in result['blockers']))

    def test_unknown_digest_never_counts_as_reuse(self):
        request = self.payload()
        for item in request['handoff']['source_refs']:
            item['digest'] = 'UNKNOWN'
        result = self.run_reuse(request)
        self.assertEqual(result['reuse_reference_count'], 0)
        self.assertEqual(len(result['retrieval_selectors']), 2)

    def test_source_escape_rejected(self):
        request = self.payload()
        request['handoff']['source_refs'][0]['path'] = '../outside.md'
        with self.assertRaises(ValueError):
            self.run_reuse(request)

    def test_cross_work_handoff_rejected(self):
        request = self.payload()
        request['handoff']['work_id'] = 'FEAT-002'
        with self.assertRaises(ValueError):
            self.run_reuse(request)

    def test_conflicted_prior_source_blocks(self):
        request = self.payload()
        request['handoff']['source_refs'][0]['observed_state'] = 'CONFLICTED'
        result = self.run_reuse(request)
        self.assertEqual(result['status'], 'REVIEW_REQUIRED')
        self.assertEqual(result['decisions'][0]['decision'], 'BLOCK')

    def test_explicit_current_source_without_previous_receipt(self):
        request = {'bindings': {'work_requirements': {'paths':[self.req]},
                'acceptance_criteria': {'paths':[self.req]},
                'architecture_constraints': {'applicable': False},
                'existing_code_and_tests': {'applicable': False}}}
        result = self.run_reuse(request)
        self.assertEqual(result['status'], 'STRUCTURALLY_READY')
        self.assertEqual(result['reuse_reference_count'], 0)
        self.assertEqual(len(result['retrieval_selectors']), 2)

if __name__ == "__main__":
    unittest.main(verbosity=2)
