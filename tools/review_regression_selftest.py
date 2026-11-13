"""Regression checks for architecture review corrections."""
import tempfile
import unittest
from pathlib import Path
from build_release import build, release_files
from engineering_assurance import lifecycle
from install_skills import install
from validate_artifacts import check


class ReviewRegressionTests(unittest.TestCase):
    def test_distribution_inventory_and_reproducibility(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for name in ('README.md', '.env', 'tools/local.zip', 'tools/.env',
                         'tools/check.py', 'private/key.pem'):
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text('synthetic fixture')
            self.assertEqual({p.relative_to(root).as_posix() for p in release_files(root)},
                             {'README.md', 'tools/check.py'})
            first, second = root / 'first.zip', root / 'second.zip'
            build(root, first)
            build(root, second)
            self.assertEqual(first.read_bytes(), second.read_bytes())

    def test_symlink_distribution_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / 'README.md').symlink_to('/tmp')
            with self.assertRaises(ValueError):
                list(release_files(root))

    def test_all_installed_starters_have_valid_owners(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            install(root)
            self.assertEqual(lifecycle(root), ([], []))

    def test_stage_omission_requires_existing_decisions(self):
        import json
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            folder = root / 'artifacts/BUG-001-fix'
            folder.mkdir(parents=True)
            requirements = folder / 'requirements.md'
            header = '## Work identity and scope\nBUG-001\n## Behavioral specification\n'
            declaration = {'technical-design.md': {
                'reason': 'Reuse scoped interface decisions',
                'source_refs': ['artifacts/BUG-001-fix/requirements.md']}}
            requirements.write_text(header + '\n```devflow-stage-applicability-json\n' + json.dumps(declaration) + '\n```\n')
            findings = check(root, 'BUG-001')
            self.assertFalse(any('technical-design.md' in f['path'] and 'Missing stage' in f['message'] for f in findings))
            declaration['technical-design.md']['source_refs'] = ['../outside.md']
            requirements.write_text(header + '\n```devflow-stage-applicability-json\n' + json.dumps(declaration) + '\n```\n')
            self.assertTrue(any(f['level'] == 'ERROR' and 'omission' in f['message'] for f in check(root, 'BUG-001')))


if __name__ == '__main__':
    unittest.main()
