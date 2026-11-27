"""Contracts, parity, zero-legacy verification, behavioral evals, and offline quality assessment tests."""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'runtime'))

from devflow_runtime.validators.contracts import (  # noqa: E402
    REQUIRED_SKILLS,
    check_cli_doc_parity,
    check_handoff_graph,
    check_install_parity,
    check_package,
    load_contract,
)


class ContractsAndEvalsTests(unittest.TestCase):
    def test_package_contracts_and_parity_pass(self):
        self.assertEqual(check_package(ROOT), [])
        self.assertEqual(check_install_parity(ROOT), [])
        self.assertEqual(check_cli_doc_parity(ROOT), [])
        contracts = {s: load_contract(ROOT, s) for s in sorted(REQUIRED_SKILLS)}
        self.assertEqual(check_handoff_graph(contracts), [])

    def test_zero_legacy_remnants_exist(self):
        forbidden = [
            'uv.lock',
            'tools/_runtime_entry.py',
            'tools/check_contracts.py',
            'tools/context_harness.py',
            'tools/context_sources.py',
            'tools/context_tasks.py',
            'tools/engineering_assurance.py',
            'tools/providers.py',
            'tools/validate_artifacts.py',
            'runtime/common.py',
            'runtime/workflow.py',
            'runtime/tasks',
            'runtime/context_harness',
            'skills/devflow-development-tasks/templates/implementation-tasks.yaml',
            'docs/user-guide/migration-to-milestone-features.md',
        ]
        for rel in forbidden:
            self.assertFalse((ROOT / rel).exists(), f'Legacy remnant still present: {rel}')
        self.assertEqual(list((ROOT / 'skills').glob('*/references/quality-checklist.md')), [])
        self.assertEqual(list((ROOT / 'runtime').glob('test_*.py')), [])

    def test_all_16_behavioral_eval_specs_valid(self):
        eval_dir = ROOT / 'evals' / 'skills'
        self.assertTrue(eval_dir.is_dir())
        actual = {p.stem for p in eval_dir.glob('*.json')}
        self.assertEqual(actual, REQUIRED_SKILLS)
        for skill in sorted(REQUIRED_SKILLS):
            data = json.loads((eval_dir / f'{skill}.json').read_text(encoding='utf-8'))
            contract = load_contract(ROOT, skill)
            self.assertEqual(data['schema'], 'devflow-skill-eval-v1')
            self.assertEqual(data['skill'], skill)
            self.assertEqual(data['tool_profile'], contract['tool_profile'])
            self.assertGreaterEqual(len(data['golden_scenarios']), 1)
            self.assertGreaterEqual(len(data['negative_scenarios']), 1)

    def test_assess_quality_cli_modes(self):
        for args in (
            [],
            ['--skill-inventory'],
            ['--prompt-layout', 'devflow-engineering-design'],
            ['--benchmark-transport', '--repeats', '2'],
        ):
            run = subprocess.run([sys.executable, str(ROOT / 'tools/assess_quality.py'), *args],
                                 capture_output=True, text=True, check=False)
            self.assertEqual(run.returncode, 0, run.stderr or run.stdout)
            payload = json.loads(run.stdout)
            if not args:
                self.assertEqual(payload['structural_status'], 'PASS')
                self.assertEqual(payload['findings'], [])
            if '--benchmark-transport' in args:
                self.assertTrue(payload['equivalent_selected_content'])
                self.assertLess(payload['strategies']['batch_slim_short']['median_stdout_bytes'],
                                payload['strategies']['batch_default']['median_stdout_bytes'])


if __name__ == '__main__':
    unittest.main()
