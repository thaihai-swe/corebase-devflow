"""Regression scenarios for roadmap workflow, living specs and scoped assembly."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
import sys
RUNTIME = Path(__file__).resolve().parent
sys.path[:0] = [str(RUNTIME), str(RUNTIME / 'context_harness'), str(RUNTIME / 'validators'), str(RUNTIME / 'assurance')]
from roadmap import route, delta_review, convergence
from living_specs import SRS
from context_handoff_auto import create_handoff, auto_reuse
from cli import assemble_context
KIT = RUNTIME.parent
SPECIFY = 'devflow-engineering-specify'
DESIGN = 'devflow-engineering-design'
EXCLUSIONS = ['architecture_constraints', 'existing_code_and_tests']

class RoadmapTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(); self.addCleanup(temp.cleanup)
        self.project = Path(temp.name)
        self.work = self.project / 'artifacts/FEAT-001-example'
        self.work.mkdir(parents=True)
        self.req = self.work / 'requirements.md'
        self.req.write_text('# FEAT-001\n\n## Work identity and scope\nFilter transactions.\n\n## Behavioral specification\nREQ-001 AC-001 Filter visible entries.\n', encoding='utf-8')
        self.srs = self.project / SRS
        self.srs.parent.mkdir(parents=True)
        self.srs.write_text('# SRS\n\n## Functional Requirements (required)\n\n- REQ-001: Filter 90 days.\n- REQ-002: Enforce ownership.\n', encoding='utf-8')

    def digest(self, path):
        return 'sha256:' + hashlib.sha256(path.read_bytes()).hexdigest()

    def delta(self, changes=None):
        return {'schema':'devflow-requirement-delta-v1','work_id':'FEAT-001','base_digest':self.digest(self.srs),
                'changes': changes if changes is not None else [{'requirement_id':'REQ-001','operation':'modify','before':'- REQ-001: Filter 90 days.','after':'- REQ-001: Filter 12 months.','reason':'Approved scope must be reviewed','affected_refs':[]}]}

    def write_delta(self, value):
        self.req.write_text(self.req.read_text()+'\n```devflow-requirement-delta-json\n'+json.dumps(value)+'\n```\n')

    def test_preflight_exposes_valid_omission(self):
        from workflow import preflight
        declaration = {'technical-design.md': {'reason': 'Existing design', 'source_refs': [SRS]}}
        self.req.write_text(self.req.read_text() + '\n```devflow-stage-applicability-json\n' + json.dumps(declaration) + '\n```\n')
        result = preflight(self.project, 'FEAT-001', 'quick')
        stage = next(x for x in result['artifacts'] if x['artifact'].endswith('technical-design.md'))
        self.assertEqual(stage['applicability'], 'OMISSION_DECLARED_AS_CHECKED')
        self.assertEqual(stage['state'], 'MISSING')
        self.assertEqual(result['approval'], 'NOT_EVALUATED')

    def test_omission_is_atomic_and_duplicate_keys_rejected(self):
        from validate_artifacts import stage_omissions, check
        valid = {'reason': 'Existing design', 'source_refs': [SRS]}
        invalid = dict(valid, source_refs=['../outside'])
        declaration = {'technical-design.md': valid, 'test-specification.md': invalid}
        block = '\n```devflow-stage-applicability-json\n' + json.dumps(declaration) + '\n```\n'
        self.req.write_text(self.req.read_text() + block)
        findings = check(self.project, 'FEAT-001')
        self.assertTrue(any(f['level'] == 'WARNING' and f['path'].endswith('technical-design.md') for f in findings))
        item = json.dumps(valid)
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            stage_omissions(self.project, '```devflow-stage-applicability-json\n{"technical-design.md":'+item+',"technical-design.md":'+item+'}\n```')

    def test_direct_symbol_batch(self):
        from cli import direct_sources
        (self.project / 'example.py').write_text('def first():\n    return 1\n\ndef second():\n    return 2\n')
        result = direct_sources(KIT, self.project, file='example.py', symbols=['first', 'second'])
        self.assertEqual(len(result['sources']), 2)
        with self.assertRaises(ValueError):
            direct_sources(KIT, self.project, policy='workflow-and-handoffs.md', symbols=['first'])

    def test_quick_route(self):
        r=route('quick'); self.assertEqual(len(r['skills']),3); self.assertFalse(r['next_skill_auto_invoked'])

    def test_high_risk_escalation(self):
        self.assertEqual(route('quick',['security'])['recommended'],'high-risk')
        self.assertEqual(route('full',['security'])['recommended'],'full')

    def test_delta_preview_and_manual_reconciliation(self):
        old=self.srs.read_bytes(); self.write_delta(self.delta())
        r=delta_review(self.project,'FEAT-001')
        self.assertEqual(r['status'],'PREVIEW_ONLY'); self.assertIn('+\u002d REQ-001: Filter 12 months.',r['diff']); self.assertEqual(old,self.srs.read_bytes())
        self.srs.write_bytes(old.replace(b'90 days',b'12 months'))
        self.assertEqual(delta_review(self.project,'FEAT-001')['status'],'STALE_BASE')
        self.assertEqual(delta_review(self.project,'FEAT-001',r['target_digest'])['status'],'MATCHES_PREVIEW_AS_CHECKED')

    def test_add_remove(self):
        self.write_delta(self.delta([{'requirement_id':'REQ-003','operation':'add','before':None,'after':'- REQ-003: Audit requests.','reason':'Audit','affected_refs':[]},
            {'requirement_id':'REQ-002','operation':'remove','before':'- REQ-002: Enforce ownership.','after':None,'reason':'Example only; actual changes need review','affected_refs':[]}]))
        r=delta_review(self.project,'FEAT-001'); self.assertIn('+- REQ-003',r['diff']); self.assertIn('-- REQ-002',r['diff'])

    def test_default_srs_table_add_modify(self):
        old = '| REQ-001 | Filter | 90 days | Source | AC-001 | DRAFT |'
        new = '| REQ-001 | Filter | 12 months | Source | AC-001 | DRAFT |'
        self.srs.write_text('# SRS\n\n## Functional Requirements (required)\n\n| Requirement ID | Scope / trigger | Observable behavior | Source / revision | Acceptance reference | Status |\n|---|---|---|---|---|---|\n'+old+'\n')
        self.write_delta(self.delta([{'requirement_id':'REQ-001','operation':'modify','before':old,'after':new,'reason':'Extend range','affected_refs':[]}, {'requirement_id':'REQ-003','operation':'add','before':None,'after':'| REQ-003 | Audit | Record events | Source | AC-003 | DRAFT |','reason':'Add audit','affected_refs':[]}]))
        r=delta_review(self.project,'FEAT-001'); self.assertIn('+'+new,r['diff']); self.assertIn('+| REQ-003',r['diff'])

    def test_assembly_starter_heading_never_ready(self):
        self.req.write_text('# Requirements\nStatus: NOT_STARTED\n\n## Behavioral specification\nPlaceholder starter.\n')
        create_handoff(KIT,self.project,SPECIFY,'FEAT-001')
        r=assemble_context(KIT,self.project,'FEAT-001',DESIGN,SPECIFY,EXCLUSIONS, detail_selectors=[('heading','work_requirements=Behavioral specification'),('heading','acceptance_criteria=Behavioral specification')])
        self.assertEqual(r['status'],'REVIEW_REQUIRED')

    def test_duplicate_id_rejected(self):
        self.srs.write_text(self.srs.read_text()+'- REQ-001: Another declaration.\n')
        self.write_delta(self.delta())
        with self.assertRaisesRegex(ValueError,'ambiguous'): delta_review(self.project,'FEAT-001')

    def test_path_escape_rejected(self):
        d=self.delta(); d['changes'][0]['affected_refs']=['../outside']; self.write_delta(d)
        with self.assertRaises(ValueError): delta_review(self.project,'FEAT-001')

    def test_validator_detects_invalid_delta(self):
        from validate_artifacts import check
        d=self.delta(); d['changes'][0]['after']='- REQ-002: Invalid ID.'; self.write_delta(d)
        self.assertTrue(any(f['level']=='ERROR' and 'requirement delta' in f['message'] for f in check(self.project,'FEAT-001')))

    def test_convergence_never_approves_incomplete_work(self):
        r=convergence(self.project,'FEAT-001'); self.assertEqual(r['status'],'REVIEW_REQUIRED'); self.assertFalse(r['tests_executed']); self.assertEqual(r['approval'],'NOT_EVALUATED')

    def test_assemble_deduplicates_shared_input(self):
        create_handoff(KIT,self.project,SPECIFY,'FEAT-001')
        r=assemble_context(KIT,self.project,'FEAT-001',DESIGN,SPECIFY,EXCLUSIONS,
                           detail_selectors=[('heading','work_requirements=Behavioral specification'),('heading','acceptance_criteria=Behavioral specification')])
        self.assertEqual(r['status'],'STRUCTURALLY_READY'); self.assertEqual(len(r['retrieval']['sources']),1)
        self.assertEqual(len(r['retrieval']['deduplicated']),1); self.assertFalse(r['prior_skill_instructions_included'])

    def test_assemble_stale_even_if_host_claims_context(self):
        create_handoff(KIT,self.project,SPECIFY,'FEAT-001'); self.req.write_text(self.req.read_text()+'Changed.\n')
        r=assemble_context(KIT,self.project,'FEAT-001',DESIGN,SPECIFY,EXCLUSIONS,host_context=True)
        self.assertEqual(r['status'],'REVIEW_REQUIRED'); self.assertFalse(r['reuse_plan']['conversation_reuse']['may_suppress_required_retrieval'])

    def test_assemble_incomplete_excerpt(self):
        self.req.write_text(self.req.read_text()+'\n'.join('Scoped line '+str(i) for i in range(100))+'\n')
        create_handoff(KIT,self.project,SPECIFY,'FEAT-001')
        r=assemble_context(KIT,self.project,'FEAT-001',DESIGN,SPECIFY,EXCLUSIONS,preferences={'max_excerpt_lines':2})
        self.assertEqual(r['status'],'REVIEW_REQUIRED')

    def test_changed_source_plan_rejected(self):
        plan={'work_id':'FEAT-001','selected_skill':SPECIFY,'material_sources':[{'path':SRS,'role':'governing_requirements','revision_or_digest':self.digest(self.srs)}]}
        self.srs.write_text(self.srs.read_text()+'Changed.\n')
        with self.assertRaisesRegex(ValueError,'changed since'): create_handoff(KIT,self.project,SPECIFY,'FEAT-001',source_plan=plan)

    def test_implementation_assembly_projects_selected_task(self):
        import copy
        from tasks.schema import parse, dump
        plan = self.work / 'implementation-tasks.yaml'
        raw = (KIT / 'skills/devflow-development-tasks/templates/implementation-tasks.yaml').read_bytes()
        data = parse(raw)
        data['tasks'][0]['title'] = 'Selected task'
        data['tasks'][0]['spec']['objective'] = 'Implement selected behavior'
        second = copy.deepcopy(data['tasks'][0]); second['id'] = 'T002'; second['title'] = 'Unrelated task'
        data['tasks'].append(second)
        plan.write_bytes(dump(data))
        tests = self.work / 'test-specification.md'; tests.write_text('# Tests\n\n- TEST-001: Check visible entries.\n')
        create_handoff(KIT,self.project,'devflow-development-tasks','FEAT-001')
        bindings=['implementation_tasks='+plan.relative_to(self.project).as_posix()]
        kwargs=dict(not_applicable=['relevant_design','quality_gates'],source_bindings=bindings,objective='Implement the selected task')
        no_task=assemble_context(KIT,self.project,'FEAT-001','devflow-development-implement','devflow-development-tasks',**kwargs)
        self.assertEqual(no_task['status'],'REVIEW_REQUIRED'); self.assertTrue(no_task['assembly_blockers'])
        r=assemble_context(KIT,self.project,'FEAT-001','devflow-development-implement','devflow-development-tasks',task_id='T001',**kwargs)
        self.assertEqual(r['task_context']['title'],'Selected task')
        self.assertNotIn('Unrelated task',json.dumps(r))
        self.assertEqual(r['status'],'REVIEW_REQUIRED') # NOT_APPROVED plan cannot be treated as ready.
        self.assertFalse(any(x['path'].endswith('implementation-tasks.yaml') for x in r['retrieval']['sources']))
        decision = next(x for x in r['reuse_plan']['decisions'] if x['role']=='approved_or_authorized_task')
        self.assertEqual(decision['sources'][0]['state'],'CURRENT_USER_REQUEST')
        self.assertEqual(r['approval'],'NOT_EVALUATED')

    def test_context_comparison_from_actual_scoped_retrieval(self):
        from cli import retrieve_sources
        sys.path.insert(0,str(KIT/'tools'))
        from assess_quality import compare_context_strategies
        original=self.req.read_text()+'\n## Other history\n'+('Unrelated history.\n'*30)
        self.req.write_text(original)
        retrieved=retrieve_sources(self.project,[{'path':self.req.relative_to(self.project).as_posix(),'heading':'Behavioral specification','reason':'Scoped task requirement'}])
        self.assertEqual(retrieved['status'],'RETRIEVED')
        snippet='\n'.join(line['text'] for line in retrieved['sources'][0]['excerpt']['lines'])
        self.assertIn(snippet,original)
        full={'source_id':'requirements','excerpt':original}
        scoped={'source_id':'requirements','excerpt':snippet}
        fixture={'tasks':[{'id':'FEAT-001','sources':[{'id':'requirements','content':original,'required':True,'required_fragments':['AC-001 Filter visible entries.']}], 'strategies':{'full_document':[full,full], 'progressive':[full], 'scoped':[scoped]}}]}
        r=compare_context_strategies(fixture)['results'][0]
        self.assertTrue(r['strategies']['scoped']['coverage_sufficient'])
        self.assertLess(r['strategies']['scoped']['selected_excerpt_bytes'],r['strategies']['progressive']['selected_excerpt_bytes'])
        self.assertEqual(r['token_comparison']['status'],'NOT_MEASURED')

    def test_convergence_missing_requirements_is_review(self):
        self.req.unlink()
        r=convergence(self.project,'FEAT-001'); self.assertEqual(r['status'],'REVIEW_REQUIRED'); self.assertEqual(r['requirement_delta_status'],'REVIEW_REQUIRED')

    def test_receipt_symlink_parent_rejected(self):
        create_handoff(KIT,self.project,SPECIFY,'FEAT-001')
        parent=self.project/'.corebase-devflow/cache/handoffs/FEAT-001'; moved=parent.with_name('moved'); parent.rename(moved); parent.symlink_to(moved,target_is_directory=True)
        with self.assertRaisesRegex(ValueError,'Symlink'): auto_reuse(KIT,self.project,'FEAT-001',DESIGN,SPECIFY,EXCLUSIONS)

    def test_fresh_assembly_without_receipt(self):
        r=assemble_context(KIT,self.project,'FEAT-001',DESIGN,None,EXCLUSIONS,
                           detail_selectors=[('heading','work_requirements=Behavioral specification'),('heading','acceptance_criteria=Behavioral specification')])
        self.assertEqual(r['status'],'STRUCTURALLY_READY')
        self.assertEqual(r['reuse_plan']['context_origin'],'FRESH_CONTRACT_RESOLUTION')
        self.assertEqual(r['reuse_plan']['reuse_reference_count'],0)
        self.assertEqual(len(r['retrieval']['sources']),1)
        self.assertFalse((self.project/'.corebase-devflow').exists())
        self.assertEqual(r['approval'],'NOT_EVALUATED')

    def test_fresh_assembly_conditional_not_inferred(self):
        p=self.work/'technical-design.md'; p.write_text('# Design\nExisting design.\n')
        r=auto_reuse(KIT,self.project,'FEAT-001','devflow-development-tasks',None)
        d={i['role']:i for i in r['decisions']}
        self.assertEqual(d['technical_design']['decision'],'BLOCK')
        self.assertEqual(r['status'],'REVIEW_REQUIRED')

    def test_fresh_assembly_missing_required_source(self):
        self.req.unlink()
        r=assemble_context(KIT,self.project,'FEAT-001',DESIGN,None,EXCLUSIONS)
        self.assertEqual(r['status'],'REVIEW_REQUIRED')
        self.assertFalse(r['reuse_plan']['reuse_reference_count'])

    def test_named_missing_receipt_does_not_fall_back(self):
        with self.assertRaisesRegex(ValueError,'No readable derived handoff'):
            assemble_context(KIT,self.project,'FEAT-001',DESIGN,SPECIFY,EXCLUSIONS)

    def test_compact_response_preserves_numbered_text_and_blockers(self):
        from context_sources import present
        original = {'status':'REVIEW_REQUIRED', 'blockers':['Missing evidence'],
                    'excerpt':{'lines':[{'line':i,'text':'Example text '+str(i)} for i in range(1,21)], 'sha256':'abc'}}
        full, f = present(original)
        compact, c = present(original, compact=True)
        self.assertEqual(compact.pop('excerpt_line_encoding'), 'number-text-pairs-v1')
        self.assertLess(len(c.encode()), len(f.encode()))
        compact['excerpt']['lines'] = [dict(line=n,text=t) for n,t in compact['excerpt']['lines']]
        self.assertEqual(compact, full)
        self.assertEqual(original['excerpt']['lines'][0]['line'], 1)

    def test_compact_response_still_respects_budget(self):
        from context_sources import present
        value = {'status':'RETRIEVED','lines':[{'line':i,'text':'x'*300} for i in range(20)]}
        result, _ = present(value, 2048, compact=True)
        self.assertEqual(result['status'],'PARTIAL')
        self.assertFalse(result['mandatory_context_complete'])

    def test_direct_artifact_batch(self):
        from cli import direct_sources
        self.req.write_text('# Requirements\n\n- REQ-001: Filter entries.\n- AC-001: Enforce ownership.\n')
        result = direct_sources(KIT,self.project,file=self.req.relative_to(self.project).as_posix(),ids=['REQ-001','AC-001'])
        self.assertEqual(result['status'],'RETRIEVED')
        self.assertEqual(len(result['sources']),2)
        self.assertEqual(result['sources'][0]['excerpt']['lines'][0]['text'],'- REQ-001: Filter entries.')

    def test_policy_selection_and_path_protection(self):
        from cli import direct_sources
        result = direct_sources(KIT,self.project,policy='workflow-and-handoffs.md',headings=['Cross-skill context reuse boundary'])
        self.assertEqual(result['status'],'RETRIEVED')
        self.assertEqual(result['source_scope'],'KIT_SHARED_POLICY')
        with self.assertRaises(ValueError): direct_sources(KIT,self.project,policy='../README.md',headings=['README'])
        with self.assertRaises(ValueError): direct_sources(KIT,self.project,file='abc.md',policy='workflow-and-handoffs.md',headings=['Example'])

    def test_merged_ranges_obey_aggregate_budget(self):
        from cli import retrieve_sources
        target = self.project/'data.txt'
        target.write_text('\n'.join('line '+str(i)+' '+('x'*180) for i in range(20)))
        r = retrieve_sources(self.project,[{'path':'data.txt','start_line':1,'lines':4,'reason':'first'},
                      {'path':'data.txt','start_line':3,'lines':4,'reason':'second'}], {'max_context_bytes':1024})
        self.assertEqual(r['status'],'PARTIAL')
        self.assertLessEqual(r['selected_excerpt_bytes'],1024)
        self.assertFalse(r['mandatory_context_complete'])

if __name__=='__main__': unittest.main()
