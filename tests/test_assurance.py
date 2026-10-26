import sys, tempfile, unittest
from pathlib import Path
from specharness.engine import init,add_task,add_source,link,invalidate,acknowledge_change,run_check,evidence,gate,accept,ContractError
class AssuranceTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);init(self.root)
 def tearDown(self):self.tmp.cleanup()
 def test_unverified_claim_never_passes(self):
  add_task(self.root,'S01',checks=['unit']);evidence(self.root,'S01','unit','PASS','fake',0,revision='HEAD')
  self.assertEqual(gate(self.root,'S01')['status'],'BLOCKED')
 def test_real_pass_and_fail(self):
  add_task(self.root,'S01',checks=['unit']);run_check(self.root,'S01','unit',[sys.executable,'-c','raise SystemExit(4)'])
  self.assertEqual(gate(self.root,'S01')['status'],'BLOCKED')
  run_check(self.root,'S01','unit',[sys.executable,'-c','print(1)'])
  self.assertEqual(gate(self.root,'S01')['status'],'PASS')
 def test_cycle_rejected(self):
  link(self.root,'A1','B1');link(self.root,'B1','C1')
  with self.assertRaises(ContractError):link(self.root,'C1','A1')
 def test_transitive_invalidation(self):
  add_task(self.root,'S01',checks=['unit']);add_task(self.root,'S02',checks=['unit'])
  link(self.root,'REQ1','S01');link(self.root,'S01','S02')
  run_check(self.root,'S01','unit',[sys.executable,'-c','pass']);accept(self.root,'S01')
  self.assertEqual(invalidate(self.root,'REQ1')['affected'],['S01','S02'])
  self.assertEqual(gate(self.root,'S01')['status'],'BLOCKED')
  acknowledge_change(self.root,'S01')
  self.assertEqual(gate(self.root,'S01')['status'],'BLOCKED')
 def test_evidence_source_drift(self):
  file=self.root/'req.md';file.write_text('a')
  add_task(self.root,'S01',checks=['unit']);add_source(self.root,'req.md','authoritative_project',['S01'])
  run_check(self.root,'S01','unit',[sys.executable,'-c','pass']);self.assertEqual(gate(self.root,'S01')['status'],'PASS')
  file.write_text('b');self.assertEqual(gate(self.root,'S01')['status'],'BLOCKED')
 def test_undeclared_check_rejected(self):
  add_task(self.root,'S01',checks=['unit'])
  with self.assertRaises(ContractError):run_check(self.root,'S01','other',[sys.executable,'-c','pass'])
if __name__=='__main__': unittest.main()
