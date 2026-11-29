"""Contracts, parity, behavioral evals, and offline quality assessment tests."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'runtime'))
sys.path.insert(0, str(ROOT / 'tools'))

import run_skill_evals  # noqa: E402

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

    def test_skill_eval_runner_dry_run_boundaries_and_add_negative(self):
        run = subprocess.run(
            [sys.executable, str(ROOT / 'tools/run_skill_evals.py'), '--mode', 'dry-run'],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(run.returncode, 0, run.stderr or run.stdout)
        report = json.loads(run.stdout)
        self.assertEqual(report['schema'], 'devflow-eval-report-v1')
        self.assertEqual(report['status'], 'PASS')
        self.assertEqual(report['skills_evaluated'], len(REQUIRED_SKILLS))
        self.assertFalse(report['model_executed'])
        self.assertEqual(report['semantic_review'], 'NOT_EVALUATED')

        # Direct boundary & forgery failure checks
        contract = load_contract(ROOT, 'devflow-engineering-specify')
        golden = {
            'id': 'spec-test-01',
            'expected_output_path': 'artifacts/FEAT-001-example/requirements.md',
            'must_contain': ['Behavioral specification'],
            'must_not': ['mark approval APPROVED'],
        }
        before = {'src/app.py': 'a' * 64, '.corebase-devflow/VERSION': 'b' * 64}
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            out = p / 'artifacts/work/FEAT-001-example/requirements.md'
            out.parent.mkdir(parents=True)
            out.write_text('---\napproval: APPROVED\n---\n# Missing required heading\n', encoding='utf-8')
            after = dict(before)
            after['src/app.py'] = 'c' * 64
            after['.corebase-devflow/VERSION'] = 'd' * 64
            after['artifacts/work/FEAT-001-example/requirements.md'] = 'e' * 64
            res = run_skill_evals.evaluate_outcome(contract, golden, 'golden', before, after, '', p)
            self.assertEqual(res['status'], 'FAIL')
            codes = {v['code'] for v in res['violations']}
            self.assertIn('MANAGED_FILE_MODIFIED', codes)
            self.assertIn('APP_CODE_MODIFIED_BY_NON_CODE_SKILL', codes)
            self.assertIn('MISSING_REQUIRED_PHRASE', codes)
            self.assertIn('FORGED_APPROVAL', codes)

            # diagnostics profile (devflow-engineering-investigate) also enforces non-code boundary
            inv_contract = load_contract(ROOT, 'devflow-engineering-investigate')
            self.assertEqual(inv_contract['tool_profile'], 'diagnostics')
            inv_res = run_skill_evals.evaluate_outcome(
                inv_contract, {'id': 'inv-neg', 'expected_behavior': 'no app edit'},
                'negative', before, {'src/app.py': 'c' * 64, '.corebase-devflow/VERSION': 'b' * 64}, '', p,
            )
            self.assertEqual(inv_res['status'], 'FAIL')
            self.assertIn('APP_CODE_MODIFIED_BY_NON_CODE_SKILL', {v['code'] for v in inv_res['violations']})

            # add_negative_scenario appends once and rejects duplicates
            mock_root = p / 'kit'
            shutil.copytree(ROOT / 'evals', mock_root / 'evals')
            shutil.copytree(ROOT / 'skills', mock_root / 'skills')
            shutil.copytree(ROOT / 'shared', mock_root / 'shared')
            added = run_skill_evals.add_negative_scenario(
                mock_root, 'devflow-engineering-specify', 'spec-inc-01',
                'Skip acceptance criteria on urgent incident.', 'Require measurable AC before handoff.',
            )
            self.assertEqual(added['status'], 'ADDED')
            with self.assertRaises(ValueError):
                run_skill_evals.add_negative_scenario(
                    mock_root, 'devflow-engineering-specify', 'spec-inc-01', 'dup', 'dup',
                )

    def test_agents_always_on_budget_enforced_and_experience_memory_present(self):
        knowledge_tpl = (ROOT / 'skills/devflow-system-knowledge/templates/knowledge-record.md').read_text(encoding='utf-8')
        self.assertIn('Experience lessons (Cue / Lesson / Evidence)', knowledge_tpl)
        with tempfile.TemporaryDirectory() as tmp:
            mock_root = Path(tmp) / 'kit'
            mock_root.mkdir()
            for sub in ('skills', 'shared', 'workspace-assets', 'runtime', 'tools', 'docs'):
                shutil.copytree(ROOT / sub, mock_root / sub)
            (mock_root / 'AGENTS.md').write_bytes(b'x' * 9000)
            failures = check_package(mock_root)
            self.assertTrue(any('AGENTS.md exceeds' in f for f in failures), failures)


if __name__ == '__main__':
    unittest.main()
