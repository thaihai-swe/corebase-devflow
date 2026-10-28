import sys

from test_harness import ProjectCase
from specharness import engine
from specharness.coverage import register, report
from specharness.state import ContractError
from specharness.verification_config import confirm


class CoverageTests(ProjectCase):
    def setUp(self):
        super().setUp();self.task(legacy=True)
        self.write('spec.md','## Requirement\nBehavior.\n## Criterion\nObservable.\n## Task\nImplement.\n## Test\nCheck.\n')

    def records(self):
        for identifier,kind,anchor,check in [('REQ-1','requirement','Requirement',''),('AC-1','acceptance_criterion','Criterion',''),
                ('TASK-1','implementation_task','Task',''),('TEST-1','test_case','Test','unit')]:
            register(self.root,identifier,kind,'FEAT-01','spec.md',anchor,check)
        for parent,child,kind in [('REQ-1','AC-1','derives_from'),('AC-1','TASK-1','implements'),('AC-1','TEST-1','verifies')]:
            engine.link(self.root,parent,child,kind)

    def test_empty_report_is_advisory(self):
        result=report(self.root,'FEAT-01')
        self.assertTrue(result['advisory']);self.assertTrue(result['findings'])

    def test_coverage_gaps_do_not_change_gate_result(self):
        engine.run_check(self.root,'FEAT-01','unit',[sys.executable,'-c','pass'])
        self.assertEqual(engine.gate(self.root,'FEAT-01')['status'],'PASS')
        self.assertTrue(report(self.root,'FEAT-01')['findings'])
        self.assertEqual(engine.gate(self.root,'FEAT-01')['status'],'PASS')

    def test_linked_criteria_with_current_evidence_have_no_gaps(self):
        self.records()
        engine.run_check(self.root,'FEAT-01','unit',[sys.executable,'-c','pass'])
        self.assertEqual(report(self.root,'FEAT-01')['findings'],[])

    def test_missing_links_and_evidence_are_reported(self):
        register(self.root,'AC-1','acceptance_criterion','FEAT-01','spec.md','Criterion')
        codes={f['code'] for f in report(self.root,'FEAT-01')['findings']}
        self.assertTrue({'MISSING_IMPLEMENTATION','MISSING_TESTS','ORPHAN_CRITERION'}.issubset(codes))

    def test_source_and_input_changes_are_reported(self):
        self.records();self.write('app.py','value=1')
        command=[sys.executable,'-c','pass']
        confirm(self.root,'unit',command,'alice',['app.py'])
        engine.run_check(self.root,'FEAT-01','unit',command)
        self.write('app.py','value=2');self.write('spec.md','changed')
        codes={f['code'] for f in report(self.root,'FEAT-01')['findings']}
        self.assertTrue({'STALE_DEFINITION','STALE_EVIDENCE'}.issubset(codes))

    def test_trace_cannot_move_to_another_definition(self):
        register(self.root,'REQ-1','requirement','FEAT-01','spec.md','Requirement')
        with self.assertRaises(ContractError):register(self.root,'REQ-1','requirement','FEAT-01','spec.md','Criterion')

    def test_missing_anchor_and_unknown_check_are_rejected(self):
        with self.assertRaises(ContractError):register(self.root,'REQ-1','requirement','FEAT-01','spec.md','Missing')
        with self.assertRaises(ContractError):register(self.root,'TEST-1','test_case','FEAT-01','spec.md','Test','missing')
