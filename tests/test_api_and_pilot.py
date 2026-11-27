"""Public Python library API (devflow_runtime.api), opt-in telemetry, and pilot evaluator v2 tests."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'runtime'))

from devflow_runtime import api  # noqa: E402


class ApiAndPilotTests(unittest.TestCase):
    def test_public_library_api_surface(self):
        self.assertEqual(api.__version__, '2.0.0')
        routed = api.route_workflow('standard', ['security'])
        self.assertEqual(routed['recommended'], 'high-risk')
        self.assertEqual(api.check_package(ROOT), [])
        with tempfile.TemporaryDirectory() as tmp:
            created = api.init_work(tmp, 'FEAT', 'api-smoke')
            self.assertEqual(created['work_id'], 'FEAT-001')
            chk = api.run_check(tmp, 'FEAT-001')
            self.assertEqual(chk['schema'], 'devflow-check-v2')

    def test_pilot_evaluator_v2_metrics_and_v1_rejection(self):
        dry = subprocess.run([sys.executable, str(ROOT / 'tools/evaluate_pilot.py'), '--dry-run'],
                             capture_output=True, text=True, check=False)
        self.assertEqual(dry.returncode, 0, dry.stderr)
        report = json.loads(dry.stdout)
        self.assertEqual(report['schema'], 'devflow-pilot-comparison-v2')
        first_group = report['matched_groups'][0]
        for metric in ('turns_per_task_median', 'cache_write_overhead_ratio_median', 'output_to_input_cost_share'):
            self.assertIn(metric, first_group['devflow'])

        with tempfile.TemporaryDirectory() as tmp:
            legacy_v1 = Path(tmp) / 'v1.json'
            legacy_v1.write_text(json.dumps({'schema': 'devflow-pilot-observations-v1', 'runs': []}), encoding='utf-8')
            bad = subprocess.run([sys.executable, str(ROOT / 'tools/evaluate_pilot.py'), '--input', str(legacy_v1)],
                                 capture_output=True, text=True, check=False)
            self.assertNotEqual(bad.returncode, 0)

    def test_opt_in_telemetry_logging(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, PYTHONPATH=str(ROOT / 'runtime'), DEVFLOW_TELEMETRY='1')
            run = subprocess.run(
                [sys.executable, '-m', 'devflow_runtime.workflow.cli', 'route', '--project', tmp, '--profile', 'quick'],
                env=env, capture_output=True, text=True, check=False,
            )
            self.assertEqual(run.returncode, 0, run.stderr)
            log_file = Path(tmp) / '.corebase-devflow/cache/cli-telemetry.jsonl'
            self.assertTrue(log_file.is_file())
            entry = json.loads(log_file.read_text(encoding='utf-8').splitlines()[0])
            self.assertEqual(entry['command'], 'workflow route')
            self.assertEqual(entry['exit_code'], 0)


if __name__ == '__main__':
    unittest.main()
