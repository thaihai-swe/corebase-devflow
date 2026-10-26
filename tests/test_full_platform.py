import unittest,tempfile,sys
from pathlib import Path
from specharness.engine import init,add_task,add_source,ContractError,gate,run_check
from specharness.workflow import transition
from specharness.context_engine import assemble
from specharness.knowledge_engine import remember,recall
from specharness.registry import list_skills
from specharness.benchmark import smoke
class PlatformTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);init(self.root)
 def tearDown(self):self.tmp.cleanup()
 def test_registry_has_16(self):self.assertEqual(len(list_skills(Path(__file__).resolve().parents[1])),16)
 def test_illegal_transition(self):
  add_task(self.root,'F01',checks=['unit'])
  with self.assertRaises(ContractError):transition(self.root,'F01','IMPLEMENTING')
 def test_approval_actor_required(self):
  add_task(self.root,'F01',checks=['unit'])
  transition(self.root,'F01','SPECIFYING');transition(self.root,'F01','SPEC_REVIEW')
  with self.assertRaises(ContractError):transition(self.root,'F01','SPEC_APPROVED')
  from specharness.assurance import approve
  approve(self.root,'F01','spec','lead','reviewer','reviewed')
  self.assertEqual(transition(self.root,'F01','SPEC_APPROVED','lead','reviewed')['status'],'OK')
 def test_context_source_budget(self):
  add_task(self.root,'F01');(self.root/'req.md').write_text('important spec')
  add_source(self.root,'req.md','authoritative_project',['F01'])
  self.assertEqual(assemble(self.root,'F01','devflow-engineering-specify',5)['status'],'CONTEXT_INCOMPLETE')
  self.assertEqual(assemble(self.root,'F01','devflow-engineering-specify',100)['status'],'READY')
 def test_knowledge_provenance(self):
  (self.root/'adr.md').write_text('chosen architecture')
  remember(self.root,'ADR-001','adr.md','Record decisions','architect')
  self.assertEqual(recall(self.root,'ADR-001')['status'],'CURRENT')
  (self.root/'adr.md').write_text('updated')
  self.assertEqual(recall(self.root,'ADR-001')['status'],'STALE')
 def test_end_to_end_smoke(self):
  with tempfile.TemporaryDirectory() as t:
   result=smoke(Path(t),sys.executable)
   self.assertEqual((result['context'],result['test'],result['before_invalidation'],result['after_invalidation']),('READY','PASS','PASS','BLOCKED'))
if __name__=='__main__':unittest.main()
