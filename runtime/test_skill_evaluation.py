"""Maintainer evaluation regression checks."""
import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from skill_evaluation import inventory, fixture

class SkillEvaluationTests(unittest.TestCase):
    def test_inventory(self):
        result = inventory(ROOT)
        self.assertEqual(len(result['skills']), 16)
        self.assertEqual(result['actual_host_loading'], 'NOT_MEASURED')
        self.assertTrue(all(x['roles']['required'] and x['outputs'] for x in result['skills']))
    def test_scripted_feature(self):
        result = fixture(ROOT)
        self.assertEqual(result['required_acceptance_fragments'], 2)
        self.assertLess(result['selected_text_bytes'], result['full_source_bytes'])
        self.assertNotEqual(result['before_exit_code'], 0)
        self.assertEqual(result['after_exit_code'], 0)
        self.assertEqual(result['host_tokens'], 'NOT_MEASURED')
