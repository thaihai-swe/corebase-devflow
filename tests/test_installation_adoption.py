import tempfile
import unittest
from pathlib import Path
from specharness import installation

SOURCE = Path(__file__).resolve().parent.parent

class InstallationTests(unittest.TestCase):
    def test_plan_apply_validate_idempotency(self):
        with tempfile.TemporaryDirectory() as d:
            project = Path(d)
            before = installation.plan(SOURCE, project, 'codex')
            self.assertEqual(before['status'], 'READY')
            self.assertEqual(len(list(project.iterdir())), 0)
            applied = installation.apply(SOURCE, project, 'codex')
            self.assertEqual(applied['status'], 'INSTALLED')
            self.assertEqual(installation.validate(project, 'codex')['skill_count'], 16)
            self.assertTrue((project/'.agents/shared/artifact-contracts.md').is_file())
            again = installation.apply(SOURCE, project, 'codex')
            self.assertEqual(again['created'], 0)
            self.assertEqual(again['replaced'], 0)

    def test_preserve_unowned_file_and_modified_file(self):
        with tempfile.TemporaryDirectory() as d:
            project = Path(d)
            rogue = project/'.claude/skills/devflow-product-init/SKILL.md'
            rogue.parent.mkdir(parents=True)
            rogue.write_text('developer owned')
            self.assertEqual(installation.plan(SOURCE, project, 'claude')['status'], 'BLOCKED')
            with self.assertRaises(ValueError):
                installation.apply(SOURCE, project, 'claude')
            self.assertEqual(rogue.read_text(), 'developer owned')
            rogue.unlink()
            installation.apply(SOURCE, project, 'claude')
            rogue.write_text('modified')
            self.assertEqual(installation.validate(project, 'claude')['status'], 'BLOCKED')
            result = installation.uninstall(project, 'claude')
            self.assertIn('.claude/skills/devflow-product-init/SKILL.md', result['preserved_modified_or_missing'])
            self.assertEqual(rogue.read_text(), 'modified')

    def test_two_hosts_can_coexist(self):
        with tempfile.TemporaryDirectory() as d:
            project = Path(d)
            installation.apply(SOURCE, project, 'codex')
            installation.apply(SOURCE, project, 'cursor')
            self.assertEqual(installation.validate(project, 'codex')['status'], 'PASS')
            self.assertEqual(installation.validate(project, 'cursor')['status'], 'PASS')
            installation.uninstall(project, 'codex')
            self.assertEqual(installation.validate(project, 'cursor')['status'], 'PASS')

    def test_upgrade_replaces_only_owned_unmodified_files(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as tmp:
            project = Path(d)
            import shutil
            source = Path(tmp)
            shutil.copytree(SOURCE/'skills', source/'skills')
            shutil.copytree(SOURCE/'shared', source/'shared')
            installation.apply(source, project, 'codex')
            original = source/'skills/devflow-product-init/SKILL.md'
            original.write_text(original.read_text()+'\n# Test updated distribution\n')
            changes = installation.plan(source, project, 'codex')
            self.assertTrue(any(x['action']=='replace' for x in changes['actions']))
            installation.apply(source, project, 'codex')
            self.assertEqual(installation.validate(project, 'codex')['status'],'PASS')
            self.assertTrue((project/'.specharness/install-backups/codex/.agents/skills/devflow-product-init/SKILL.md').is_file())

if __name__ == '__main__':
    unittest.main()
