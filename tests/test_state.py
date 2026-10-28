from unittest.mock import patch

from test_harness import ProjectCase
from specharness import engine
from specharness.knowledge_engine import remember, recall
from specharness.state import ContractError, load, save, within


class StateTests(ProjectCase):
    def test_dependency_cycle_is_rejected(self):
        engine.link(self.root,'REQ-1','AC-1','derives_from')
        with self.assertRaises(ContractError):engine.link(self.root,'AC-1','REQ-1','depends_on')
        self.assertEqual(len(load(self.root)['links']),1)

    def test_invalidation_propagates_and_clears_acceptance(self):
        self.task(legacy=True)
        db=load(self.root);db['tasks']['FEAT-01'].update(state='ACCEPTED',accepted=True)
        save(self.root,db)
        engine.link(self.root,'REQ-1','AC-1','derives_from')
        engine.link(self.root,'AC-1','FEAT-01','implements')
        result=engine.invalidate(self.root,'REQ-1')
        self.assertEqual(result['affected'],['AC-1','FEAT-01'])
        self.assertFalse(load(self.root)['tasks']['FEAT-01']['accepted'])

    def test_failed_atomic_replace_preserves_state(self):
        before=(self.root/'.devflow/project.json').read_bytes()
        db=load(self.root);db['new']='value'
        with patch('specharness.state.os.replace',side_effect=OSError('simulated write failure')):
            with self.assertRaises(OSError):save(self.root,db)
        self.assertEqual((self.root/'.devflow/project.json').read_bytes(),before)
        self.assertEqual(list((self.root/'.devflow').glob('.project-*.tmp')),[])

    def test_paths_and_outside_symlinks_are_rejected(self):
        with self.assertRaises(ContractError):within(self.root,'../outside')
        (self.root/'outside').symlink_to(self.root.parent,target_is_directory=True)
        with self.assertRaises(ContractError):within(self.root,'outside/file')

    def test_exact_key_knowledge_recall_still_detects_staleness(self):
        self.write('source.md','original')
        remember(self.root,'rule','source.md','Use the API','alice')
        self.assertEqual(recall(self.root,'rule')['status'],'CURRENT')
        self.write('source.md','changed')
        self.assertEqual(recall(self.root,'rule')['status'],'STALE')
