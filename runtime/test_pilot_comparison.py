"""Offline comparison regression tests."""
import json
import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from evaluate_pilot import evaluate


def run(approach, **obs):
    return dict(scenario='small-bug', baseline_revision='abc123', environment='py3.9-linux',
                host_model='model-pinned', approach=approach, observations=obs)


class PilotComparisonTests(unittest.TestCase):
    def test_matched_actual_metrics_and_missing_values(self):
        result = evaluate({'schema':'devflow-pilot-observations-v1','runs':[
            run('baseline',input_tokens=120,elapsed_ms=900,acceptance_total=2,acceptance_passed=2),
            run('devflow',input_tokens=90,elapsed_ms='NOT_MEASURED',acceptance_total=2,acceptance_passed=2)]})
        metrics = result['matched_groups'][0]['metrics']
        self.assertEqual(metrics['input_tokens']['difference_devflow_minus_baseline'],-30)
        self.assertEqual(metrics['elapsed_ms']['difference_devflow_minus_baseline'],'NOT_MEASURED')
        self.assertEqual(result['causal_effect'],'NOT_ESTABLISHED')
    def test_unmatched_does_not_invent_comparison(self):
        result = evaluate({'schema':'devflow-pilot-observations-v1','runs':[run('baseline',input_tokens=100)]})
        self.assertEqual(len(result['matched_groups']),0)
        self.assertEqual(len(result['unmatched_groups']),1)
    def test_invalid_counters_rejected(self):
        for obs in ({'input_tokens':-1},{'input_tokens':True},{'cached_input_tokens':4,'input_tokens':3},
                    {'acceptance_passed':3,'acceptance_total':2},{'cost_usd':float('nan')}):
            with self.subTest(obs=obs),self.assertRaises(ValueError):
                evaluate({'schema':'devflow-pilot-observations-v1','runs':[run('baseline',**obs)]})
