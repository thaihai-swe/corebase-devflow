"""Offline derived handoff and host-context reuse safeguards."""
import hashlib
import tempfile
import unittest
from pathlib import Path
import sys
RUNTIME = Path(__file__).resolve().parent
sys.path[:0] = [str(RUNTIME / 'context_harness'), str(RUNTIME / 'validators'), str(RUNTIME)]
from context_handoff_auto import create_handoff, auto_reuse
KIT = RUNTIME.parent

class AutoHandoffTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.project = Path(self.temp.name)
        self.work = self.project / 'artifacts' / 'FEAT-001-example'
        self.work.mkdir(parents=True)
        self.req = self.work / 'requirements.md'
        self.req.write_text('# Requirements\n\n## AC-001\nFilter visible entries\n', encoding='utf-8')

    def test_prepare_without_handwritten_json(self):
        r = create_handoff(KIT, self.project, 'devflow-engineering-specify', 'FEAT-001')
        self.assertEqual(len(r['artifact_refs']), 1)
        self.assertEqual(r['approval'], 'NOT_INFERRED')
        self.assertTrue((self.project / '.corebase-devflow/cache/handoffs/FEAT-001/devflow-engineering-specify.json').exists())

    def test_auto_reuse_and_conditional_blocker(self):
        create_handoff(KIT, self.project, 'devflow-engineering-specify', 'FEAT-001')
        r = auto_reuse(KIT, self.project, 'FEAT-001', 'devflow-engineering-design', 'devflow-engineering-specify')
        self.assertEqual(r['status'], 'REVIEW_REQUIRED')
        d = {x['role']: x['decision'] for x in r['decisions']}
        self.assertEqual(d['work_requirements'], 'REUSE_REFERENCE')
        self.assertEqual(d['acceptance_criteria'], 'REUSE_REFERENCE')
        self.assertEqual(d['architecture_constraints'], 'BLOCK')

    def test_explicit_applicability_resolves(self):
        create_handoff(KIT, self.project, 'devflow-engineering-specify', 'FEAT-001')
        r = auto_reuse(KIT, self.project, 'FEAT-001', 'devflow-engineering-design', 'devflow-engineering-specify',
                       ['architecture_constraints','existing_code_and_tests'])
        self.assertEqual(r['status'], 'STRUCTURALLY_READY')

    def test_source_changed_requires_reassessment(self):
        create_handoff(KIT, self.project, 'devflow-engineering-specify', 'FEAT-001')
        self.req.write_text('# Requirements\n\n## AC-001\nChanged\n', encoding='utf-8')
        r = auto_reuse(KIT, self.project, 'FEAT-001', 'devflow-engineering-design', 'devflow-engineering-specify',
                       ['architecture_constraints','existing_code_and_tests'])
        self.assertEqual(r['status'], 'REVIEW_REQUIRED')
        self.assertTrue(any(x['decision']=='REFRESH' for x in r['decisions']))

    def test_host_claim_does_not_prove_memory(self):
        create_handoff(KIT, self.project, 'devflow-engineering-specify', 'FEAT-001')
        r = auto_reuse(KIT, self.project, 'FEAT-001', 'devflow-engineering-design', 'devflow-engineering-specify',
                       ['architecture_constraints','existing_code_and_tests'], host_context=True)
        self.assertFalse(r['conversation_reuse']['verified_model_context'])
        self.assertFalse(r['conversation_reuse']['may_suppress_required_retrieval'])

    def test_missing_receipt_is_explicit_failure(self):
        with self.assertRaises(ValueError):
            auto_reuse(KIT, self.project, 'FEAT-001', 'devflow-engineering-design', 'devflow-engineering-specify')

    def test_cannot_bind_unowned_output(self):
        (self.work / 'technical-design.md').write_text('design')
        with self.assertRaises(ValueError):
            create_handoff(KIT, self.project, 'devflow-engineering-specify', 'FEAT-001',
                           ['artifacts/FEAT-001-example/technical-design.md'])

    def test_receipt_cannot_override_sensitive_path(self):
        create_handoff(KIT, self.project, 'devflow-engineering-specify', 'FEAT-001')
        with self.assertRaises(ValueError):
            auto_reuse(KIT, self.project, 'FEAT-001', 'devflow-engineering-design', 'devflow-engineering-specify',
                       source_bindings=['architecture_constraints=../private.md'])

class PromptLayoutTests(unittest.TestCase):
    def test_only_current_skill_and_dynamic_task(self):
        from context_handoff_auto import prompt_layout
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p/'AGENTS.md').write_text('# Project rules\n', encoding='utf-8')
            r = prompt_layout(KIT, p, 'devflow-engineering-design', 'FEAT-001')
            self.assertFalse(r['reuse_previous_skill_instructions'])
            self.assertEqual(r['cache_hit'], 'NOT_OBSERVABLE')
            refs = r['ordered_layers'][1]['references']
            self.assertTrue(any(x['kind']=='project_rules' for x in refs))
            self.assertFalse(any('devflow-engineering-specify' in x['path'] for x in refs))

    def test_project_prefix_stable_across_skills(self):
        from context_handoff_auto import prompt_layout
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p/'AGENTS.md').write_text('# Project rules\n', encoding='utf-8')
            a = prompt_layout(KIT, p, 'devflow-engineering-specify', 'FEAT-001')
            b = prompt_layout(KIT, p, 'devflow-engineering-design', 'FEAT-002')
            x = a['ordered_layers'][1]['prefix_segments']
            y = b['ordered_layers'][1]['prefix_segments']
            self.assertEqual(x[0], y[0])
            self.assertNotEqual(x[1], y[1])
            self.assertEqual(len(y[1]['references']), 2)
            self.assertTrue(all('devflow-engineering-design' in r['path'] for r in y[1]['references']))

    def test_shared_policy_and_budget_stable(self):
        from context_handoff_auto import prompt_layout
        with tempfile.TemporaryDirectory() as d:
            a = prompt_layout(KIT, d, 'devflow-engineering-specify', 'FEAT-001')
            b = prompt_layout(KIT, d, 'devflow-engineering-design', 'FEAT-002')
            refs = a['ordered_layers'][1]['shared_policy_references']
            self.assertEqual(refs, b['ordered_layers'][1]['shared_policy_references'])
            self.assertEqual(len(refs), 2)
            self.assertTrue(all(r['load'] == 'RELEVANT_SECTIONS_ONLY' for r in refs))
            self.assertFalse(a['context_budget']['mandatory_context_may_be_dropped'])
            self.assertEqual(a['context_budget']['host_tokens'], 'NOT_MEASURED')

    def test_prompt_layout_requires_known_skill(self):
        from context_handoff_auto import prompt_layout
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises((ValueError, OSError)):
                prompt_layout(KIT, d, 'devflow-nonexistent-skill', 'FEAT-001')

if __name__ == '__main__':
    unittest.main()
