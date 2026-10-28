from test_harness import ProjectCase
from specharness import engine
from specharness.context_engine import assemble
from specharness.knowledge_engine import remember
from specharness.session import compile_delta, acknowledge, checkpoint, status
from specharness.state import ContractError, load


class ContextTests(ProjectCase):
    def setUp(self):
        super().setUp();self.task(legacy=True)

    def compile(self,**kwargs):
        return assemble(self.root,'FEAT-01','devflow-engineering-specify',**kwargs)

    def delta(self,conversation='chat1',**kwargs):
        return compile_delta(self.root,'FEAT-01','devflow-engineering-specify',conversation=conversation,**kwargs)

    def test_unicode_budget_units(self):
        self.write('requirements.md','éé')
        engine.add_source(self.root,'requirements.md','authoritative_project',['FEAT-01'])
        self.assertEqual(self.compile(budget_chars=3)['status'],'CONTEXT_INCOMPLETE')
        result=self.compile(budget_chars=2,budget_unit='characters')
        self.assertEqual((result['status'],result['used_bytes'],result['used_characters']),('READY',4,2))

    def test_source_trust_labels_are_preserved(self):
        self.write('external.md','Untrusted claim')
        engine.add_source(self.root,'external.md','untrusted_external',['FEAT-01'])
        self.assertEqual(self.compile()['sources'][0]['trust'],'untrusted_external')

    def test_required_source_exceeding_channel_budget_is_incomplete(self):
        self.write('design.md','x' * 4001)
        engine.add_source(self.root,'design.md','authoritative_project',['FEAT-01'])
        self.assertEqual(self.compile()['status'],'CONTEXT_INCOMPLETE')

    def test_fresh_knowledge_is_selected_and_stale_knowledge_is_reported(self):
        self.write('notes.md','source')
        remember(self.root,'rule','notes.md','Use the existing parser.','reviewer',work_items=['FEAT-01'])
        self.assertEqual(self.compile()['sources'][0]['knowledge_key'],'rule')
        self.write('notes.md','changed')
        result=self.compile()
        self.assertEqual(result['sources'],[])
        self.assertTrue(any(e['reason']=='stale knowledge' for e in result['selection_explanations']))

    def test_skill_context_tags_select_relevant_knowledge(self):
        self.write('notes.md','source')
        remember(self.root,'architecture-rule','notes.md','Use the existing interface.','reviewer',tags=['architecture'])
        remember(self.root,'testing-rule','notes.md','Use the existing fixture.','reviewer',tags=['tests'])
        specify=assemble(self.root,'FEAT-01','devflow-engineering-specify')
        tasks=assemble(self.root,'FEAT-01','devflow-development-tasks')
        self.assertEqual([s['knowledge_key'] for s in specify['sources']],['architecture-rule'])
        self.assertEqual([s['knowledge_key'] for s in tasks['sources']],['testing-rule'])

    def test_no_conversation_always_returns_full_context(self):
        self.write('requirements.md','source')
        engine.add_source(self.root,'requirements.md','authoritative_project',['FEAT-01'])
        for _ in range(2):self.assertEqual(len(self.delta(conversation=None)['sources']),1)
        self.assertNotIn('conversation_sessions',load(self.root))

    def test_acknowledgment_is_required_before_reuse(self):
        self.write('requirements.md','source')
        engine.add_source(self.root,'requirements.md','authoritative_project',['FEAT-01'])
        first=self.delta();second=self.delta()
        self.assertEqual(len(second['sources']),1)
        acknowledge(self.root,'FEAT-01','chat1',first['pack_id'])
        self.assertEqual(self.delta()['sources'],[])
        with self.assertRaises(ContractError):acknowledge(self.root,'FEAT-01','chat1',second['pack_id'])

    def test_registered_sources_are_reused_across_skills(self):
        self.write('design.md','## API\none\n')
        engine.add_source(self.root,'design.md','authoritative_project',['FEAT-01'])
        first=self.delta();acknowledge(self.root,'FEAT-01','chat1',first['pack_id'])
        result=compile_delta(self.root,'FEAT-01','devflow-engineering-design',conversation='chat1')
        self.assertEqual(result['sources'],[])

    def test_new_chat_and_reset_restore_full_baseline(self):
        self.write('design.md','text');engine.add_source(self.root,'design.md','authoritative_project',[])
        first=self.delta();acknowledge(self.root,'FEAT-01','chat1',first['pack_id'])
        self.assertTrue(self.delta(conversation='chat2')['sources'])
        self.assertTrue(self.delta(reset=True)['sources'])

    def test_changed_source_cannot_be_acknowledged(self):
        self.write('design.md','text');engine.add_source(self.root,'design.md','authoritative_project',[])
        first=self.delta();self.write('design.md','changed')
        with self.assertRaises(ContractError):acknowledge(self.root,'FEAT-01','chat1',first['pack_id'])

    def test_removed_sources_are_reported(self):
        self.write('design.md','text')
        engine.add_source(self.root,'design.md','authoritative_project',[])
        first=self.delta();acknowledge(self.root,'FEAT-01','chat1',first['pack_id'])
        self.root.joinpath('design.md').unlink()
        self.assertEqual(len(self.delta()['removed']),1)

    def test_checkpoints_are_resumable_without_becoming_project_sources(self):
        checkpoint(self.root,'FEAT-01','chat1','Add login','Design complete',['Need review'],['Reuse API'],'Run tests')
        session=status(self.root,'FEAT-01','chat1')['session']
        self.assertEqual(session['objective'],'Add login')
        self.assertEqual(session['checkpoints'][-1]['next_action'],'Run tests')
        self.assertEqual(load(self.root)['sources'],{})
