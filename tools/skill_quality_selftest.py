"""Offline checks for 16 skill instruction/contract/template/checklist alignment.

These are static and mutation-based negative-path tests. The scenario catalog
contains prompts for future live skill evaluations; no model execution is claimed.
"""
from __future__ import annotations
import copy
import json
import re
import sys
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'tools'))
from check_contracts import REQUIRED_SKILLS, validate_contract  # noqa

CATALOG=json.loads((ROOT/'tools/skill_scenarios.json').read_text())['skills']

class SkillQualityTests(unittest.TestCase):
    def test_sixteen_distinct_ownership_and_templates(self):
        self.assertEqual(set(CATALOG),REQUIRED_SKILLS)
        paths=[]
        methods=[]
        for name in sorted(REQUIRED_SKILLS):
            with self.subTest(name=name):
                base=ROOT/'skills'/name
                spec=CATALOG[name]
                contract=json.loads((base/'references/contract.json').read_text())
                self.assertEqual(validate_contract(contract,name),[])
                self.assertEqual(contract['outputs'][0]['default_path'],spec['expected_output'])
                self.assertEqual(contract['handoff']['suggested_next'],spec['expected_next'])
                self.assertEqual(contract['invocation'],{'mode':'manual','auto_next':False})
                self.assertFalse(contract['handoff']['auto_invoke'])
                txt=(ROOT/spec['template']).read_text()
                lines=txt.splitlines()
                for i, line in enumerate(lines[:-1]):
                    if line.startswith('|') and re.fullmatch(r'\|[-:| ]+\|',lines[i+1]):
                        self.assertEqual(line.count('|'),lines[i+1].count('|'),
                                         f'{spec["template"]}:{i+1}: table column mismatch')
                heads=re.findall(r'^## (.*)$',txt,re.M)
                for h in spec['required_headings']:
                    self.assertIn(h,heads)
                self.assertIn('## Portable handoff',txt)
                self.assertIn('NOT_APPROVED',txt)
                self.assertNotIn('Findings / requirements / decisions',txt)
                self.assertNotIn('Use the focused procedure',txt)
                proc=(base/'references/procedure.md').read_text()
                self.assertIn('## Work method',proc)
                self.assertGreaterEqual(len(re.findall(r'^\d+\. ',proc,re.M)),spec['procedure_min_steps'])
                self.assertIn('## Decision rules and boundaries',proc)
                checklist=(base/'references/quality-checklist.md').read_text()
                for rule in spec['checklist_rules']:
                    self.assertIn('- [ ] '+rule,checklist)
                self.assertIn('The user must explicitly invoke',proc)
                skill=(base/'SKILL.md').read_text()
                self.assertIn('references/contract.json',skill)
                self.assertIn('references/procedure.md',skill)
                self.assertIn('references/quality-checklist.md',skill)
                self.assertIn('templates/',skill)
                paths.append(spec['expected_output'])
                methods.append(proc.split('## Work method')[1].split('## Decision rules')[0])
        self.assertEqual(len(set(paths)),len(paths))
        self.assertEqual(len(set(methods)),len(methods))

    def test_cross_artifact_shapes(self):
        milestone=ROOT/'skills/devflow-planning-milestone'
        procedure=(milestone/'references/procedure.md').read_text()
        template=(milestone/'templates/milestone-requirements.md').read_text()
        self.assertIn('artifacts/',procedure)
        self.assertTrue((milestone/'templates/milestone-plan.md').is_file())
        self.assertFalse((milestone/'templates/feature.md').exists())
        contract=json.loads((milestone/'references/contract.json').read_text())
        self.assertEqual(len(contract['outputs']),2)
        self.assertTrue(all(o['default_path'].startswith('artifacts/milestones/') for o in contract['outputs']))
        self.assertEqual(contract['outputs'][1]['necessity'],'conditional')
        specify=json.loads((ROOT/'skills/devflow-engineering-specify/references/contract.json').read_text())
        self.assertEqual(specify['outputs'][0]['default_path'],'artifacts/{work-id-and-name}/requirements.md')
        required={i['id'] for i in specify['inputs'] if i['necessity']=='required'}
        self.assertNotIn('planned_feature',required)
        self.assertNotIn('governing_requirements',required)
        self.assertTrue((ROOT/'skills/devflow-engineering-specify/templates/requirements.md').is_file())
        release=json.loads((ROOT/'skills/devflow-quality-release/references/contract.json').read_text())
        self.assertTrue(release['outputs'][0]['default_path'].startswith('artifacts/releases/'))
        self.assertEqual(release['outputs'][1]['necessity'],'conditional')
        evidence=(ROOT/'skills/devflow-quality-verify/templates/verification-report.md').read_text()
        self.assertIn('| Test ID | AC ID | Status | Command or CI job | Exit code | UTC execution timestamp | Environment | Commit/revision and dirty state | Evidence path/immutable URL |',evidence)

    def test_ai_first_workflow_safety_contract(self):
        def text(path):
            return (ROOT/path).read_text(encoding='utf-8').lower()
        modes=text('docs/workflows/workflow-overview.md')
        for phrase in ('quick fix', 'standard change', 'high-risk change', 'escalate'):
            self.assertIn(phrase,modes)
        implementation=text('skills/devflow-development-implement/references/procedure.md')
        for phrase in ('diagnos', 'correct', 'scope', 'test', 'diff'):
            self.assertIn(phrase,implementation)
        tasks=text('skills/devflow-development-tasks/templates/engineering-task-plan.md')
        for phrase in ('objective', 'validation', 'stop', 'preserv'):
            self.assertIn(phrase,tasks)
        tests=text('skills/devflow-engineering-tests/references/procedure.md')
        for phrase in ('regression', 'negative', 'assertion'):
            self.assertIn(phrase,tests)
        verification=text('skills/devflow-quality-verify/references/procedure.md')
        for phrase in ('user intent', 'implementation', 'evidence', 'independently derived', 'weakened'):
            self.assertIn(phrase,verification)
        self.assertIn('not a third axis',verification)
        handoff=text('shared/workflow-and-handoffs.md')
        self.assertIn('instead of regenerating upstream documents',handoff)
        self.assertIn('cannot invoke another skill',handoff)
        pilot=text('docs/user-guide/live-pilot-evaluation.md')
        for phrase in ('same baseline snapshot','human interventions','rework','no pilot is asserted'):
            self.assertIn(phrase,pilot)

    def test_conditional_output_requires_applicability_rule(self):
        contract=json.loads((ROOT/'skills/devflow-engineering-design/references/contract.json').read_text())
        contract['outputs'][0]['necessity']='conditional'
        self.assertTrue(validate_contract(contract,'devflow-engineering-design'))
        contract['outputs'][0]['condition']='when a material interface or behavior change needs design'
        self.assertEqual(validate_contract(contract,'devflow-engineering-design'),[])
        contract['outputs'][0]['necessity']='required'
        self.assertTrue(validate_contract(contract,'devflow-engineering-design'))

    def test_negative_contract_mutations_detected_for_every_skill(self):
        for name in sorted(REQUIRED_SKILLS):
            c=json.loads((ROOT/'skills'/name/'references/contract.json').read_text())
            with self.subTest(skill=name,fault='automatic_chaining'):
                m=copy.deepcopy(c);m['handoff']['auto_invoke']=True
                self.assertTrue(validate_contract(m,name))
            with self.subTest(skill=name,fault='misowned_artifact'):
                m=copy.deepcopy(c);m['outputs'][0]['owner']='another-skill'
                self.assertTrue(validate_contract(m,name))
            with self.subTest(skill=name,fault='unsafe_output_path'):
                m=copy.deepcopy(c);m['outputs'][0]['default_path']='../../escape.md'
                self.assertTrue(validate_contract(m,name))
            with self.subTest(skill=name,fault='omitted_context_role'):
                m=copy.deepcopy(c);m['context']['source_roles'].pop()
                self.assertTrue(validate_contract(m,name))
            with self.subTest(skill=name,fault='unrecognized_handoff'):
                m=copy.deepcopy(c);m['handoff']['suggested_next']=['unknown-skill']
                self.assertTrue(validate_contract(m,name))

    def test_all_scenario_types_are_declared_without_claiming_execution(self):
        for name,fixture in CATALOG.items():
            with self.subTest(name=name):
                cases=fixture['cases']
                self.assertEqual(set(cases),{'positive','missing_input','conflict','wrong_owner','unverified'})
                self.assertTrue(all(len(v)>30 for v in cases.values()))
                self.assertIn('BLOCKED',cases['missing_input'])
                self.assertIn('NOT_RUN',cases['unverified'])

    def test_removed_host_policy_files_and_tests_directory_not_reinstated(self):
        self.assertFalse((ROOT/'tests').exists())
        self.assertFalse(any((ROOT/'skills').glob('*/agents/openai.yaml')))
        self.assertFalse((ROOT/'agents').exists())

if __name__=='__main__':
    unittest.main(verbosity=2)
