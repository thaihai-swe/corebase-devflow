import sys

from test_harness import ProjectCase
from specharness import engine
from specharness.artifacts import register, update_status
from specharness.assurance import approve
from specharness.governance import require_reviews
from specharness.policy import DELIVERY, OUTPUTS
from specharness.routes import HEADINGS
from specharness.skill_lifecycle import begin, finish
from specharness.state import ContractError, load
from specharness.verification_config import confirm
from specharness.workflow import transition


class WorkflowTests(ProjectCase):
    def setUp(self):
        super().setUp();self.task()
        self.write('request.md','# Request\nAdd a parser.\n')
        engine.add_source(self.root,'request.md','authoritative_project',['FEAT-01'])

    def output(self,index):
        kind=OUTPUTS[index];identifier='ART-'+str(index)
        record=register(self.root,kind,identifier,status='DRAFT',work_item='FEAT-01')
        self.write(record['path'],'# Artifact\n'+''.join('## '+title+'\nObserved details.\n' for title in HEADINGS[kind]))
        update_status(self.root,identifier,'DRAFT')
        return identifier

    def complete(self,index):
        invocation=begin(self.root,'devflow-'+DELIVERY[index],'FEAT-01')
        artifact=self.output(index)
        handoff='devflow-'+DELIVERY[index+1] if index+1<len(DELIVERY) else ''
        finish(self.root,invocation['id'],'READY',[artifact],handoff=handoff)
        if index in (0,1):
            stage='spec' if index==0 else 'design'
            approve(self.root,'FEAT-01',stage,'alice','reviewer','Reviewed current artifact',[artifact])
            transition(self.root,'FEAT-01','SPEC_APPROVED' if index==0 else 'DESIGN_APPROVED','alice','Review recorded')
        return artifact

    def deliver(self):
        for index in range(5):self.complete(index)
        self.write('src/app.py','value=1\n')
        self.command=[sys.executable,'-c','pass']
        confirm(self.root,'unit',self.command,'alice',['src/**/*.py'])
        engine.run_check(self.root,'FEAT-01','unit',self.command)
        self.complete(5)

    def test_complete_delivery_passes_both_acceptance_paths(self):
        self.deliver()
        self.assertEqual(engine.gate(self.root,'FEAT-01')['status'],'PASS')
        engine.accept(self.root,'FEAT-01')
        self.assertTrue(load(self.root)['tasks']['FEAT-01']['accepted'])

    def test_gate_is_read_only(self):
        self.deliver()
        before=(self.root/'.devflow/project.json').read_bytes()
        engine.gate(self.root,'FEAT-01')
        self.assertEqual(before,(self.root/'.devflow/project.json').read_bytes())

    def test_new_execution_after_review_requires_new_verification(self):
        self.deliver()
        engine.run_check(self.root,'FEAT-01','unit',self.command)
        self.assertTrue(any('Verification evidence changed' in p for p in engine.gate(self.root,'FEAT-01')['problems']))

    def test_transition_acceptance_uses_same_policy(self):
        self.deliver()
        transition(self.root,'FEAT-01','ACCEPTED')
        self.assertTrue(load(self.root)['tasks']['FEAT-01']['accepted'])

    def test_both_acceptance_paths_reject_stale_code(self):
        self.deliver();self.write('src/app.py','value=2\n')
        for action in (lambda:engine.accept(self.root,'FEAT-01'),lambda:transition(self.root,'FEAT-01','ACCEPTED')):
            with self.assertRaises(ContractError):action()
        self.assertEqual(load(self.root)['tasks']['FEAT-01']['state'],'VERIFYING')

    def test_new_reviews_and_checks_do_not_hide_stale_stage_completion(self):
        self.deliver();self.write('request.md','Changed request')
        engine.add_source(self.root,'request.md','authoritative_project',['FEAT-01'])
        for stage,artifact in [('spec','ART-0'),('design','ART-1')]:
            approve(self.root,'FEAT-01',stage,'alice','reviewer','Rechecked',[artifact])
        engine.run_check(self.root,'FEAT-01','unit',self.command)
        result=engine.gate(self.root,'FEAT-01')
        self.assertEqual(result['status'],'BLOCKED')
        self.assertTrue(any('Completed stage source declarations changed' in p for p in result['problems']))

    def test_no_required_source_blocks_entry_without_mutation(self):
        engine.add_task(self.root,'FEAT-02',checks=['unit'])
        before=load(self.root)
        with self.assertRaises(ContractError):begin(self.root,'devflow-engineering-specify','FEAT-02')
        self.assertEqual(before,load(self.root))

    def test_missing_output_blocks_exit_without_mutation(self):
        invocation=begin(self.root,'devflow-engineering-specify','FEAT-01')
        before=load(self.root)
        with self.assertRaises(ContractError):finish(self.root,invocation['id'],'READY',[])
        self.assertEqual(before,load(self.root))

    def test_missing_sections_block_exit(self):
        invocation=begin(self.root,'devflow-engineering-specify','FEAT-01')
        artifact=self.output(0)
        self.write(load(self.root)['artifacts'][artifact]['path'],'# Incomplete\n')
        with self.assertRaisesRegex(ContractError,'sections'):finish(self.root,invocation['id'],'READY',[artifact])
        self.assertEqual(load(self.root)['tasks']['FEAT-01']['state'],'SPECIFYING')

    def test_changed_request_blocks_exit_without_mutation(self):
        invocation=begin(self.root,'devflow-engineering-specify','FEAT-01');artifact=self.output(0)
        self.write('request.md','Changed behavior')
        before=load(self.root)
        with self.assertRaisesRegex(ContractError,'input changed'):finish(self.root,invocation['id'],'READY',[artifact])
        self.assertEqual(before,load(self.root))

    def test_another_work_item_cannot_review_parented_artifact(self):
        engine.add_task(self.root,'FEAT-02',checks=['unit'])
        record=register(self.root,'feature_specification','SHARED-1',parent='FEAT-02',status='DRAFT',work_item='FEAT-01')
        self.write(record['path'],'# Specification\n')
        update_status(self.root,'SHARED-1','DRAFT')
        with self.assertRaises(ContractError):approve(self.root,'FEAT-02','spec','alice','reviewer','Review',['SHARED-1'])

    def test_undeclared_handoff_does_not_close_invocation(self):
        invocation=begin(self.root,'devflow-engineering-specify','FEAT-01');artifact=self.output(0)
        with self.assertRaisesRegex(ContractError,'handoff'):
            finish(self.root,invocation['id'],'READY',[artifact],handoff='devflow-quality-release')
        self.assertEqual(load(self.root)['skill_invocations'][0]['status'],'STARTED')

    def test_output_ownership_is_enforced(self):
        invocation=begin(self.root,'devflow-engineering-specify','FEAT-01');artifact=self.output(1)
        with self.assertRaisesRegex(ContractError,'ownership'):finish(self.root,invocation['id'],'READY',[artifact])

    def test_changed_review_blocks_design_entry(self):
        artifact=self.complete(0)
        self.write(load(self.root)['artifacts'][artifact]['path'],'# Changed\n')
        before=load(self.root)
        with self.assertRaises(ContractError):begin(self.root,'devflow-engineering-design','FEAT-01')
        self.assertEqual(before,load(self.root))

    def test_review_requires_current_named_artifact(self):
        invocation=begin(self.root,'devflow-engineering-specify','FEAT-01');artifact=self.output(0)
        finish(self.root,invocation['id'],'READY',[artifact])
        with self.assertRaises(ContractError):approve(self.root,'FEAT-01','spec','alice','reviewer','Checked')
        approve(self.root,'FEAT-01','spec','alice','reviewer','Checked',[artifact])
        self.assertEqual(load(self.root)['artifacts'][artifact]['status'],'APPROVED')

    def test_manual_stage_skip_and_lightweight_entry_are_rejected(self):
        begin(self.root,'devflow-engineering-specify','FEAT-01')
        with self.assertRaises(ContractError):transition(self.root,'FEAT-01','SPEC_REVIEW')
        with self.assertRaises(ContractError):begin(self.root,'devflow-engineering-specify','FEAT-01',profile='lightweight')

    def test_custom_skill_does_not_advance_workflow(self):
        invocation=begin(self.root,'custom-review','FEAT-01')
        finish(self.root,invocation['id'],'READY')
        self.assertEqual(load(self.root)['tasks']['FEAT-01']['state'],'SELECTED')

    def test_supporting_skill_does_not_advance_workflow(self):
        invocation=begin(self.root,'devflow-system-maintain','FEAT-01')
        record=register(self.root,'harness_diagnostics','DIAG-1',status='DRAFT',work_item='FEAT-01')
        self.write(record['path'],'# Diagnostics\nNo observed failures.\n')
        finish(self.root,invocation['id'],'READY',['DIAG-1'])
        self.assertEqual(load(self.root)['tasks']['FEAT-01']['state'],'SELECTED')

    def test_required_reviews_cannot_be_removed_from_strict_task(self):
        require_reviews(self.root,'FEAT-01',[])
        self.assertEqual(set(load(self.root)['tasks']['FEAT-01']['required_approvals']),{'spec','design'})

    def test_artifact_default_path_uses_work_item_not_artifact_id(self):
        identifier=self.output(0)
        self.assertEqual(load(self.root)['artifacts'][identifier]['path'],'artifacts/FEAT-01/feature-specification.md')
