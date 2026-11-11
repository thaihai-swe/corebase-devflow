"""Regression checks for project-owned unified milestone feature scaffolding."""
import tempfile
import unittest
from pathlib import Path
from install_skills import install
from validate_artifacts import AC, TEST_ID, TASK_ID, check

class ProjectStructureTests(unittest.TestCase):
    def test_standard_scaffold_and_non_destructive_reinstallation(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            install(root,'codex')
            for item in ['AGENTS.md','docs/README.md','docs/00-project/project-profile.md',
                         'docs/00-project/engineering-conventions.md','docs/00-project/code-design.md',
                         'docs/00-project/glossary.md','docs/00-project/tool-providers.md',
                         'docs/01-product/product-definition.md','docs/02-requirements/software-requirements.md',
                         'docs/03-architecture/architecture-overview.md','docs/04-design/design-overview.md',
                         'docs/05-delivery/milestone-roadmap.md','milestones']:
                self.assertTrue((root/item).exists(),item)
            self.assertFalse((root/'development-steps').exists())
            self.assertFalse((root/'artifacts').exists())
            self.assertEqual(list((root/'milestones').iterdir()),[])
            profile=root/'docs/00-project/project-profile.md'
            profile.write_text('Project-owned profile with custom content')
            install(root,'codex')
            self.assertEqual(profile.read_text(),'Project-owned profile with custom content')
            install(root,'codex',mode='validate')
            install(root,'codex',mode='uninstall')
            self.assertEqual(profile.read_text(),'Project-owned profile with custom content')

    def test_legacy_work_preserved_without_implicit_merge(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            files=['development-steps/M1-core/M1-S01/step-plan.md',
                   'artifacts/M1-S01/feature-specification.md',
                   'docs/05-delivery/development-steps/M0/M0-S01.md']
            for item in files:
                f=root/item;f.parent.mkdir(parents=True,exist_ok=True);f.write_text('Approved legacy work')
            install(root,'claude')
            self.assertTrue((root/'milestones').is_dir())
            self.assertFalse((root/'milestones/M1-core').exists())
            install(root,'claude',mode='uninstall')
            for item in files:self.assertEqual((root/item).read_text(),'Approved legacy work')

    def test_installed_contracts_templates_and_index(self):
        with tempfile.TemporaryDirectory() as td:
            import json
            root=Path(td);install(root,'codex')
            docs=(root/'docs/README.md').read_text()
            self.assertIn('milestones/',docs)
            self.assertIn('same',docs)
            self.assertIn('NOT_STARTED',docs)
            mil=root/'.agents/skills/devflow-planning-milestone'
            contract=json.loads((mil/'references/contract.json').read_text())
            self.assertEqual(len(contract['outputs']),3)
            self.assertEqual(contract['outputs'][2]['default_path'],
                'milestones/{milestone-id-and-name}/features/{feature-id-and-name}/feature.md')
            self.assertIn('## Behavioral specification',(mil/'templates/feature.md').read_text())
            specify=root/'.agents/skills/devflow-engineering-specify'
            cs=json.loads((specify/'references/contract.json').read_text())
            self.assertEqual(cs['outputs'][0]['default_path'],contract['outputs'][2]['default_path'])
            self.assertTrue((specify/'templates/feature-behavior-sections.md').exists())

    def test_namespaced_identifiers_and_feature_lineage(self):
        self.assertEqual(AC.findall('AC-101 AC-LOGIN-01 AC-M1-F02'),['AC-101','AC-LOGIN-01','AC-M1-F02'])
        self.assertEqual(TEST_ID.findall('TEST-101 TEST-AUTH-02'),['TEST-101','TEST-AUTH-02'])
        self.assertEqual(TASK_ID.findall('TASK-202 TASK-M1-F02'),['TASK-202','TASK-M1-F02'])
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            m=root/'milestones/M1-core'; f=m/'features/M1-F01-lifecycle'
            f.mkdir(parents=True)
            (f/'feature.md').write_text('# Feature M1-F01\n\n## Feature identity and planning allocation\n\n## Behavioral specification\nAC-01')
            (m/'milestone-plan.md').write_text('# Milestone plan includes M1-F01')
            self.assertFalse(any(x['level']=='ERROR' for x in check(root,'M1-F01')))
            (m/'milestone-plan.md').write_text('No feature ID')
            self.assertTrue(any('does not reference feature ID' in x['message'] for x in check(root,'M1-F01')))

    def test_missing_feature_and_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            f=root/'milestones/M1/features/M1-F01';f.mkdir(parents=True)
            self.assertTrue(any(x['level']=='ERROR' for x in check(root,'M1-F01')))
            (f/'feature.md').symlink_to('/etc/passwd')
            self.assertTrue(any(x['level']=='ERROR' for x in check(root,'M1-F01')))
            f2=root/'milestones/M2/features/M1-F01';f2.mkdir(parents=True)
            self.assertTrue(any('Ambiguous feature workspace' in x['message'] for x in check(root,'M1-F01')))
            self.assertFalse(any('Ambiguous feature workspace' in x['message'] for x in check(root,'M1-F01','M1')))

    def test_no_init(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);install(root,'codex',initialize=False)
            self.assertFalse((root/'docs').exists())
            self.assertFalse((root/'milestones').exists())
            self.assertTrue((root/'.corebase-devflow/bin/corebase-devflow').exists())

if __name__=='__main__':unittest.main()
