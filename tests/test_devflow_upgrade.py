import tempfile,unittest
from pathlib import Path
from specharness.workspace import plan,apply,validate
from specharness.artifacts import register,inspect,update_status
from specharness.engine import add_task,add_source,ContractError,load
from specharness.context_engine import assemble
from specharness.session import compile_delta
from specharness.workflow_profiles import plan as workflow
from specharness.diagnostics import doctor

class DevFlowUpgradeTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
 def tearDown(self):self.tmp.cleanup()
 def test_greenfield_workspace_safe_and_idempotent(self):
  self.assertEqual(plan(self.root)['classification'],'greenfield')
  self.assertEqual(apply(self.root)['validation']['status'],'PASS')
  p=self.root/'docs/01-product/product-definition.md';p.write_text('custom approved developer content')
  self.assertEqual(apply(self.root)['validation']['status'],'PASS')
  self.assertEqual(p.read_text(),'custom approved developer content')
 def test_brownfield_preserves_existing(self):
  (self.root/'README.md').write_text('existing')
  self.assertEqual(plan(self.root)['classification'],'brownfield')
  apply(self.root);self.assertEqual((self.root/'README.md').read_text(),'existing')
 def test_artifact_registry_standalone_no_milestone(self):
  apply(self.root)
  x=register(self.root,'feature_specification','FEAT-001')
  self.assertIsNone(x['parent'])
  self.assertEqual(x['status'],'NOT_STARTED')
  with self.assertRaises(ContractError):register(self.root,'feature_specification','FEAT-001')
  with self.assertRaises(ContractError):update_status(self.root,'FEAT-001','APPROVED')
  p=self.root/x['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_text('# Feature\n')
  update_status(self.root,'FEAT-001','DRAFT');self.assertTrue(inspect(self.root,'FEAT-001')['fresh'])
  p.write_text('# Feature changed\n');self.assertFalse(inspect(self.root,'FEAT-001')['fresh'])
 def test_context_artifact_aware_and_explainable(self):
  apply(self.root);add_task(self.root,'FEAT-001',scope='feature')
  x=register(self.root,'feature_specification','FEAT-001')
  p=self.root/x['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_text('# Feature')
  update_status(self.root,'FEAT-001','DRAFT')
  c=assemble(self.root,'FEAT-001','devflow-engineering-design')
  self.assertEqual(c['status'],'READY')
  self.assertTrue(any(x['path']==str(p.relative_to(self.root)) for x in c['sources']))
  p.write_text('# Modified')
  self.assertEqual(assemble(self.root,'FEAT-001','devflow-engineering-design')['status'],'CONTEXT_INCOMPLETE')
 def test_session_isolation_and_ack(self):
  apply(self.root);add_task(self.root,'FEAT-001',scope='feature')
  p=self.root/'feature.md';p.write_text('A');add_source(self.root,'feature.md','authoritative_project',['FEAT-001'])
  a=compile_delta(self.root,'FEAT-001','devflow-engineering-specify',session_id='alpha',acknowledged=False)
  self.assertEqual(a['delta_status'],'CHANGED')
  self.assertEqual(compile_delta(self.root,'FEAT-001','devflow-engineering-specify',session_id='alpha',acknowledged=True)['delta_status'],'CHANGED')
  self.assertEqual(compile_delta(self.root,'FEAT-001','devflow-engineering-specify',session_id='alpha')['delta_status'],'UNCHANGED')
  self.assertEqual(compile_delta(self.root,'FEAT-001','devflow-engineering-specify',session_id='beta')['delta_status'],'CHANGED')
 def test_workflows_have_optional_milestones(self):
  for flow in ('feature_first','codebase_change'):
   result=workflow(flow)
   self.assertFalse(result['milestone_required']);self.assertIn('devflow-quality-verify',result['sequence'])
  self.assertTrue(workflow('milestone_driven')['milestone_required'])
 def test_doctor_reports_workspace(self):
  apply(self.root);self.assertEqual(doctor(self.root)['status'],'PASS')
if __name__=='__main__':unittest.main()

class ConfirmedVerificationTests(unittest.TestCase):
 def test_managed_project_requires_confirmed_check(self):
  from specharness.engine import add_task,run_check,gate
  from specharness.verification_config import confirm
  with tempfile.TemporaryDirectory() as d:
   r=Path(d);apply(r);add_task(r,'FEAT-001',scope='feature',checks=['unit'])
   with self.assertRaises(ContractError):run_check(r,'FEAT-001','unit',['python','-c','print(1)'])
   confirm(r,'unit',['python','-c','print(1)'],'developer')
   run_check(r,'FEAT-001','unit',['python','-c','print(1)'])
   self.assertEqual(gate(r,'FEAT-001')['status'],'PASS')

class InvocationAndImpactTests(unittest.TestCase):
 def test_recorded_skill_lifecycle(self):
  from specharness.skill_lifecycle import begin,finish
  from specharness.engine import add_task
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);apply(root);add_task(root,'FEAT-001',scope='feature')
   invocation=begin(root,'devflow-engineering-specify','FEAT-001')
   self.assertEqual(finish(root,invocation['id'],'DRAFT')['status'],'DRAFT')
   with self.assertRaises(ContractError):finish(root,invocation['id'],'READY')
 def test_artifact_change_impact_marks_stale(self):
  from specharness.engine import link,invalidate
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);apply(root)
   a=register(root,'feature_specification','FEAT-001')
   b=register(root,'technical_design','DES-001')
   p=root/b['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_text('# Design')
   update_status(root,'DES-001','DRAFT')
   link(root,'FEAT-001','DES-001','derives_from')
   self.assertIn('DES-001',invalidate(root,'FEAT-001')['affected'])
   self.assertEqual(inspect(root,'DES-001')['status'],'STALE')
