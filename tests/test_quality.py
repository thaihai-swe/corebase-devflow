"""Negative and positive fixture coverage for internal quality contracts."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def module(name):
    spec=importlib.util.spec_from_file_location(name,ROOT/'tools'/(name+'.py'))
    obj=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj
quality=module('assess_quality')
installer=module('install_skills')
validator=module('validate_artifacts')

class QualityRegression(unittest.TestCase):
    def test_assessment_contract(self):
        result=quality.assess(ROOT)
        self.assertEqual(result['structural_status'],'PASS')
        self.assertEqual(result['requirements_defined'],17)
        self.assertEqual(result['requirements_mapped'],17)
        self.assertIsNone(result['numeric_quality_score'])
    def test_every_requirement_unique_and_owned(self):
        rows=json.loads((ROOT/'docs/02-requirements/requirements-traceability.json').read_text())['requirements']
        ids=[r['requirement_id'] for r in rows]
        self.assertEqual(len(ids),len(set(ids)))
        for r in rows:
            self.assertTrue((ROOT/'skills'/r['owner_skill']/'SKILL.md').is_file())
            self.assertTrue(r['verification'])
    def test_required_workflow_paths(self):
        text=(ROOT/'docs/05-workflows/failure-and-recovery.md').read_text()
        for term in ('bug fix','Milestone','Existing code','Interrupted','Stale','Approval','Architecture change'):
            with self.subTest(term=term): self.assertIn(term,text)
    def test_each_verification_pointer_resolves(self):
        import ast
        mapping=json.loads((ROOT/'docs/02-requirements/requirements-traceability.json').read_text())['requirements']
        available=set()
        for file in (ROOT/'tests').glob('test_*.py'):
            tree=ast.parse(file.read_text())
            for node in tree.body:
                if isinstance(node,ast.ClassDef):
                    available.update(node.name+'.'+item.name for item in node.body if isinstance(item,ast.FunctionDef) and item.name.startswith('test_'))
        self.assertTrue(all(r['verification'] in available for r in mapping))

    def test_lean_documentation_structure(self):
        docs=ROOT/'docs'
        self.assertEqual({p.name for p in docs.iterdir() if p.is_dir()},
            {'01-product','02-requirements','03-architecture','04-design','05-workflows','06-user-guide','reference'})
        self.assertFalse((ROOT/'engineer-docs').exists())
        self.assertEqual(len(list((docs/'03-architecture/diagrams').glob('*.source.md'))),6)

    def test_reject_unknown_verification_pointer(self):
        with tempfile.TemporaryDirectory() as td:
            import shutil
            d=Path(td)
            shutil.copytree(ROOT/'docs',d/'docs')
            shutil.copytree(ROOT/'skills',d/'skills')
            shutil.copytree(ROOT/'tests',d/'tests')
            file=d/'docs/02-requirements/requirements-traceability.json'
            obj=json.loads(file.read_text())
            obj['requirements'][0]['verification']='Nobody.test_nonexistent'
            file.write_text(json.dumps(obj))
            self.assertIn('Verification method is missing: Nobody.test_nonexistent for DF-PROD-01', quality.assess(d)['findings'])

    def test_reject_duplicate_requirement(self):
        with tempfile.TemporaryDirectory() as td:
            import shutil
            d=Path(td)
            shutil.copytree(ROOT/'docs',d/'docs')
            shutil.copytree(ROOT/'skills',d/'skills')
            shutil.copytree(ROOT/'tests',d/'tests')
            file=d/'docs/02-requirements/requirements-traceability.json'
            data=json.loads(file.read_text())
            data['requirements'].append(data['requirements'][0])
            file.write_text(json.dumps(data))
            self.assertIn('Requirement mappings are duplicated, missing or orphaned', quality.assess(d)['findings'])
    def test_reject_missing_skill_section(self):
        with tempfile.TemporaryDirectory() as td:
            import shutil
            d=Path(td)
            shutil.copytree(ROOT/'docs',d/'docs')
            shutil.copytree(ROOT/'skills',d/'skills')
            shutil.copytree(ROOT/'tests',d/'tests')
            skill=d/'skills/devflow-product-init/SKILL.md'
            skill.write_text(skill.read_text().replace('## Handoff','## Removed Handoff'))
            self.assertTrue(any('missing ## Handoff' in issue for issue in quality.assess(d)['findings']))

class InstallerExtra(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
    def test_apply_repeat_idempotent(self):
        installer.install(self.root,'codex')
        first=(self.root/'.agents/.devflow-skills.json').read_bytes()
        installer.install(self.root,'codex')
        self.assertEqual(first,(self.root/'.agents/.devflow-skills.json').read_bytes())
    def test_validate_detects_missing_file(self):
        installer.install(self.root,'codex')
        (self.root/'.agents/skills/devflow-product-init/SKILL.md').unlink()
        with self.assertRaises(ValueError): installer.install(self.root,'codex','validate')
    def test_existing_scaffold_preserved(self):
        file=self.root/'AGENTS.md'
        file.write_text('owned by adopter')
        installer.install(self.root,'codex')
        self.assertEqual(file.read_text(),'owned by adopter')
    def test_uninstall_without_manifest_preserves_files(self):
        file=self.root/'.agents/skills/devflow-product-init/SKILL.md'
        file.parent.mkdir(parents=True)
        file.write_text('independent')
        installer.install(self.root,'codex','uninstall')
        self.assertEqual(file.read_text(),'independent')
    def test_unsafe_host_internal_symlink(self):
        with tempfile.TemporaryDirectory() as outside:
            (self.root/'custom').mkdir()
            (self.root/'custom/sub').symlink_to(outside,target_is_directory=True)
            with self.assertRaises(ValueError): installer.install(self.root,'custom/sub')
    def test_reject_corrupt_manifest(self):
        (self.root/'.agents').mkdir()
        (self.root/'.agents/.devflow-skills.json').write_text('{bad')
        with self.assertRaises(ValueError): installer.install(self.root,'codex')
    def test_host_invalid_ancestors(self):
        for host in ('docs/other','.git/skills','skills/custom','/absolute','../outside'):
            with self.subTest(host=host), self.assertRaises(ValueError): installer.install(self.root,host)

class ArtifactExtra(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.folder=self.root/'artifacts/FEAT-1'
        self.folder.mkdir(parents=True)
    def test_empty_project_missing_stages(self):
        r=validator.check(self.root,'FEAT-1')
        self.assertEqual(sum('Missing stage' in e['message'] for e in r),6)
    def test_no_approval_inferred(self):
        (self.folder/'verification-report.md').write_text('approval: APPROVED\n')
        result=validator.check(self.root,'FEAT-1')
        self.assertTrue(any('reviewer' in e['message'] for e in result))
    def test_missing_evidence_file(self):
        (self.folder/'test-specification.md').write_text('| AC-1 | TEST-1 |\n')
        (self.folder/'verification-report.md').write_text('| TEST-1 | AC-1 | PASS | pytest | 0 | 2026-10-29T00:00:00Z | python3 | abcdef1 | logs/missing.txt |\n')
        result=validator.check(self.root,'FEAT-1')
        self.assertTrue(any('evidence file is missing' in e['message'] for e in result))

providers=module('providers')
class ProviderExtra(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        (self.root/'shared').mkdir()
        (self.root/'shared/tool-providers-registry.json').write_text(json.dumps({'providers':[{
           'id':'local-test','category':'review','executable':'python',
           'actions':{'version':['python','--version']}}]}))
    def test_registry_selection(self):
        self.assertEqual(providers.registry(self.root)[0]['id'],'local-test')
    def test_unknown_provider(self):
        with self.assertRaises(ValueError): providers.inspect(self.root,'missing')
    def test_missing_activation_file(self):
        self.assertEqual(providers.configuration(self.root),{})
    def test_untrusted_execution_rejected(self):
        with self.assertRaisesRegex(ValueError,'explicit'): providers.run(self.root,'local-test','version')
    def test_inactive_provider_rejected(self):
        with self.assertRaisesRegex(ValueError,'not selected'): providers.run(self.root,'local-test','version',trusted=True)
    def activate(self):
        folder=self.root/'docs/00-project'
        folder.mkdir(parents=True,exist_ok=True)
        (folder/'tool-providers.md').write_text('---\nprovider_config:\n  review:\n    active: local-test\n    mode: optional\n---\n')
        # configuration expects a two-space category entry under frontmatter
    def test_unknown_action_rejected(self):
        self.activate()
        with self.assertRaisesRegex(ValueError,'Unknown or invalid'): providers.run(self.root,'local-test','missing',trusted=True)
    def test_executable_mismatch_rejected(self):
        self.activate()
        file=self.root/'shared/tool-providers-registry.json'
        data=json.loads(file.read_text())
        data['providers'][0]['actions']['version']=['other','--version']
        file.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError,'does not match'): providers.run(self.root,'local-test','version',trusted=True)
    def test_out_of_range_timeout(self):
        self.activate()
        with self.assertRaisesRegex(ValueError,'Timeout'): providers.run(self.root,'local-test','version',timeout=0,trusted=True)
    def test_bad_registry_schema(self):
        (self.root/'shared/tool-providers-registry.json').write_text(json.dumps({'providers':{}}))
        with self.assertRaises(ValueError): providers.registry(self.root)
