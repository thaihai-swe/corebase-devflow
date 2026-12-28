import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from skill_reports import REQUIRED_SKILLS, compare


class ReportTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.before, self.after = (Path(tmp.name) / name for name in ('before', 'after'))
        for folder in (self.before, self.after):
            for name in REQUIRED_SKILLS:
                (folder / name).mkdir(parents=True)
                report = {'target_path': f'skills/{name}', 'version': '1.5.0', 'overall_passed': True, 'overall_status': 'passed',
                          'quality_summary': [{'skill_name': name, 'overall_score': 95}],
                          'quality_config': {'min_score': 70, 'digest': 'quality'}, 'policy': {'digest': 'policy'},
                          'workflow': {'tier': 1, 'stages': {'llm': {'status': 'skipped'}}},
                          'severity_counts': dict(critical=0, high=0, medium=0, low=1),
                          'incomplete_scans': [], 'total_skipped': 0, 'total_validators': 1,
                          'results': [{'validator': 'QUALITY', 'status': 'passed', 'passed': True, 'skipped': False}]}
                self.path = folder / name / 'skillevaluator-tier1.json'
                self.path.write_text(json.dumps(report))

    def test_static_regressions_require_review(self):
        self.assertEqual(compare(self.after, self.before)['status'], 'PASS')
        report = json.loads(self.path.read_text())
        report['quality_summary'][0]['overall_score'] = 90
        self.path.write_text(json.dumps(report))
        self.assertEqual(compare(self.after, self.before)['status'], 'REVIEW_REQUIRED')
        report['quality_summary'][0]['overall_score'] = 100
        report['severity_counts']['medium'] = 1
        self.path.write_text(json.dumps(report))
        result = compare(self.after, self.before)
        self.assertEqual(result['status'], 'REVIEW_REQUIRED')
        self.assertEqual(result['behavioral_effect'], 'NOT_MEASURED')

    def test_reject_incomplete_and_incompatible_reports(self):
        original = json.loads(self.path.read_text())
        for changes in ({'version': 'other'}, {'incomplete_scans': ['security']}, {'total_skipped': 1},
                        {'quality_summary': [{'skill_name': 'wrong', 'overall_score': 99}]}):
            self.path.write_text(json.dumps(dict(original, **changes)))
            with self.assertRaises(ValueError):
                compare(self.after, self.before)
        self.path.unlink()
        with self.assertRaises(ValueError):
            compare(self.after, self.before)
