import unittest,tempfile
from pathlib import Path
from specharness.engine import init,add_source,add_task,ContractError
from specharness.session import compile_delta
from specharness.assurance import approve,audit,migration_scan
from specharness.host import plan

class UpgradeTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);init(self.root)
        (self.root/'requirements.md').write_text('Original requirements')
        add_source(self.root,'requirements.md','authoritative_project',['M04-S01'])
        add_task(self.root,'M04-S01',checks=['test'])
    def test_delta_first_then_unchanged(self):
        a=compile_delta(self.root,'M04-S01','devflow-engineering-specify')
        self.assertEqual(a['delta_status'],'CHANGED')
        b=compile_delta(self.root,'M04-S01','devflow-engineering-specify')
        self.assertEqual(b['delta_status'],'UNCHANGED')
    def test_delta_blocks_modified_required_source(self):
        compile_delta(self.root,'M04-S01','devflow-engineering-specify')
        (self.root/'requirements.md').write_text('Changed')
        result=compile_delta(self.root,'M04-S01','devflow-engineering-specify')
        self.assertEqual(result['delta_status'],'BLOCKED')
        self.assertEqual(result['status'],'CONTEXT_INCOMPLETE')
    def test_delta_required_budget(self):
        result=compile_delta(self.root,'M04-S01','devflow-engineering-specify',budget_chars=1)
        self.assertEqual(result['status'],'CONTEXT_INCOMPLETE')
    def test_record_approval_and_staleness(self):
        self.assertEqual(approve(self.root,'M04-S01','spec','alice','reviewer','checked')['status'],'RECORDED')
        (self.root/'requirements.md').write_text('Changed')
        report=audit(self.root)
        self.assertIn('Stale spec approval',str(report['issues']))
    def test_approval_requires_valid_metadata(self):
        with self.assertRaises(ContractError):approve(self.root,'M04-S01','spec','', 'reviewer','yes')
        with self.assertRaises(ContractError):approve(self.root,'M04-S01','spec','alice','unknown','yes')
    def test_migration_scan_is_nonmutating(self):
        (self.root/'kit').mkdir()
        report=migration_scan(self.root)
        self.assertIn('kit',[x['path'] for x in report['detected']])
        self.assertEqual(report['status'],'REVIEW_REQUIRED')
    def test_host_is_only_plan(self):
        self.assertFalse(plan(self.root,'codex')['validated'])
        with self.assertRaises(ContractError):plan(self.root,'unsupported')

if __name__=='__main__':unittest.main()
