import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'runtime'), str(ROOT / 'tools')]
from devflow_runtime.validators.check_cli import run_check_docs
from devflow_runtime.errors import classify_error
from evaluate_pilot import evaluate, dry_run_fixture


class KnowledgeTests(unittest.TestCase):
    def test_map(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            doc = root / 'docs/project/conventions.md'
            doc.parent.mkdir(parents=True)
            src = root / 'rule.py'
            src.write_bytes(b'pass')
            digest = 'sha256:' + hashlib.sha256(src.read_bytes()).hexdigest()
            doc.write_text(f'''---
status: ACCEPTED
approval: APPROVED
sources:
  - path: rule.py
    sha256: {digest}
---
## Standards Index
| STD1 | api/ | rule.py | a.py | VERIFIED | {digest} | change |
''')
            def graph(path='api/foo.py'):
                return run_check_docs(root, knowledge_map=True, scope=[path])['knowledge_map']
            self.assertNotIn('knowledge_map', run_check_docs(root))
            self.assertEqual(graph('api2/foo.py')['standards'], [])
            self.assertEqual(graph()['standards'][0]['use'], 'INSPECT_SOURCE')
            for state in ['CURRENT_AS_CHECKED', 'CHANGED', 'MISSING', 'UNKNOWN']:
                if state == 'CHANGED':
                    src.write_bytes(b'new')
                elif state == 'MISSING':
                    src.unlink()
                elif state == 'UNKNOWN':
                    src.symlink_to(doc)
                self.assertEqual(graph()['edges'][0]['state'], state)
                if state != 'CURRENT_AS_CHECKED':
                    self.assertEqual(graph()['standards'][0]['use'], 'REVIEW_REQUIRED')
            with self.assertRaises(ValueError):
                graph('../outside')

    def test_pilot(self):
        fixture = dry_run_fixture()
        def summary():
            return evaluate(fixture)['matched_groups'][0]['devflow']
        self.assertEqual(summary()['elapsed_ms_per_accepted_task'], 90000)
        self.assertEqual(summary()['acceptance_rate'], 0.5)
        for run in fixture['runs']:
            if run['status'] == 'INCOMPLETE':
                run['observations']['elapsed_ms'] = None
        self.assertEqual(summary()['elapsed_ms_per_accepted_task'], 'NOT_MEASURED')

    def test_error(self):
        result = classify_error(ValueError('concurrent update'), 'task')
        self.assertTrue(result['retryable'])
        self.assertFalse(result['next_skill_auto_invoked'])
        self.assertEqual(result['scope'], 'task')
