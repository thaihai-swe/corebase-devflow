"""Independent specification and delivery trial scoring."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from evaluate_pilot import TRIAL_SCHEMA, evaluate
import spec_study as study


class SpecStudyTests(unittest.TestCase):
    def fixture(self):
        data = study.worksheet(TRIAL_SCHEMA, ('devflow', 'spec_kit'), 1)
        data['observation_source'] = 'synthetic'
        for index, row in enumerate(data['runs']):
            row.update(project='p' + str(index // 4), baseline_revision='a', rubric_digest='sha256:' + '0' * 64,
                       task_id=row['scenario'], method_revision='pinned', environment='local', host_model='fake',
                       cache_condition='cold', attempt_count=1, status='COMPLETE', review_outcome='ACCEPTED')
            row['observations'].update(acceptance_total=2, acceptance_passed=2, cost_usd=2)
            row['audit'].update(dict.fromkeys(study.COUNTS, 0))
            row['audit'].update(dict.fromkeys(study.SPEC + study.DELIVERY, 'PASS'))
            row['audit'].update(predictions_correct=2, predictions_total=2, spec_evidence='s', delivery_evidence='d')
        return data

    def test_blank_is_not_evidence(self):
        data = study.worksheet(TRIAL_SCHEMA, ('devflow', 'spec_kit'))
        self.assertEqual(len(data['runs']), 30)
        self.assertEqual(len({r['pair_id'] for r in data['runs']}), 15)
        with self.assertRaises(ValueError):
            evaluate(data)

    def test_gates_independent_and_cost_includes_failures(self):
        data = self.fixture()
        rows = [r for r in data['runs'] if r['approach'] == 'devflow']
        rows[0]['audit']['predictions_correct'] = 1
        rows[1].update(status='INCOMPLETE', review_outcome='NOT_REVIEWED')
        rows[2]['attempt_count'] = 2
        rows[3]['audit'].update(seeded_detected=3, seeded_total=4)
        report = evaluate(data)
        self.assertEqual(report['matched_pairs'], 5)
        summary = report['all_trials']['devflow']
        self.assertEqual(summary['first_review_spec_acceptance_rate'], .8)
        self.assertEqual(summary['first_pass_acceptance_rate'], .6)
        self.assertEqual(summary['prediction_accuracy'], .9)
        self.assertEqual(summary['cost_usd_per_accepted_task'], 2.5)
        self.assertEqual(summary['recovery_rate'], 'NOT_MEASURED')
        self.assertEqual(summary['defect_detection_rate'], .75)
        effect = report['first_minus_second']['first_review_spec']
        self.assertAlmostEqual(effect['project_mean_difference'], -1 / 6)
        self.assertEqual(effect['projects'], 3)
        self.assertEqual(effect['exploratory_project_bootstrap_95'], [-.5, 0])

    def test_unmatched_not_pooled(self):
        data = self.fixture()
        data['runs'][0]['host_model'] = 'other'
        result = evaluate(data)
        self.assertEqual(result['comparison_status'], 'UNMATCHED')
        self.assertNotIn('first_minus_second', result)
        self.assertEqual(len(result['unmatched_groups']), 2)

    def test_invalid_trials(self):
        for field, value in [('integrity_violations', 1), ('spec_mismatches', 1), ('escaped_defects', None),
                             ('conformance', 'FAIL'), ('predictions_correct', 3), ('spec_evidence', ''),
                             ('recoveries', True), ('seeded_total', -1)]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                data = self.fixture()
                data['runs'][0]['audit'][field] = value
                evaluate(data)
        data = self.fixture()
        data['runs'].append(dict(data['runs'][0], run_id='duplicate'))
        with self.assertRaisesRegex(ValueError, 'Duplicate method'):
            evaluate(data)

    def test_kit_revision_comparison(self):
        data = self.fixture()
        data['paired_methods'] = ['devflow_previous', 'devflow']
        for row in data['runs']:
            if row['approach'] == 'spec_kit':
                row.update(approach='devflow_previous', method_revision='prior')
        report = evaluate(data)
        self.assertEqual(report['matched_pairs'], 5)
        self.assertEqual(report['method_revisions'], {'devflow_previous': 'prior', 'devflow': 'pinned'})

    def test_depth_and_revision_matching(self):
        data = self.fixture()
        data['paired_methods'] = ['lightweight', 'structured']
        for row in data['runs']:
            row['approach'] = 'lightweight' if row['approach'] == 'devflow' else 'structured'
        self.assertEqual(evaluate(data)['matched_pairs'], 5)
        data['runs'][0]['method_revision'] = 'changed'
        with self.assertRaisesRegex(ValueError, 'revision'):
            evaluate(data)

    def test_diagnostic_limits_and_integrity(self):
        data = self.fixture()
        for row in data['runs']:
            row['limits'].update(cost_usd=1, human_interventions=2)
            row['observations']['human_interventions'] = 1
        row = data['runs'][0]
        row['audit']['ambiguity'] = 'FAIL'

        def metrics():
            return evaluate(data)['all_trials'][row['approach']]

        self.assertNotIn('diagnostic_scores', metrics())
        self.assertEqual(metrics()['review_pass_rates']['ambiguity'], .8)
        row['observations']['cost_usd'] = None
        self.assertEqual(metrics()['total_cost_usd'], 'NOT_MEASURED')
        row['audit']['integrity_violations'] = 1
        with self.assertRaisesRegex(ValueError, 'Accepted delivery'):
            evaluate(data)
        row['review_outcome'] = 'REJECTED'
        self.assertEqual(metrics()['integrity_violations'], 1)
        row['limits']['cost_usd'] = 10
        with self.assertRaisesRegex(ValueError, 'frozen'):
            evaluate(data)

    def test_aidlc_pair_only(self):
        data = self.fixture()
        data['paired_methods'] = ['devflow', 'aidlc']
        for row in data['runs']:
            if row['approach'] == 'spec_kit':
                row['approach'] = 'aidlc'
        self.assertEqual(evaluate(data)['matched_pairs'], 5)
        del data['paired_methods']
        with self.assertRaisesRegex(ValueError, 'approach'):
            evaluate(data)

    def test_engineering_suite_and_summary(self):
        worksheet = study.worksheet(TRIAL_SCHEMA, ['devflow', 'aidlc'], cases=study.ENGINEERING_CASES)
        self.assertEqual(len(worksheet['runs']), 30)
        self.assertIn('correction-reuse', {r['scenario'] for r in worksheet['runs']})
        data = self.fixture()
        trial = data['runs'][0]
        trial['audit'].update(correction_repeats=1, correction_opportunities=4, spec_evidence='private/path')
        result = evaluate(data)
        self.assertEqual(result['all_trials'][trial['approach']]['correction_recurrence_rate'], .25)
        text = study.summary(result)
        self.assertIn('synthetic', text)
        self.assertNotIn('private/path', text)
        self.assertIn('Matched pairs: 5', text)
        trial['audit']['correction_repeats'] = 5
        with self.assertRaises(ValueError):
            evaluate(data)

    def test_competitive_schedule(self):
        from evaluate_pilot import competitive_sheet
        for name, size, methods, matches in [('pilot', 2, 3, 12), ('full', 1, 5, 12)]:
            with self.subTest(study=name):
                self.check_schedule(competitive_sheet(size, name), methods, matches)

    def check_schedule(self, data, methods, matches):
        self.assertEqual(len(data['runs']), (methods + 1) * matches)
        with self.assertRaises(ValueError):
            evaluate(data)
        data['observation_source'] = 'synthetic'
        for row in data['runs']:
            row.update(project='demo', baseline_revision='a', rubric_digest='sha256:' + '1'*64,
                       task_id=row['scenario'], method_revision='pinned', environment='test', host_model='fake',
                       cache_condition='cold', attempt_count=1)
            row['observations'].update(acceptance_total=1, cost_usd=1)
            row['audit'].update(context_required_found=2, context_required=4)
        report = evaluate(data)
        self.assertEqual(len(report['devflow_vs']), methods)
        result = report['devflow_vs']['baseline']['all_trials']['baseline']
        self.assertEqual(result['context_recall'], .5)
        self.assertEqual(result['cost_usd_per_accepted_task'], 'NOT_MEASURED')
        self.assertEqual(result['total_cost_usd'], 12)
        data['runs'][0]['environment'] = 'different'
        with self.assertRaisesRegex(ValueError, 'Unmatched'):
            evaluate(data)
        data['runs'].pop()
        with self.assertRaisesRegex(ValueError, 'scheduled'):
            evaluate(data)
