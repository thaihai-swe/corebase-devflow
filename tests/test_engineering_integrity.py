"""Cross-command freshness contract for ledger-free work."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'runtime'))
from devflow_runtime.workflow.baseline import preview
from devflow_runtime.workflow.helpers import close_check, next_step, resume


class EngineeringIntegrity(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.wid = 'BUG-001'
        work = self.base / 'artifacts/work/BUG-001-demo'
        (work / 'evidence').mkdir(parents=True)
        self.src = self.base / 'app.py'
        self.src.write_text('x=1')
        self.log = work / 'evidence/t.log'
        self.log.write_text('PASS')
        self.req = work / 'requirements.md'
        self.report = work / 'verification-report.md'
        meta = '---\nwork_id: BUG-001\nstatus: ACCEPTED\napproval: APPROVED\nsource_refs: []\nowner_skill: devflow-'
        omitted = {n: {'reason': 'Quick', 'source_refs': ['app.py']} for n in
                   ('technical-design.md', 'test-specification.md', 'implementation-tasks.json')}
        self.req.write_text(meta + '''engineering-specify
---
## Work identity and scope
Fix
## Behavioral specification
AC-001: One
## Stage applicability
```devflow-stage-applicability-json
''' + json.dumps(omitted) + '''
```
## Risks, assumptions and blockers
None
## Review and evidence status
Done
## Portable handoff
Ready''')
        self.report.write_text(meta + '''quality-verify
---
## Verification scope
Quick
## Executed evidence
| TEST-001 | AC-001 | PASS | pytest | 0 | 2026-12-01T00:00:00Z | macOS | rev1 | evidence/t.log |
## Independent assessment
Verdict: passed
Specification assessment: PASS
Engineering assessment: PASS
| AC-001 | TEST-001 | ok | PASS | ok |
## Portable handoff
Done
''')

    def blocked(self):
        self.assertEqual(close_check(self.base, self.wid)['status'], 'REVIEW_REQUIRED')
        self.assertEqual(next_step(self.base, self.wid)['delivery_status'], 'VERIFICATION_BLOCKED')
        self.assertEqual(resume(self.base, self.wid)['status'], 'REVIEW_REQUIRED')

    def test_ocr_coverage_reconciliation(self):
        from devflow_runtime.validators.artifacts import check_work_artifacts
        original = self.report.read_text()
        template = (ROOT / 'skills/devflow-quality-verify/templates/verification-report.md').read_text()
        heading = '### OCR delegation review'
        section = heading + template.split(heading)[1].split('## Independent assessment')[0]
        section = section.replace('UNKNOWN (code changes require delegation)', 'Required: app.py')
        section = section.replace('Review status: NOT_RUN', 'Review status: PASS')
        summary = 'total_files: 2 | reviewed_files: 2 | skipped_files: 0 | coverage_rate: 100%'
        section = section.replace('total_files: UNKNOWN | reviewed_files: UNKNOWN | skipped_files: UNKNOWN | coverage_rate: UNKNOWN', summary)
        rows = '| app.py | deleted | group-1 | reviewed | — |\n| app.py | untracked | group-1 | reviewed | — |'
        section = section.replace('|---|---|---|---|---|', '|---|---|---|---|---|\n' + rows, 1)

        def issues(content):
            self.report.write_text(original.replace('## Independent assessment', content + '\n## Independent assessment'))
            return [f for f in check_work_artifacts(self.base, self.wid) if f['code'] == 'OCR_COVERAGE']

        self.assertFalse(issues(section))  # Same path, different preview statuses.
        empty = section.replace(rows, '').replace(summary, 'total_files: 0 | reviewed_files: 0 | skipped_files: 0 | coverage_rate: N/A')
        self.assertFalse(issues(empty))
        self.assertFalse(issues(section.replace('reviewed | — |', 'reviewed | |')))
        skipped = section.replace('reviewed | —', 'skipped | exception', 1).replace(
            summary, 'total_files: 2 | reviewed_files: 1 | skipped_files: 1 | coverage_rate: 50%')
        self.assertTrue(issues(skipped))
        self.assertFalse(issues('| OCR app.py deleted | exception | reviewer | WAIVED |\n' + skipped))
        self.assertFalse(issues(heading + '\n- Applicability and rationale: NOT_APPLICABLE: README only\n- Review status: NOT_APPLICABLE'))
        for bad in (empty.replace('N/A', '100%'), section.replace('untracked', 'deleted'),
                    section.replace('group-1', 'UNKNOWN'), section.replace('total_files: 2', 'total_files: 1'),
                    section.replace('100%', '50%'), section.replace('reviewed | —', 'skipped | —'),
                    section.replace('status: PASS', 'status: BLOCKED'), section.replace(summary, ''), section + section):
            with self.subTest(review=bad[:120]):
                self.assertTrue(issues(bad))

    def test_incomplete_ocr_blocks_lightweight_pass(self):
        block = preview(self.base, self.wid, ['app.py'])['block']
        self.report.write_text(self.report.read_text() + '### OCR delegation review\n- Review status: NOT_RUN\n' + block)
        self.blocked()

    def test_legacy_and_independent_drift(self):
        self.blocked()
        block = preview(self.base, self.wid, ['app.py'])['block']
        self.report.write_text(self.report.read_text() + block + '\n')
        self.assertEqual(close_check(self.base, self.wid)['status'], 'READY_FOR_HUMAN_MERGE_REVIEW')
        for path in (self.src, self.log, self.req):
            original = path.read_text()
            path.write_text(original + ' changed')
            self.blocked()
            path.write_text(original)
        original = self.report.read_text()
        self.report.write_text(original.replace('rev1', 'rev2'))
        self.blocked()
        self.report.write_text(original + block)
        self.blocked()

    def test_scope_required(self):
        for paths in ([], ['../app.py'], [self.report.relative_to(self.base).as_posix()]):
            with self.assertRaises(ValueError):
                preview(self.base, self.wid, paths)

    def test_export_plan_and_receipt(self):
        from devflow_runtime.context.assembly import material_plan
        from devflow_runtime.context.handoff import create_handoff
        from devflow_runtime.context.sources import read_source
        skill = 'devflow-engineering-specify'
        source = {'path': 'app.py', 'actual_digest': read_source(self.base, 'app.py')[1]}
        result = {'work_id': self.wid, 'selected_skill': skill, 'mandatory_context_complete': True,
                  'reuse_plan': {'decisions': [{'role': 'code', 'sources': [source]}]}}
        plan = material_plan(result)
        def create():
            return create_handoff(ROOT, self.base, skill, self.wid, source_plan=plan, persist=False)
        self.assertEqual(create()['source_refs'][0]['role'], 'code')
        self.src.write_text('changed')
        with self.assertRaises(ValueError):
            create()
        with self.assertRaises(ValueError):
            material_plan(dict(result, mandatory_context_complete=False))

    def test_reassessment(self):
        from devflow_runtime.workflow.router import route
        elevated = route(risk_flags=['authorization'], signals=['localized'], intent='fix')
        self.assertEqual(elevated['scope'], 'localized')
        self.assertIn('authorization', elevated['safeguards'])
        self.assertNotIn('omission_review', elevated)
        self.assertEqual(route(signals=['cross-module'])['scope'], 'broad')

    def test_lightweight_impact_and_reconciliation(self):
        from devflow_runtime.workflow.impact import analyze
        block = preview(self.base, self.wid, ['app.py'])['block']
        self.report.write_text(self.report.read_text() + block)
        impact = analyze(self.base, self.wid, identifiers=['AC-001', 'REQ-999'])['impact_summary']
        self.assertIn('id:TEST-001', impact['direct'])
        self.assertIn('verification:lightweight', impact['possible'])
        self.assertIn('id:REQ-999', impact['unmapped'])
        self.assertEqual(close_check(self.base, self.wid, engineering=True)['reconciliation']['status'], 'UNKNOWN')

    def test_lightweight_test_link_is_not_execution(self):
        from devflow_runtime.workflow.impact import analyze
        self.report.write_text(self.report.read_text().replace('PASS | pytest', 'NOT_RUN | pytest'))
        result = analyze(self.base, self.wid, identifiers=['AC-001'])
        self.assertEqual(result['impact_summary']['criteria_without_test_links'], [])
        self.assertTrue(any('NOT_RUN' in issue for issue in result['unknown_boundaries']))
        test = next(item for item in result['affected'] if item['id'] == 'id:TEST-001')
        self.assertEqual(test['evidence'][0]['basis'], 'Reported test link')

    def test_lightweight_interruption(self):
        from devflow_runtime.tasks.execution import RESERVATION
        block = preview(self.base, self.wid, ['app.py'])['block']
        self.report.write_text(self.report.read_text() + block)
        self.assertFalse(resume(self.base, self.wid)['items'][0]['recovery'])
        pending = self.log.with_name('pending.log')
        self.assertIsNone(next_step(self.base, self.wid)['recommended_next_manual_skill'])
        pending.write_bytes(RESERVATION)
        advice = next_step(self.base, self.wid)
        self.assertEqual(advice['delivery_status'], 'REVIEW_REQUIRED')
        self.assertIsNone(advice['suggested_command'])
        from contextlib import redirect_stdout, redirect_stderr
        from io import StringIO
        from devflow_runtime.workflow.cli import main
        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(main(['resume', '--work-id', self.wid, '--project', str(self.base), '--prompt']), 3)
        self.assertIn('pending.log', output.getvalue())
        with redirect_stderr(StringIO()), self.assertRaises(SystemExit) as error:
            main(['next', '--apply'])
        self.assertEqual(error.exception.code, 2)
        self.assertEqual(advice['blockers'], close_check(self.base, self.wid)['blockers'])
        self.assertEqual(resume(self.base, self.wid)['status'], 'REVIEW_REQUIRED')
        self.assertEqual(close_check(self.base, self.wid)['status'], 'REVIEW_REQUIRED')
        self.assertEqual(pending.read_bytes(), RESERVATION)

    def test_applicability_and_draft_gate(self):
        from devflow_runtime.workflow.helpers import set_omission
        self.report.unlink()
        stages = ['technical-design.md', 'test-specification.md']
        old = self.req.read_bytes()
        with self.assertRaises(ValueError):
            set_omission(self.base, self.wid, stages + ['invalid'], 'Existing tests', ['app.py'])
        self.assertEqual(old, self.req.read_bytes())
        result = set_omission(self.base, self.wid, stages, 'Existing coverage', ['app.py'])
        self.assertTrue(all(result['omissions'][s]['reason'] == 'Existing coverage' for s in stages))
        self.req.write_text(self.req.read_text().replace('ACCEPTED', 'DRAFT'))
        nxt = next_step(self.base, self.wid)
        self.assertEqual(nxt['delivery_status'], 'REVIEW_REQUIRED')
        self.assertIsNone(nxt['suggested_command'])
        self.assertEqual(nxt['applicability'], resume(self.base, self.wid)['items'][0]['applicability'])
        self.req.write_text(self.req.read_text().replace('status: DRAFT', ''))
        self.assertIsNone(next_step(self.base, self.wid)['recommended_next_manual_skill'])
