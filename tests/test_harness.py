import sys
import tempfile
import unittest
from pathlib import Path

from specharness import engine
from specharness.context_engine import assemble
from specharness.state import ContractError, load, save


class ProjectCase(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        engine.init(self.root)

    def write(self, path, text):
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding='utf-8')
        return file

    def task(self, legacy=False):
        engine.add_task(self.root, 'FEAT-01', 'feature', checks=['unit'])
        if legacy:
            db = load(self.root)
            db['tasks']['FEAT-01'].pop('acceptance_policy', None)
            db['tasks']['FEAT-01']['required_approvals'] = []
            save(self.root, db)


class BaselineTests(ProjectCase):
    def test_unknown_fields_survive_mutations(self):
        db = load(self.root)
        db['extension'] = {'keep': True}
        save(self.root, db)
        self.task()
        self.assertEqual(load(self.root)['extension'], {'keep': True})

    def test_external_claim_cannot_pass_gate(self):
        self.task(legacy=True)
        engine.evidence(self.root, 'FEAT-01', 'unit', 'PASS', 'test', 0, revision='r1')
        self.assertEqual(engine.gate(self.root, 'FEAT-01')['status'], 'BLOCKED')

    def test_legacy_direct_accept_still_works(self):
        self.task(legacy=True)
        engine.run_check(self.root, 'FEAT-01', 'unit', [sys.executable, '-c', 'pass'])
        engine.accept(self.root, 'FEAT-01')
        self.assertTrue(load(self.root)['tasks']['FEAT-01']['accepted'])

    def test_new_tasks_are_strict(self):
        self.task()
        self.assertEqual(load(self.root)['tasks']['FEAT-01'].get('acceptance_policy'), 'strict_v1')

    def test_gate_rejects_initial_state_even_with_passing_evidence(self):
        self.task()
        db = load(self.root)
        db['evidence']['FEAT-01'] = {'unit': {'status': 'PASS', 'verified': True}}
        save(self.root, db)
        self.assertEqual(engine.gate(self.root, 'FEAT-01')['status'], 'BLOCKED')

    def test_context_commands_share_selection(self):
        self.task(legacy=True)
        self.write('requirements.md', 'éé')
        engine.add_source(self.root, 'requirements.md', 'authoritative_project', ['FEAT-01'])
        old = engine.context(self.root, 'FEAT-01', 'devflow-engineering-specify', 4)
        new = assemble(self.root, 'FEAT-01', 'devflow-engineering-specify', 4)
        self.assertEqual(old, new)


if __name__ == '__main__':
    unittest.main()
