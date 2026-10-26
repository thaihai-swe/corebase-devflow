import tempfile,unittest
from pathlib import Path
from specharness.engine import init,add_task,add_source,gate,ContractError,run_check
from specharness.governance import require_reviews
from specharness.assurance import approve
from specharness.workflow import transition

class FinalProductTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);init(self.root)
 def tearDown(self):self.tmp.cleanup()
 def test_required_review_blocks(self):
  add_task(self.root,'ITEM01',checks=['unit']);require_reviews(self.root,'ITEM01',['spec']);self.assertIn('Missing required review',str(gate(self.root,'ITEM01')['problems']))
 def test_stale_review_blocks(self):
  (self.root/'req.md').write_text('A');add_source(self.root,'req.md','authoritative_project',['ITEM01']);add_task(self.root,'ITEM01',checks=['unit']);require_reviews(self.root,'ITEM01',['spec']);approve(self.root,'ITEM01','spec','reviewer','reviewer','reviewed');(self.root/'req.md').write_text('B');self.assertIn('Stale review',str(gate(self.root,'ITEM01')['problems']))
 def test_transition_requires_recorded_review(self):
  add_task(self.root,'ITEM01',checks=['unit']);transition(self.root,'ITEM01','SPECIFYING');transition(self.root,'ITEM01','SPEC_REVIEW');
  with self.assertRaises(ContractError):transition(self.root,'ITEM01','SPEC_APPROVED','reviewer','approved')
 def test_transition_with_review(self):
  add_task(self.root,'ITEM01',checks=['unit']);approve(self.root,'ITEM01','spec','alice','reviewer','reviewed');transition(self.root,'ITEM01','SPECIFYING');transition(self.root,'ITEM01','SPEC_REVIEW');self.assertEqual(transition(self.root,'ITEM01','SPEC_APPROVED','alice','reviewed')['status'],'OK')

if __name__=='__main__':unittest.main()
