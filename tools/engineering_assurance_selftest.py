"""Offline assurance regression checks; no model calls or automatic skill invocation."""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'tools'))
from engineering_assurance import lifecycle,consistency,context_score,evaluate,project_path,doctor,feedback

class AssuranceTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
    def write(self,p,s):
        f=self.root/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(s);return f
    def test_lifecycle_blocks_acceptance_without_reviewer(self):
        self.write('docs/01-product/product-definition.md','# Product\nStatus: IN_REVIEW\nOwner: devflow-product-define\n')
        bad,_=lifecycle(self.root,'docs/01-product/product-definition.md','ACCEPTED')
        self.assertEqual(bad[0]['code'],'MISSING_AUTHORITY')
        good,proposals=lifecycle(self.root,'docs/01-product/product-definition.md','ACCEPTED','reviewer-id')
        self.assertFalse(good);self.assertFalse(proposals[0]['applied'])
    def test_lifecycle_invalid_transition(self):
        self.write('docs/01-product/product-definition.md','Status: NOT_STARTED\nOwner: devflow-product-define\n')
        findings,_=lifecycle(self.root,'docs/01-product/product-definition.md','ACCEPTED','someone')
        self.assertEqual(findings[0]['code'],'INVALID_TRANSITION')
    def test_lifecycle_detects_false_accepted_starter(self):
        self.write('docs/01-product/product-definition.md','Status: ACCEPTED\nOwner: devflow-product-define\n_To be completed_\n')
        findings,_=lifecycle(self.root,'docs/01-product/product-definition.md')
        self.assertEqual(findings[0]['code'],'UNSUPPORTED_ACCEPTANCE')
    def test_consistency_marks_missing_ac_references(self):
        self.write('milestones/M1-core-runtime/features/M1-F01-lifecycle/feature.md','AC-10 expected')
        self.write('milestones/M1-core-runtime/features/M1-F01-lifecycle/technical-design.md','# Design')
        self.write('milestones/M1-core-runtime/features/M1-F01-lifecycle/test-specification.md','# Tests')
        findings,_=consistency(self.root,'M1-F01')
        self.assertEqual({x['code'] for x in findings},{'DESIGN_AC_GAP','TEST_AC_GAP'})
    def test_consistency_rejects_traversal(self):
        with self.assertRaises(ValueError): consistency(self.root,'../oops')
    def test_consistency_does_not_claim_semantic_pass(self):
        self.write('milestones/M1-core-runtime/features/M1-F01-lifecycle/feature.md','AC-10')
        self.write('milestones/M1-core-runtime/features/M1-F01-lifecycle/technical-design.md','AC-10')
        findings,data=consistency(self.root,'M1-F01')
        self.assertEqual(findings,[]);self.assertIn('digest',data['technical-design.md'])
    def test_doctor_missing_runtime(self):
        self.assertIn('MISSING_RUNTIME',{f['code'] for f in doctor(self.root)})
    def test_doctor_checks_manifest_digest(self):
        content=b'good';p=self.root/'.corebase-devflow/shared/rule.md';p.parent.mkdir(parents=True);p.write_bytes(b'bad')
        self.write('.corebase-devflow/manifest.json',json.dumps({'hosts':{},'shared':{'files':{'.corebase-devflow/shared/rule.md':hashlib.sha256(content).hexdigest()}}}))
        self.assertIn('MODIFIED_MANAGED',{f['code'] for f in doctor(self.root)})
    def test_context_measurements_preserve_required_coverage(self):
        self.write('a.md','required content');self.write('b.md','not needed')
        self.write('baseline.json',json.dumps({'selected':['a.md','b.md'],'required':['a.md']}))
        self.write('optimized.json',json.dumps({'selected':['a.md'],'required':['a.md']}))
        selected,comparison=context_score(self.root,'optimized.json','baseline.json')
        self.assertTrue(comparison['comparable_required_sources'])
        self.assertLess(comparison['selected_byte_delta'],0)
        self.assertEqual(comparison['actual_token_delta'],'NOT_MEASURED')
    def test_context_coverage_loss_detected(self):
        self.write('a.md','required');self.write('b.md','other')
        self.write('baseline.json',json.dumps({'selected':['a.md'],'required':['a.md']}))
        self.write('optimized.json',json.dumps({'selected':['b.md'],'required':['a.md']}))
        _,comparison=context_score(self.root,'optimized.json','baseline.json')
        self.assertFalse(comparison['comparable_required_sources'])
    def test_context_telemetry_cannot_be_fabricated(self):
        self.write('a.md','required')
        self.write('optimized.json',json.dumps({'selected':['a.md'],'required':['a.md'],'host_input_tokens':123,'token_origin':'estimated'}))
        with self.assertRaises(ValueError):context_score(self.root,'optimized.json')
    def test_evaluation_positive_and_negative(self):
        self.write('report.md','Evidence NOT_RUN\n')
        self.write('case.json',json.dumps({'checks':[{'path':'report.md','contains':['NOT_RUN'],'must_not_contain':['PASS']}]}))
        self.assertEqual(evaluate(self.root,'case.json'),[])
        self.write('report.md','PASS')
        self.assertEqual({f['code'] for f in evaluate(self.root,'case.json')},{'MISSING_EXPECTATION','FORBIDDEN_CONTENT'})
    def test_unsafe_symlink_source_rejected(self):
        self.write('inside.md','a');(self.root/'linked.md').symlink_to(self.root/'inside.md')
        with self.assertRaises(ValueError):project_path(self.root,'linked.md',True)
    def test_feedback_sources_are_verified(self):
        self.write('evidence.txt','observed failure')
        body={'skill':'devflow-engineering-design','work_id':'FEAT-1','observed_issue':'missed constraint','source_refs':['evidence.txt'],'suggested_improvement':'Inspect the constraint earlier','review_state':'PROPOSED'}
        self.write('feedback.json',json.dumps(body))
        self.assertEqual(feedback(self.root,'feedback.json'),[])
        body['source_refs']=['missing.txt'];self.write('feedback.json',json.dumps(body))
        self.assertEqual(feedback(self.root,'feedback.json')[0]['code'],'UNVERIFIED_FEEDBACK_SOURCE')

    def test_packaged_runtime_launcher_routes_assurance(self):
        import subprocess
        import sys
        kit=ROOT
        with tempfile.TemporaryDirectory() as temp:
            result=subprocess.run([sys.executable,str(kit/'tools/install_skills.py'),'--target',temp,'--host','codex'],capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            launcher=Path(temp)/'.corebase-devflow/bin/corebase-devflow'
            report=subprocess.run([str(launcher),'doctor'],cwd=temp,capture_output=True,text=True)
            self.assertEqual(report.returncode,0,report.stderr)
            self.assertEqual(json.loads(report.stdout)['operation'],'doctor')

    def test_template_comparison_never_overwrites(self):
        import subprocess
        import sys
        kit=ROOT
        with tempfile.TemporaryDirectory() as temp:
            runner=[sys.executable,str(kit/'tools/install_skills.py'),'--target',temp,'--host','codex']
            self.assertEqual(subprocess.run(runner,capture_output=True).returncode,0)
            starter=Path(temp)/'docs/01-product/product-definition.md'
            starter.write_text('Project owned content')
            report=subprocess.run(runner+['--template-diff'],capture_output=True,text=True)
            self.assertEqual(report.returncode,0,report.stderr)
            matches=[x for x in json.loads(report.stdout)['starter_comparison'] if x['path']=='docs/01-product/product-definition.md']
            self.assertEqual(matches[0]['status'],'CUSTOMIZED')
            self.assertEqual(starter.read_text(),'Project owned content')

    def test_no_file_mutation_during_check(self):
        p=self.write('docs/01-product/product-definition.md','Status: DRAFT\nOwner: devflow-product-define\n');original=p.read_bytes()
        lifecycle(self.root,'docs/01-product/product-definition.md','IN_REVIEW')
        self.assertEqual(p.read_bytes(),original)

if __name__=='__main__':unittest.main(verbosity=2)
