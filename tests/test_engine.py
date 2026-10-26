import tempfile,unittest,sys
from pathlib import Path
from specharness.engine import init,add_task,add_source,context,evidence,gate,accept,demo,run_check,ContractError
class EngineTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);init(self.root)
 def tearDown(self): self.tmp.cleanup()
 def mk(self,rel,content='required'):
  p=self.root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(content)
 def test_missing_context_blocks(self):
  self.mk('a.md');add_task(self.root,'M04-S01');add_source(self.root,'a.md','authoritative_project',['M04-S01']);(self.root/'a.md').unlink()
  self.assertEqual(context(self.root,'M04-S01','devflow-engineering-specify')['status'],'CONTEXT_INCOMPLETE')
 def test_budget_fails_required(self):
  self.mk('a.md','x'*100);add_task(self.root,'M04-S01');add_source(self.root,'a.md','authoritative_project',['M04-S01'])
  self.assertEqual(context(self.root,'M04-S01','devflow-engineering-specify',5)['status'],'CONTEXT_INCOMPLETE')
 def test_change_stale(self):
  self.mk('a.md');add_task(self.root,'M04-S01',checks=['unit']);add_source(self.root,'a.md','source_code',['M04-S01']);self.mk('a.md','changed')
  self.assertEqual(context(self.root,'M04-S01','devflow-engineering-design')['status'],'CONTEXT_INCOMPLETE')
  self.assertEqual(gate(self.root,'M04-S01')['status'],'BLOCKED')
 def test_pass_evidence_constraints(self):
  add_task(self.root,'M04-S01',checks=['unit'])
  with self.assertRaises(ContractError):evidence(self.root,'M04-S01','unit','PASS')
  evidence(self.root,'M04-S01','unit','PASS','fake-command',0,revision='HEAD')
  self.assertEqual(gate(self.root,'M04-S01')['status'],'BLOCKED')
  run_check(self.root,'M04-S01','unit',[sys.executable,'-c','print(1)'])
  self.assertEqual(gate(self.root,'M04-S01')['status'],'PASS')
 def test_dependency_blocks(self):
  add_task(self.root,'M03-S01',checks=['unit']);add_task(self.root,'M04-S01',prerequisites=['M03-S01'],checks=['unit']);run_check(self.root,'M04-S01','unit',[sys.executable,'-c','print(1)'])
  self.assertEqual(gate(self.root,'M04-S01')['status'],'BLOCKED')
  run_check(self.root,'M03-S01','unit',[sys.executable,'-c','print(1)']);accept(self.root,'M03-S01')
  self.assertEqual(gate(self.root,'M04-S01')['status'],'PASS')
 def test_no_checks_no_pass(self):
  add_task(self.root,'M04-S01');self.assertEqual(gate(self.root,'M04-S01')['status'],'BLOCKED')
 def test_bad_path(self):
  self.mk('a.md');add_task(self.root,'M04-S01')
  with self.assertRaises(ContractError):add_source(self.root,'../other','source_code',[])
 def test_unknown_skill(self):
  add_task(self.root,'M04-S01')
  with self.assertRaises(ContractError):context(self.root,'M04-S01','other')
 def test_demo_remains_blocked(self):
  with tempfile.TemporaryDirectory() as d:
   self.assertEqual(demo(Path(d))['status'],'BLOCKED')
if __name__=='__main__':unittest.main()
