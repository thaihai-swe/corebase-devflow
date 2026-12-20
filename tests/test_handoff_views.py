"""Handoff transport, freshness and recovery boundaries."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from test_context_and_slim import ROOT, run_ctx
from devflow_runtime.context.formatters import present
from devflow_runtime.context.handoff import compact_summary, create_handoff, resume_record


class HandoffViews(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.work = self.root / 'artifacts/work/FEAT-001-demo'
        self.work.mkdir(parents=True)
        (self.work / 'requirements.md').write_text('# Requirements\n')
        self.skill = 'devflow-engineering-specify'
        self.source = self.root / 'policy.md'
        self.source.write_bytes(b'original')
        self.plan = {'work_id': 'FEAT-001', 'selected_skill': self.skill, 'material_sources': [
            {'path': 'policy.md', 'role': 'policy', 'digest': 'sha256:' + hashlib.sha256(b'original').hexdigest()}]}
        self.args = ['handoff', '--project', tmp.name, '--work-id', 'FEAT-001', '--skill', self.skill]

    def receipt(self):
        return create_handoff(ROOT, self.root, self.skill, 'FEAT-001', source_plan=self.plan, persist=False)

    def test_source_drift_with_unchanged_artifact(self):
        r = self.receipt()
        r.pop('source_coverage')  # older cache
        self.source.write_bytes(b'revised')
        path = self.root / 'receipt.json'
        path.write_text(json.dumps(r))
        args = self.args + ['--resume', '--record', str(path)]
        rc, data = run_ctx(args + ['--format', 'json'])
        self.assertEqual(rc, 3)
        self.assertEqual([row['observed_state'] for row in data['source_rechecks']], ['CURRENT_AS_CHECKED', 'CHANGED'])
        rc, view = run_ctx(args)
        self.assertEqual(rc, 3)
        self.assertIn('CHANGED "policy.md"', view['raw'])
        self.assertNotIn('original', view['raw'])
        self.source.unlink()
        self.assertIn('MISSING', run_ctx(args + ['--format', 'slim'])[1]['raw'])
        self.assertEqual(run_ctx(args + ['--work-id', 'FEAT-002'])[0], 1)

    def test_conflicting_duplicate_and_legacy(self):
        r = self.receipt()
        r['source_refs'].append(dict(r['source_refs'][0], role='other', digest='sha256:'+'0'*64))
        data = resume_record(self.root, r)
        self.assertNotIn('policy.md', data['reusable_source_refs'])
        self.assertIn('other', present(data, fmt='slim')[1])
        legacy = resume_record(self.root, {'material_sources': self.plan['material_sources']})
        self.assertIn('policy.md', legacy['reusable_source_refs'])
        with self.assertRaises(ValueError):
            resume_record(self.root, dict(r, source_refs='invalid'))

    def test_conflict_survives_create_and_unsafe_path_is_not_read(self):
        self.plan['material_sources'][0]['observed_state'] = 'CONFLICTED'
        r = self.receipt()
        r['source_refs'].append(dict(r['source_refs'][0], path='../outside.md', observed_state='UNKNOWN'))
        result = resume_record(self.root, r)
        self.assertEqual([x['observed_state'] for x in result['source_rechecks'][1:]], ['CONFLICTED', 'UNKNOWN'])
        self.assertTrue(result['recheck_required'])

    def test_no_plan_no_write_and_validation_parity(self):
        args = self.args + ['--create', '--no-write']
        rc, raw = run_ctx(args)
        self.assertEqual(rc, 0)
        self.assertIn('NOT_SUPPLIED', raw['raw'])
        self.assertIn('validation=NOT_RUN', raw['raw'])
        self.assertNotIn('cache=', raw['raw'])
        self.assertFalse((self.root / '.corebase-devflow/cache/handoffs').exists())
        rc, data = run_ctx(args + ['--validate', '--format', 'json'])
        slim_rc, slim = run_ctx(args + ['--validate', '--format', 'slim'])
        self.assertEqual(rc, slim_rc)
        for finding in data['validation_findings']:
            self.assertIn(finding['severity'], slim['raw'])
        with patch('devflow_runtime.context.handoff.git_snapshot', return_value={'working_tree': 'CLEAN'}):
            self.assertTrue(resume_record(self.root, data)['recheck_required'])

    def test_overflow_redaction_and_review(self):
        r = dict(self.receipt(), status='REVIEW_REQUIRED', validation_findings=[
            {'severity': 'MUST_BLOCK', 'message': 'token = "ghp_1234567890abcdef1234567890abcdef1234"'}])
        self.assertIn('REDACTED', present(r, fmt='slim')[1])
        r['validation_findings'][0]['message'] = '界' * 4000
        for fmt in ('slim', 'json'):
            result, text = present(r, maximum=2047, fmt=fmt)
            self.assertEqual(result['status'], 'PARTIAL')
            self.assertIn('--no-write', text)
            self.assertLess(len(text.encode()), 2048)

    def test_summary_does_not_truncate_recovery(self):
        observation = {'status': 'REVIEW_REQUIRED', 'git': {'revision': 'UNKNOWN', 'working_tree': 'UNKNOWN'},
                       'items': [{'work_id': 'FEAT-001', 'path': 'artifacts/work/FEAT-001-example',
                                  'delivery_status': 'BLOCKED', 'reason': 'Check task', 'applicability': {},
                                  'blockers': ['界'*2000, 'review needed']}]}
        with patch('devflow_runtime.workflow.status.resume', return_value=observation):
            r = compact_summary(self.root, 'FEAT-001', as_prompt=True)
        self.assertEqual(r['status'], 'REVIEW_REQUIRED')
        self.assertLessEqual(len(r['summary']), 1200)
        self.assertIn('review needed', r['summary'])
        self.assertIn('workflow resume', r['continuation_prompt'])
        self.assertIn('without delta', r['continuation_prompt'])

    def test_producer_contracts(self):
        files = list(ROOT.glob('skills/*/references/procedure.md'))
        self.assertEqual(len(files), 16)
        receipts = 0
        for path in files:
            output = path.read_text().split('## Output and handoff')[1].split('## Acceptance checklist')[0]
            self.assertIn('Handoff:', output)
            if '--create' in output:
                receipts += 1
                self.assertIn('--create --validate', output)
                self.assertNotIn('--format', output)
        self.assertEqual(receipts, 7)
