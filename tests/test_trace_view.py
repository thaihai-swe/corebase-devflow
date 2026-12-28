import base64
import copy
import hashlib
import re
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'runtime'), str(ROOT / 'tools')]
from devflow_runtime.workflow.trace import collect, render
from example_trace import example, workspace_example
from task_support import SAMPLE_LEDGER


class TraceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.work = self.root / 'artifacts/work/FEAT-001-example'
        self.work.mkdir(parents=True)
        (self.work / 'requirements.md').write_text('REQ-001: AC-001\nAC-001: Validate.\nTEST-001: AC-001\n')

    def test_installed_interface(self):
        def run(output, expected):
            result = subprocess.run(['sh', str(ROOT / 'runtime/bin/corebase-devflow'), 'trace', 'view',
                                     '--work-id', 'FEAT-001', '--html', output, '--source', 'product.md',
                                     '--focus', 'REQ-001'], cwd=self.root, capture_output=True)
            self.assertEqual(result.returncode, expected, result.stderr)
        (self.root / 'product.md').write_text('Trace: OBJ-1 | <script>bad()</script>\nTrace: REQ-001 | title | OBJ-1\n')
        run('report.html', 0)
        page = (self.root / 'report.html').read_text()
        self.assertIn('&lt;script&gt;', page)
        scripts = re.findall(r'<script[^>]*>(.*?)</script>', page, re.S)
        self.assertEqual(len(scripts), 1)
        digest = base64.b64encode(hashlib.sha256(scripts[0].encode()).digest()).decode()
        self.assertIn(f"script-src 'sha256-{digest}'", page)
        self.assertNotIn('bad()', scripts[0])
        self.assertIn('AC-001', page)
        run('report.html', 1)
        self.assertEqual(page, (self.root / 'report.html').read_text())
        (self.root / 'alias').symlink_to(self.work)
        for path in ('alias/report.html', '../report.html', 'report.md'):
            run(path, 1)

    def test_workspace_dashboard(self):
        cmd = [sys.executable, '-m', 'devflow_runtime.workflow.trace', 'view', '--workspace', '--html', 'report.html']
        (self.work / 'implementation-tasks.json').write_text(json.dumps(SAMPLE_LEDGER))
        (self.work.parent / 'BUG-002-broken').mkdir()
        (self.work.parent / 'BUG-002-broken/implementation-tasks.json').write_text('{')
        release = self.root / 'artifacts/releases/R1'
        release.mkdir(parents=True)
        (release / 'release-readiness.md').write_text('## Operational evidence\n| <script>bad()</script> | x | y | PASS |\n')
        subprocess.run(cmd + ['--project', str(self.root)], cwd=ROOT / 'runtime', check=True, capture_output=True)
        output = (self.root / 'report.html').read_text()
        self.assertIn('Readable ledgers</dt><dd>1 / 2', output)
        self.assertIn('Verified mapped criteria</dt><dd>0/1', output)
        self.assertIn('Inconsistent · 1', output)
        self.assertIn('href="#Attention"', output)
        self.assertIn('Review required', output)
        self.assertIn('pre-release findings', output)
        self.assertNotIn('<script>bad()', output)
        for extra in ([], ['--work-id', 'FEAT-001'], ['--focus', 'REQ-001']):
            result = subprocess.run(cmd + ['--project', str(self.root)] + extra, cwd=ROOT / 'runtime', capture_output=True)
            self.assertNotEqual(result.returncode, 0)
        demo = workspace_example()
        self.assertIn(b'3 active paths mentioned', demo)
        self.assertEqual(demo, (ROOT / 'website/src/public/examples/workspace.html').read_bytes())

    def test_tracked(self):
        ledger = copy.deepcopy(SAMPLE_LEDGER)
        (self.work / 'implementation-tasks.json').write_text(json.dumps(ledger))
        graph = collect(self.root, 'FEAT-001', [])
        page = render('FEAT-001', dict(revision='UNKNOWN', working_tree='UNKNOWN'), graph, 'AC-001')
        self.assertIn(b'Canonical task ledger', render('FEAT-001', dict(revision='UNKNOWN', working_tree='UNKNOWN'), graph))
        self.assertIn(b'TEST-001', page)
        self.assertIn(b'no unique reported outcome', page)

    def test_duplicate_and_example(self):
        (self.root / 'dup.md').write_text('Trace: OBJ-1 | One\nTrace: OBJ-1 | Two\n')
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            collect(self.root, 'FEAT-001', ['dup.md'])
        output = example()
        self.assertIn(b'OBS-01 has no direct deployment', output)
        self.assertIn(b'NOT_RUN', output)
        self.assertEqual(output.count(b'<article '), 12)
        self.assertEqual(output, (ROOT / 'website/src/public/examples/payment-retry.html').read_bytes())
