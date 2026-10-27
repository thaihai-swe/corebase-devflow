import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from specharness import engine
from specharness.artifacts import register
from specharness.assurance import approve
from specharness.context_engine import assemble
from specharness.installation import apply
from specharness.knowledge_engine import remember
from specharness.registry import SKILLS
from specharness.session import compile_delta
from specharness.skill_lifecycle import begin, finish
from specharness.providers import run_provider
from specharness.state import ContractError, load, save, within
from specharness.workflow import transition


class SharedStateContracts(unittest.TestCase):
    def _provider_project(self, root):
        registry = root / 'shared/tool-providers-registry.json'
        registry.parent.mkdir(parents=True, exist_ok=True)
        registry.write_text(json.dumps({'providers': [{
            'id': 'reviewer', 'category': 'review', 'executable': 'reviewer-bin',
            'actions': {'review': ['reviewer-bin', 'review']},
        }]}), encoding='utf-8')
        return registry

    def test_engine_exports_remain_compatible(self):
        from specharness import state

        self.assertIs(engine.ContractError, ContractError)
        self.assertIs(engine.load, load)
        self.assertIs(engine.save, save)
        self.assertIs(engine.locked, state.locked)
        self.assertEqual(engine.SKILLS, SKILLS)

    def test_json_round_trip_preserves_existing_and_unknown_records(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            engine.init(root)
            state_before = load(root)
            state_before['artifacts'] = {'FEAT-01': {'status': 'DRAFT', 'extension': 7}}
            state_before['project_extension'] = {'owner': 'adopter'}
            save(root, state_before)

            loaded = load(root)
            engine.add_task(root, 'FEAT-01', checks=['unit'])

            self.assertEqual(loaded['artifacts'], state_before['artifacts'])
            self.assertEqual(load(root)['project_extension'], {'owner': 'adopter'})
            self.assertEqual(load(root)['tasks']['FEAT-01']['checks'], ['unit'])

    def test_path_guard_is_available_from_compatibility_module(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.assertEqual(engine.within(root, '.devflow').parent, root.resolve())
            with self.assertRaises(ContractError):
                within(root, '../outside')

    def test_domain_records_keep_their_current_shapes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            engine.init(root)
            engine.add_task(root, 'FEAT-01')
            source = root / 'spec.md'
            source.write_text('# Approved source\n', encoding='utf-8')
            engine.add_source(root, 'spec.md', 'authoritative_project', ['FEAT-01'])

            legacy_context = engine.context(root, 'FEAT-01', 'devflow-engineering-specify')
            compiled_context = assemble(root, 'FEAT-01', 'devflow-engineering-specify')
            delta = compile_delta(root, 'FEAT-01', 'devflow-engineering-specify')
            artifact = register(root, 'feature_specification', 'FEAT-01')
            review = approve(root, 'FEAT-01', 'spec', 'reviewer', 'reviewer', 'Reviewed source')
            knowledge = remember(root, 'finding-1', 'spec.md', 'Use the approved source.', 'engineer')
            invocation = begin(root, 'devflow-engineering-specify', 'FEAT-01')
            closed = finish(root, invocation['id'], 'READY', [artifact['id']])
            transition(root, 'FEAT-01', 'SPECIFYING')
            transition(root, 'FEAT-01', 'SPEC_REVIEW')
            transition(root, 'FEAT-01', 'SPEC_APPROVED', 'reviewer', 'Approved specification')

            records = load(root)
            self.assertEqual(legacy_context['status'], 'READY')
            self.assertEqual(compiled_context['status'], 'READY')
            self.assertEqual(len(delta['changed']), 1)
            self.assertEqual(records['sessions']['default::FEAT-01::devflow-engineering-specify'], {'spec.md': delta['sources'][0]['sha256']})
            self.assertEqual(records['artifacts']['FEAT-01']['path'], artifact['path'])
            self.assertEqual(records['approvals']['FEAT-01']['spec']['source_snapshot']['spec.md'], knowledge['source_sha256'])
            self.assertEqual(records['knowledge']['finding-1']['source'], 'spec.md')
            self.assertEqual(records['skill_invocations'][0]['status'], closed['status'])
            self.assertEqual(records['history'][-1]['to'], 'SPEC_APPROVED')

    def test_installed_launcher_runs_from_embedded_runtime(self):
        source = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / 'project'
            project.mkdir()
            apply(source, project)

            env = os.environ.copy()
            env.pop('PYTHONPATH', None)
            result = subprocess.run(
                [str(project / '.devflow/devflow'), 'init', '--root', str(project)],
                cwd=project,
                env=env,
                check=True,
                capture_output=True,
                text=True,
            )

            self.assertEqual(json.loads(result.stdout)['status'], 'initialized')
            installed_state = json.loads((project / '.devflow/project.json').read_text())
            self.assertEqual(installed_state['schema'], 2)
            self.assertEqual(len(installed_state['skills']), len(SKILLS))

    def test_task_provider_check_requires_and_records_passing_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            engine.init(root)
            self._provider_project(root)
            engine.add_task(root, 'FEAT-01', checks=['unit'], provider_checks=['reviewer:review'])

            self.assertIn('Missing passing provider evidence: reviewer:review', engine.gate(root, 'FEAT-01')['problems'])
            with patch('specharness.providers.shutil.which', return_value='/bin/reviewer-bin'), patch(
                'specharness.providers.subprocess.run', return_value=subprocess.CompletedProcess([], 0, 'approved', '')
            ) as execute:
                result = run_provider(root, 'reviewer', 'review', task='FEAT-01')

            self.assertEqual(result['status'], 'PASS')
            execute.assert_called_once()
            evidence = load(root)['evidence']['FEAT-01']['provider:reviewer:review']
            self.assertTrue(evidence['verified'])
            self.assertEqual(evidence['origin'], 'local_provider')
            self.assertNotIn('Missing passing provider evidence: reviewer:review', engine.gate(root, 'FEAT-01')['problems'])

    def test_provider_check_rejects_undeclared_action_and_records_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            engine.init(root)
            self._provider_project(root)
            engine.add_task(root, 'FEAT-01', checks=['unit'], provider_checks=['reviewer:review'])
            with patch('specharness.providers.subprocess.run') as execute:
                with self.assertRaises(ContractError):
                    run_provider(root, 'reviewer', 'review', task='OTHER-01')
                execute.assert_not_called()

            with patch('specharness.providers.shutil.which', return_value='/bin/reviewer-bin'), patch(
                'specharness.providers.subprocess.run', return_value=subprocess.CompletedProcess([], 2, '', 'rejected')
            ):
                result = run_provider(root, 'reviewer', 'review', task='FEAT-01')
            self.assertEqual(result['status'], 'FAILED')
            self.assertIn('Missing passing provider evidence: reviewer:review', engine.gate(root, 'FEAT-01')['problems'])

    def test_provider_evidence_blocks_when_required_source_changes_during_run(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            engine.init(root)
            self._provider_project(root)
            source = root / 'spec.md'
            source.write_text('before', encoding='utf-8')
            engine.add_source(root, 'spec.md', 'authoritative_project', ['FEAT-01'])
            engine.add_task(root, 'FEAT-01', checks=['unit'], provider_checks=['reviewer:review'])

            def change_source(*args, **kwargs):
                source.write_text('after', encoding='utf-8')
                return subprocess.CompletedProcess([], 0, 'approved', '')

            with patch('specharness.providers.shutil.which', return_value='/bin/reviewer-bin'), patch(
                'specharness.providers.subprocess.run', side_effect=change_source
            ):
                result = run_provider(root, 'reviewer', 'review', task='FEAT-01')

            self.assertEqual(result['status'], 'BLOCKED')
            self.assertFalse(load(root)['evidence']['FEAT-01']['provider:reviewer:review']['verified'])

    def test_installed_skills_command_uses_selected_host_root(self):
        source = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / 'project'
            project.mkdir()
            apply(source, project, '.gemini')
            env = os.environ.copy()
            env.pop('PYTHONPATH', None)
            result = subprocess.run(
                [str(project / '.devflow/devflow'), 'skills', '--root', str(project), '--host', '.gemini'],
                cwd=project, env=env, check=True, capture_output=True, text=True,
            )
            skills = json.loads(result.stdout)['skills']
            self.assertEqual(len(skills), len(SKILLS))
            self.assertTrue(all(skill['file'].startswith('.gemini/skills/') for skill in skills))


if __name__ == '__main__':
    unittest.main()
