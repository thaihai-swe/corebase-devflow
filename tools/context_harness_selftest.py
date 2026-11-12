"""Focused standalone offline tests for the context-aware harness.

Intentionally located in tools/: the user-provided baseline does not include tests/.
Run: python3 tools/context_harness_selftest.py
"""
from __future__ import annotations
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from context_harness import load_contract, plan, safe_file, inspect_symbol, resume
from validate_artifacts import check_context_assurance,check_change_assessment,check_verification_axes
from assess_quality import compare_context_strategies
from check_contracts import validate_contract, REQUIRED_SKILLS

KIT=HERE.parent


class ContextHarnessTests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.project=Path(self.t.name)
        (self.project/'artifacts/FEAT-001-lifecycle').mkdir(parents=True)
        (self.project/'docs').mkdir()
        (self.project/'artifacts/FEAT-001-lifecycle/requirements.md').write_text('REQ-01\nAC-01\n',encoding='utf-8')
        (self.project/'src').mkdir()
        (self.project/'src/auth.py').write_text('def expire_session():\n    return True\n',encoding='utf-8')
        self.req={'objective':'Design authentication', 'bindings':{
            'work_requirements':{'paths':['artifacts/FEAT-001-lifecycle/requirements.md'],'reason':'Governing feature scope'},
            'acceptance_criteria':{'paths':['artifacts/FEAT-001-lifecycle/requirements.md'],'reason':'Governing acceptance criteria'},
            'architecture_constraints':{'applicable':False},
            'existing_code_and_tests':{'applicable':False}}}
        self.skill='devflow-engineering-design'

    def good_plan(self):return plan(KIT,self.project,self.skill,'FEAT-001',self.req)

    def test_context_plan_required_roles(self):
        result=self.good_plan()
        self.assertEqual(result['context_assurance']['coverage_status'],'READY_AS_DECLARED')
        self.assertEqual(len(result['context_assurance']['source_decisions']),4)
        self.assertFalse(result['next_skill_auto_invoked'])

    def test_standalone_specification_needs_no_milestone_or_srs(self):
        request={'objective':'Specify FEAT-002 export behavior','bindings':{
            'governing_requirements':{'applicable':False,'reason':'No applicable project baseline exists'},
            'existing_behavior':{'applicable':False,'reason':'New standalone capability'}}}
        result=plan(KIT,self.project,'devflow-engineering-specify','FEAT-002',request)
        self.assertEqual(result['context_assurance']['coverage_status'],'READY_AS_DECLARED')
        self.assertFalse(result['next_skill_auto_invoked'])
        self.assertFalse((self.project/'artifacts/milestones').exists())

    def test_release_context_without_milestone(self):
        report=self.project/'artifacts/FEAT-001-lifecycle/verification-report.md'
        report.write_text('Observed evidence; approval NOT_APPROVED')
        request={'objective':'Review REL-001 candidate','bindings':{
            'work_verification_reports':{'paths':[report.relative_to(self.project).as_posix()]},
            'approval_record':{'applicable':False},
            'milestone_plan':{'applicable':False,'reason':'Standalone release; no milestone'}}}
        result=plan(KIT,self.project,'devflow-quality-release','REL-001',request)
        self.assertEqual(result['context_assurance']['coverage_status'],'READY_AS_DECLARED')
        request['bindings']['milestone_plan']={'applicable':True}
        result=plan(KIT,self.project,'devflow-quality-release','REL-001',request)
        self.assertEqual(result['context_assurance']['coverage_status'],'BLOCKED')

    def test_missing_mandatory_input_blocks(self):
        del self.req['bindings']['acceptance_criteria']
        self.assertEqual(plan(KIT,self.project,self.skill,'FEAT-001',self.req)['context_assurance']['coverage_status'],'BLOCKED')

    def test_conditional_unknown_blocks(self):
        del self.req['bindings']['architecture_constraints']
        self.assertEqual(plan(KIT,self.project,self.skill,'FEAT-001',self.req)['context_assurance']['coverage_status'],'BLOCKED')

    def test_conditional_applicable_requires_source(self):
        self.req['bindings']['architecture_constraints']={'applicable':True}
        self.assertEqual(plan(KIT,self.project,self.skill,'FEAT-001',self.req)['context_assurance']['coverage_status'],'BLOCKED')

    def test_reject_undeclared_input(self):
        self.req['bindings']['phantom']={'paths':['src/auth.py']}
        with self.assertRaises(ValueError): self.good_plan()

    def test_reject_path_escape(self):
        with self.assertRaises(ValueError):safe_file(self.project,'../secret.txt')
        with self.assertRaises(ValueError):safe_file(self.project,'/etc/passwd')

    def test_reject_symlink_inside_project(self):
        (self.project/'link.py').symlink_to(self.project/'src/auth.py')
        with self.assertRaises(ValueError):safe_file(self.project,'link.py')

    def test_scoped_python_symbol(self):
        result=inspect_symbol(self.project,'src/auth.py','expire_session')
        self.assertEqual(result['retrieval'],'python-ast')
        self.assertEqual(result['matches'][0]['start_line'],1)

    def test_scoped_text_fallback_not_semantic(self):
        p=self.project/'src/auth.js';p.write_text('const expireSession = () => 1;',encoding='utf-8')
        self.assertEqual(inspect_symbol(self.project,'src/auth.js','expireSession')['retrieval'],'bounded-text-fallback')

    def test_symbol_size_limit(self):
        with self.assertRaises(ValueError):inspect_symbol(self.project,'src/auth.py','expire_session',max_bytes=1)

    def test_resume_hash_fresh_but_unknown_tree(self):
        result=resume(self.project,self.good_plan())
        self.assertTrue(result['recheck_required'])
        self.assertEqual(result['source_rechecks'][0]['observed_state'],'CURRENT_AS_CHECKED')

    def test_resume_changed_digest_detected(self):
        record=self.good_plan()
        (self.project/'artifacts/FEAT-001-lifecycle/requirements.md').write_text('changed',encoding='utf-8')
        self.assertIn('CHANGED',[x['observed_state'] for x in resume(self.project,record)['source_rechecks']])

    def test_assurance_reject_unverified_ready(self):
        a=self.good_plan()['context_assurance']; a['source_decisions'][0]['state']='UNKNOWN'
        record={'producing_skill':self.skill,'output_status':'DONE_WITH_EVIDENCE'}
        findings=check_context_assurance(a,self.project,record)
        self.assertTrue(any('READY_AS_DECLARED' in msg or 'Cannot complete' in msg for _,msg in findings))

    def test_assurance_accept_verified_plan(self):
        a=self.good_plan()['context_assurance']
        findings=check_context_assurance(a,self.project,{'producing_skill':self.skill,'output_status':'PARTIAL'})
        self.assertFalse([m for level,m in findings if level=='ERROR'],findings)

    def test_assurance_stale_digest_fails(self):
        a=self.good_plan()['context_assurance'];(self.project/'artifacts/FEAT-001-lifecycle/requirements.md').write_text('changed')
        findings=check_context_assurance(a,self.project,{'producing_skill':self.skill,'output_status':'PARTIAL'})
        self.assertTrue(any('stale' in msg for _,msg in findings))

    def test_assurance_conflicting_exclusion_fails(self):
        a=self.good_plan()['context_assurance'];a['excluded_candidates']=[{'path':'artifacts/FEAT-001-lifecycle/requirements.md','reason':'not relevant'}]
        findings=check_context_assurance(a,self.project,{'producing_skill':self.skill,'output_status':'PARTIAL'})
        self.assertTrue(any('included and excluded' in msg for _,msg in findings))

    def test_change_assessment_requires_review(self):
        d={'changes':[{'change_type':'MODIFIED','identifier':'REQ-01','before_ref':'NONE','after_ref':'src/auth.py',
                       'affected_refs':[],'assessment_status':'UNKNOWN'}], 'unknown_edges':['test impact']}
        f=check_change_assessment(d,self.project,{'output_status':'DONE_WITH_EVIDENCE'})
        self.assertTrue(any('cannot declare complete' in msg for _,msg in f))

    def test_verification_two_axes_evidence(self):
        axes={'specification':{'status':'PASS','evidence_refs':[],'limitations':''},
              'engineering':{'status':'NOT_RUN','evidence_refs':[],'limitations':'Not evaluated'}}
        self.assertTrue(any('PASS axis' in msg for _,msg in check_verification_axes(axes,self.project)))

    def test_contracts_cover_all_sixteen_skills(self):
        self.assertEqual(len(REQUIRED_SKILLS),16)
        for skill in REQUIRED_SKILLS:
            c=load_contract(KIT,skill)
            self.assertEqual(validate_contract(c,skill),[],skill)
            self.assertFalse(c['handoff']['auto_invoke'])

    def test_context_benchmark_three_strategies(self):
        data={'tasks':[{'id':'T-1','sources':[{'id':'required','content':'ABCD','required':True},
            {'id':'other','content':'ZZZZ','required':False}],
            'strategies':{'full_document':[{'source_id':'required','excerpt':'ABCD'},{'source_id':'other','excerpt':'ZZZZ'}],
            'progressive':[{'source_id':'required','excerpt':'ABCD'}],
            'scoped':[{'source_id':'required','excerpt':'AB'}]}}]}
        r=compare_context_strategies(data)
        self.assertEqual(r['results'][0]['strategies']['scoped']['required_recall'],1.0)
        self.assertEqual(r['results'][0]['token_comparison']['status'],'NOT_MEASURED')

    def test_context_benchmark_missing_required_is_visible(self):
        data={'tasks':[{'id':'T-1','sources':[{'id':'r','content':'ok','required':True}],
            'strategies':{'full_document':[{'source_id':'r','excerpt':'ok'}],
            'progressive':[{'source_id':'r','excerpt':'ok'}], 'scoped':[]}}]}
        r=compare_context_strategies(data)
        self.assertFalse(r['results'][0]['strategies']['scoped']['coverage_sufficient'])

    def test_token_origin_not_accepted_without_provenance(self):
        data={'tasks':[{'id':'T-1','sources':[{'id':'r','content':'ok','required':True}],
            'strategies':{k:[{'source_id':'r','excerpt':'ok'}] for k in ('full_document','progressive','scoped')},
            'host_telemetry':{k:{'origin':'estimate','model_id':'fake','input_tokens':10} for k in ('full_document','progressive','scoped')}}]}
        with self.assertRaises(ValueError):compare_context_strategies(data)

    def test_tool_does_not_restore_host_policy_files(self):
        self.assertFalse(any((KIT/'skills'/s/'agents/openai.yaml').is_file() for s in REQUIRED_SKILLS))

if __name__=='__main__':unittest.main(verbosity=2)
