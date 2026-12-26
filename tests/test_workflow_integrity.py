"""Cross-command workspace identity, change detection and writer isolation."""
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'runtime'))
from devflow_runtime.workflow.impact import analyze, changed_paths
from devflow_runtime.workflow.living_specs import apply_delta
from devflow_runtime.workflow.status import workspace_status
from devflow_runtime.workflow.workspace import init_work, set_omission
from task_support import SAMPLE_LEDGER


class WorkflowIntegrity(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.work = self.root / 'artifacts/work/FEAT-001-one'
        self.work.mkdir(parents=True)

    def test_distinct_allocations(self):
        gate = Barrier(6)

        def create(i):
            gate.wait(timeout=5)
            return init_work(self.root, 'BUG', f'issue-{i}')['work_id']

        with ThreadPoolExecutor(6) as pool:
            self.assertEqual(sorted(pool.map(create, range(6))), [f'BUG-{i:03d}' for i in range(1, 7)])

    def test_allocation_reserves_archived_ids(self):
        (self.root / 'artifacts/archive/FEAT-008-old').mkdir(parents=True)
        self.assertEqual(init_work(self.root, 'FEAT', 'next')['work_id'], 'FEAT-009')
        self.assertEqual(workspace_status(self.root)['work_count'], 2)

    def test_noncanonical_folder_never_becomes_a_workspace(self):
        from devflow_runtime.doctor import doctor
        old = self.root / 'artifacts/FEAT-002-old'
        old.mkdir()
        req = old / 'requirements.md'
        req.write_text('Project-owned')
        with self.assertRaisesRegex(ValueError, 'Noncanonical workspace'):
            workspace_status(self.root, 'FEAT-002')
        with self.assertRaisesRegex(ValueError, 'Noncanonical workspace'):
            init_work(self.root, 'FEAT', 'new')
        self.assertTrue(any(f['code'] == 'WORKSPACE_LAYOUT' for f in doctor(self.root)[0]))
        self.assertEqual(req.read_text(), 'Project-owned')

    def test_milestone_is_not_a_workspace_owner(self):
        from devflow_runtime.doctor import doctor
        nested = self.root / 'artifacts/milestones/M1-core/BUG-001-nested'
        nested.mkdir(parents=True)
        self.assertEqual(workspace_status(self.root)['work_count'], 1)
        with self.assertRaisesRegex(ValueError, 'not found'):
            workspace_status(self.root, 'BUG-001')
        self.assertIn('Nested work is not supported', str(doctor(self.root)[0]))

    def test_slug_required_and_symlinks_rejected(self):
        invalid = self.work.parent / 'FEAT-002'
        invalid.mkdir()
        with self.assertRaisesRegex(ValueError, 'noncanonical'):
            workspace_status(self.root, 'FEAT-002')
        invalid.rmdir()
        try:
            (self.work.parent / 'FEAT-002-alias').symlink_to(self.work, target_is_directory=True)
        except OSError as exc:
            self.skipTest('Cannot create directory symlinks: ' + str(exc))
        with self.assertRaisesRegex(ValueError, 'Unsafe'):
            workspace_status(self.root, 'FEAT-002')

    def test_archived_identity_cannot_be_active(self):
        (self.root / 'artifacts/archive/FEAT-001-old').mkdir(parents=True)
        with self.assertRaisesRegex(ValueError, 'Ambiguous'):
            workspace_status(self.root, 'FEAT-001')
        self.assertEqual(workspace_status(self.root)['status'], 'REVIEW_REQUIRED')

    def test_omission_preserves_external_edit(self):
        from devflow_runtime.workflow import workspace
        req = self.work / 'requirements.md'
        req.write_text('# Original\n')
        lock = workspace.work_lock

        def edit_before_lock(project):
            req.write_text('# External edit\n')
            return lock(project)

        with patch.object(workspace, 'work_lock', edit_before_lock):
            with self.assertRaisesRegex(ValueError, 'changed during update'):
                set_omission(self.root, 'FEAT-001', 'technical-design.md', 'Scoped', [req.relative_to(self.root).as_posix()])
        self.assertEqual(req.read_text(), '# External edit\n')

    def test_duplicate_identity(self):
        (self.root / 'artifacts/work/FEAT-001-old').mkdir()
        result = workspace_status(self.root)
        self.assertEqual(result['status'], 'REVIEW_REQUIRED')
        self.assertEqual(len(result['items']), 2)
        for item in result['items']:
            self.assertIn('Ambiguous', item['reason'])
        with self.assertRaisesRegex(ValueError, 'Ambiguous'):
            workspace_status(self.root, 'FEAT-001')

    def test_invalid_requirements_preserve_counts(self):
        (self.work / 'implementation-tasks.json').write_text(json.dumps(SAMPLE_LEDGER))
        (self.work / 'requirements.md').write_bytes(b'\xff')
        item = workspace_status(self.root)['items'][0]
        self.assertEqual(item['tasks']['pending'], 1)
        self.assertEqual(item['continuation_status'], 'REVIEW_REQUIRED')
        self.assertIn('requirements.md', item['reason'])
        report = workspace_status(self.root, 'FEAT-001', engineering=True)
        self.assertEqual(report['status'], 'REVIEW_REQUIRED')
        self.assertEqual(report['items'][0]['tasks']['pending'], 1)
        self.assertIn('UNREADABLE_ARTIFACT', {f['code'] for f in report['items'][0]['engineering']['findings']})

    def test_dashboard_bounds_only_global_text_and_prioritizes_errors(self):
        from devflow_runtime.workflow.cli import _render, _parse_args
        for i in range(2, 101):
            folder = self.work.parent / f'FEAT-{i:03d}-item'
            folder.mkdir()
        (folder / 'implementation-tasks.json').write_text('invalid')
        result = workspace_status(self.root)
        slim = _render(_parse_args(['status', '--format', 'slim']), result)
        self.assertLessEqual(len(slim.encode()), 8192)
        self.assertIn('FEAT-100', slim)
        self.assertIn('items omitted', slim)
        self.assertIn('--format json', slim)
        full = json.loads(_render(_parse_args(['status', '--format', 'json']), result))
        self.assertEqual(len(full['items']), 100)

    def test_rename_has_both_paths(self):
        def git(*args):
            subprocess.run(['git', *args], cwd=self.root, check=True, capture_output=True)
        git('init')
        (self.root / 'old name').write_text('example')
        git('add', 'old name')
        git('-c', 'user.name=Fixture', '-c', 'user.email=test@example.invalid', 'commit', '-m', 'fixture')
        git('mv', 'old name', 'new name')
        self.assertEqual(changed_paths(self.root, 'HEAD')[1], ['new name', 'old name'])

    def test_dependency_examples_are_not_declarations(self):
        child = self.root / 'artifacts/work/FEAT-002-child'
        child.mkdir()
        (child / 'requirements.md').write_text('# Example\n```yaml\ndepends_on_work: [FEAT-001]\n```\n')
        (self.work / 'requirements.md').write_text('# Base\n')
        self.assertEqual(analyze(self.root, 'FEAT-001')['cross_work_dependents'], [])

    def test_unreadable_dependencies_are_unknown(self):
        child = self.root / 'artifacts/work/FEAT-002-child'
        child.mkdir()
        (self.work / 'requirements.md').write_text('# Base\n')
        for invalid in (b'\xff', b'---\ndepends_on_work: not-a-list\n---\n'):
            (child / 'requirements.md').write_bytes(invalid)
            result = analyze(self.root, 'FEAT-001')
            self.assertTrue(any('FEAT-002-child/requirements.md' in msg for msg in result['unknown_boundaries']))

    def test_two_writers_cannot_commit_one_baseline_twice(self):
        target = self.root / 'docs/product/requirements.md'
        target.parent.mkdir(parents=True)
        target.write_text('# Requirements\n\n- REQ-001: Original.\n')
        base = 'sha256:' + hashlib.sha256(target.read_bytes()).hexdigest()
        ids = ['FEAT-001', 'FEAT-002']
        for wid, folder in zip(ids, [self.work, self.root / 'artifacts/work/FEAT-002-two']):
            folder.mkdir(exist_ok=True)
            req = folder / 'requirements.md'
            change = dict(requirement_id='REQ-001', operation='modify', before='- REQ-001: Original.',
                          after=f'- REQ-001: {wid}.', reason='Change', affected_refs=[req.relative_to(self.root).as_posix()])
            delta = dict(schema='devflow-requirement-delta', work_id=wid, base_digest=base, changes=[change])
            req.write_text('```devflow-requirement-delta-json\n' + json.dumps(delta) + '\n```\n')
        # Force both initial previews to observe the same baseline before publication.
        from devflow_runtime.workflow import living_specs
        preview = living_specs.preview
        gate = Barrier(2)

        def simultaneous(*args, **kwargs):
            result = preview(*args, **kwargs)
            gate.wait(timeout=5)
            return result

        def apply(wid):
            try:
                return apply_delta(self.root, wid, 'fixture')['status']
            except ValueError as exc:
                self.assertIn('changed during application', str(exc))
                return 'CONFLICT'

        with patch.object(living_specs, 'preview', simultaneous), ThreadPoolExecutor(2) as pool:
            states = list(pool.map(apply, ids))
        self.assertCountEqual(states, ['APPLIED', 'CONFLICT'])
        self.assertIn(ids[states.index('APPLIED')], target.read_text())
        self.assertFalse(list(target.parent.glob('.srs-*.tmp')))
