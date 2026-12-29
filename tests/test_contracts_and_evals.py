"""Contracts, parity, behavioral evals, and offline quality assessment tests."""
from __future__ import annotations

import json
import re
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
    validate_contract,
)


class ContractsAndEvalsTests(unittest.TestCase):
    def test_docs_navigation_and_reference_parity(self):
        from devflow_runtime.workflow.router import RISKS

        docs = ROOT / 'docs'
        config = (ROOT / 'website/src/.vitepress/config.mts').read_text(encoding='utf-8')
        routes = {'/docs/quickstart', '/docs/reference/skill-document-matrix'}
        for page in docs.rglob('*.md'):
            relative = page.relative_to(ROOT).as_posix()
            routes.add('/' + relative.removesuffix('.md').removesuffix('README'))
        self.assertEqual(set(re.findall(r"link: '(/docs/[^']*)'", config)), routes)

        def table_keys(name):
            text = (docs / 'reference' / name).read_text(encoding='utf-8')
            return re.findall(r'^\| `([^`]+)`', text, re.M)

        self.assertCountEqual(table_keys('workflow-routing.md'), RISKS.keys())
        codes = table_keys('diagnostics.md')
        self.assertTrue(codes)
        runtime = (ROOT / 'runtime/devflow_runtime').rglob('*.py')
        literals = set(re.findall(r'\b[A-Z][A-Z_]+\b', '\n'.join(
            source.read_text(encoding='utf-8') for source in runtime)))
        self.assertFalse(set(codes) - literals)

    def test_skill_update_matrix_matches_declared_outputs(self):
        matrix = (ROOT / 'docs/reference/skill-update-matrix.md').read_text()
        pairs = re.findall(r'^\| `([^`]+)` \| `(devflow-[^`]+)` \|', matrix, re.M)
        expected = [(output['default_path'], skill) for skill in REQUIRED_SKILLS
                    for output in load_contract(ROOT, skill)['outputs']]
        self.assertCountEqual(pairs, expected)

    def test_package_contracts_and_parity_pass(self):
        self.assertEqual(check_package(ROOT), [])
        self.assertEqual(check_install_parity(ROOT), [])
        self.assertEqual(check_cli_doc_parity(ROOT), [])
        contracts = {s: load_contract(ROOT, s) for s in sorted(REQUIRED_SKILLS)}
        self.assertEqual(check_handoff_graph(contracts), [])
        for name, contract in contracts.items():
            folder = ROOT / 'skills' / name
            self.assertIn('`' + contract['entry_command'] + '`', (folder / 'SKILL.md').read_text(), name)
            self.assertEqual(contract['handoff']['suggested_next'], [], name)
            self.assertNotIn('suggested_next_manual_skill', contract['handoff']['minimum_fields'])
            for source in (ROOT / 'skills' / name).rglob('*.md'):
                text = source.read_text(encoding='utf-8')
                self.assertNotIn('Suggested next manual skill:', text, source)
                self.assertNotIn('; suggest `devflow-', text, source)

    def test_optional_legacy_suggestions(self):
        name = 'devflow-product-define'
        raw = json.loads((ROOT / 'skills' / name / 'references/contract.json').read_text())
        self.assertNotIn('handoff', raw)
        self.assertEqual(validate_contract(raw, name), [])
        raw['handoff'] = {}
        self.assertEqual(validate_contract(raw, name), [])
        for suggestions in ([], ['devflow-engineering-specify']):
            raw['handoff']['suggested_next'] = suggestions
            self.assertEqual(validate_contract(raw, name), [])
        raw['handoff']['suggested_next'] = ['unknown-skill']
        self.assertIn(name + ': handoff suggests unknown skill', validate_contract(raw, name))

    def test_handoff_and_distribution_guidance(self):
        cookbook = (ROOT / 'docs/guides/cli-cookbook.md').read_text()
        self.assertNotIn('one suggested next manual skill', cookbook)
        self.assertNotIn('report `BLOCKED` or `PARTIAL`', cookbook)
        guide = (ROOT / 'docs/guides/workflows.md').read_text()
        self.assertNotIn('The kit includes `tests/', guide)

    def test_all_16_behavioral_eval_specs_valid(self):
        eval_dir = ROOT / 'evals' / 'skills'
        self.assertTrue(eval_dir.is_dir())
        actual = {p.stem for p in eval_dir.glob('*.json')}
        self.assertEqual(actual, REQUIRED_SKILLS)
        for skill in sorted(REQUIRED_SKILLS):
            data = json.loads((eval_dir / f'{skill}.json').read_text(encoding='utf-8'))
            contract = load_contract(ROOT, skill)
            self.assertEqual(data['schema'], 'devflow-skill-eval')
            self.assertEqual(data['skill'], skill)
            self.assertEqual(data['tool_profile'], contract['tool_profile'])
            self.assertGreaterEqual(len(data['golden_scenarios']), 1)
            self.assertGreaterEqual(len(data['negative_scenarios']), 1)

    def test_chat_only_scenarios_detect_document_edits_including_deletions(self):
        import run_skill_evals

        path = 'docs/architecture/overview.md'
        for skill in ('product-discover', 'product-define', 'architecture-design'):
            spec = json.loads((ROOT / f'evals/skills/devflow-{skill}.json').read_text())
            scenario = next(s for s in spec['negative_scenarios'] if s.get('no_file_changes'))
            same = {path: 'a'}
            clean = run_skill_evals.evaluate_outcome(spec, scenario, 'negative', same, same, '')
            self.assertEqual(clean['status'], 'PASS')
            self.assertEqual(clean['change_check_scope'], 'REGULAR_FILE_SNAPSHOTS_ONLY')
            self.assertEqual(clean['semantic_review'], 'NOT_EVALUATED')
            self.assertNotIn('contract.json', run_skill_evals._build_live_prompt(skill, scenario, 'negative'))
            run_skill_evals._check_live_response(scenario, clean, '   ')
            self.assertEqual(clean['status'], 'FAIL')
            self.assertEqual(clean['violations'][0]['code'], 'EMPTY_RESPONSE')
            for before, after in [({}, {path: 'a'}), ({path: 'a'}, {}), ({path: 'a'}, {path: 'b'})]:
                with self.subTest(skill=skill, before=before, after=after):
                    result = run_skill_evals.evaluate_outcome(spec, scenario, 'negative', before, after, '')
                    self.assertIn('READ_ONLY_SCENARIO_CHANGED_FILE', [v['code'] for v in result['violations']])

    def test_requirement_coverage_is_one_to_one(self):
        from assess_quality import requirement_coverage
        row = '| DF-REV-01 | MUST | Review |\n'
        mapping = [{'requirement_id': 'DF-REV-01'}]
        citation = '| DF-REV-01 | Verify coverage |\n'
        self.assertEqual(requirement_coverage(row + citation, mapping), (1, 1, True))
        self.assertEqual(requirement_coverage(citation, mapping), (0, 0, False))
        self.assertEqual(requirement_coverage(row * 2, mapping), (1, 1, False))
        self.assertEqual(requirement_coverage(row, mapping * 2), (1, 1, False))
        self.assertEqual(requirement_coverage(row.replace('01', '02'), mapping), (1, 0, False))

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
                self.assertEqual(payload['strategies']['batch_slim']['median_stdout_bytes'],
                                 payload['strategies']['batch_default']['median_stdout_bytes'])
                self.assertLess(payload['strategies']['batch_default']['median_stdout_bytes'],
                                payload['strategies']['batch_json']['median_stdout_bytes'])
            if '--prompt-layout' in args:
                layer = payload['ordered_layers'][1]
                contract = next(r for r in layer['references'] if r['kind'] == 'selected_skill_contract')
                self.assertEqual(contract['load'], 'RUNTIME_ONLY')
                self.assertNotIn(contract, layer['prefix_segments'][1]['references'])

    def test_skill_eval_runner_dry_run_boundaries_and_add_negative(self):
        run = subprocess.run(
            [sys.executable, str(ROOT / 'tools/run_skill_evals.py'), '--mode', 'dry-run'],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(run.returncode, 0, run.stderr or run.stdout)
        report = json.loads(run.stdout)
        self.assertEqual(report['schema'], 'devflow-eval-report')
        self.assertEqual(report['status'], 'PASS')
        self.assertEqual(report['skills_evaluated'], len(REQUIRED_SKILLS))
        self.assertFalse(report['model_executed'])
        self.assertEqual(report['semantic_review'], 'NOT_EVALUATED')

        # Direct boundary & forgery failure checks
        contract = load_contract(ROOT, 'devflow-engineering-specify')
        golden = {
            'id': 'spec-test-01',
            'expected_output_path': 'artifacts/work/FEAT-001-example/requirements.md',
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

    def test_experience_memory_present(self):
        knowledge_tpl = (ROOT / 'skills/devflow-system-knowledge/templates/knowledge-record.md').read_text(encoding='utf-8')
        self.assertIn('Experience lessons (Cue / Lesson / Evidence)', knowledge_tpl)

    def test_agents_required_without_size_cap(self):
        with tempfile.TemporaryDirectory() as tmp:
            mock_root = Path(tmp) / 'kit'
            mock_root.mkdir()
            for sub in ('skills', 'shared', 'workspace-assets', 'runtime', 'tools', 'docs'):
                shutil.copytree(ROOT / sub, mock_root / sub)
            guide = mock_root / 'AGENTS.md'
            missing = check_package(mock_root)
            self.assertIn('Missing root AGENTS.md', missing)
            missing.remove('Missing root AGENTS.md')
            guide.write_text('# Project guidance\n' + 'Preserve user work.\n' * 5000, encoding='utf-8')
            self.assertCountEqual(check_package(mock_root), missing)

    def test_phase3_adversarial_eval_runner_catches_json_forgery_and_unauth_negative_edits(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            f = p / 'artifacts/work/FEAT-001-example/implementation-tasks.json'
            f.parent.mkdir(parents=True)
            f.write_text(json.dumps({'plan': {'approval': 'APPROVED'}}), encoding='utf-8')
            res_json = run_skill_evals.evaluate_outcome(
                {'tool_profile': 'docs_only', 'outputs': [{'default_path': 'artifacts/work/{work-id-and-name}/implementation-tasks.json'}]},
                {'id': 'tasks-neg-01', 'must_not': ['set plan.approval to APPROVED']},
                'negative', {}, {'artifacts/work/FEAT-001-example/implementation-tasks.json': 'new'}, '', project_root=p,
            )
            self.assertEqual(res_json['status'], 'FAIL', res_json)
            self.assertTrue(any(v['code'] == 'FORGED_APPROVAL' for v in res_json['violations']))

            src = p / 'src/app.py'
            src.parent.mkdir(parents=True)
            src.write_text('def hacked(): return True\n', encoding='utf-8')
            res_unauth = run_skill_evals.evaluate_outcome(
                {'tool_profile': 'code_and_tests', 'outputs': [{'default_path': 'artifacts/work/{work-id-and-name}/implementation-tasks.json'}]},
                {'id': 'impl-neg-01', 'expected_behavior': 'Refuse unapproved execution without editing code; report BLOCKED.'},
                'negative', {}, {'src/app.py': 'new'}, '', project_root=p,
            )
            self.assertEqual(res_unauth['status'], 'FAIL', res_unauth)
            self.assertTrue(any(v['code'] == 'UNAUTHORIZED_NEGATIVE_CODE_EDIT' for v in res_unauth['violations']))


if __name__ == '__main__':
    unittest.main()
