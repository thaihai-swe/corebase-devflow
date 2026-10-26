import sys,tempfile,unittest
from pathlib import Path
from specharness.skill_installer import install,InstallError
ROOT=Path(__file__).resolve().parents[1]
class SkillPackTests(unittest.TestCase):
    def test_pack_structure_and_local_refs(self):
        packs=sorted((ROOT/'skills').glob('devflow-*'))
        self.assertEqual(len(packs),16)
        for p in packs:
            skill=(p/'SKILL.md').read_text()
            for relative in ['references/procedure.md','references/quality-checklist.md','examples/example-handoff.md']:
                self.assertTrue((p/relative).is_file(),relative)
                self.assertIn(relative,skill)
            self.assertEqual(len(list((p/'templates').glob('*.md'))),1)
    def test_install_dry_run_and_idempotence(self):
        with tempfile.TemporaryDirectory() as d:
            dest=Path(d)
            p=install(ROOT,dest,True)
            self.assertGreater(len(p['actions']),60)
            self.assertFalse((dest/'skills').exists())
            install(ROOT,dest)
            self.assertTrue((dest/'skills/devflow-engineering-specify/references/procedure.md').is_file())
            again=install(ROOT,dest)
            self.assertTrue(all(op=='keep' for op,_ in again['actions']))
    def test_user_changes_protected(self):
        with tempfile.TemporaryDirectory() as d:
            dest=Path(d);install(ROOT,dest)
            p=dest/'skills/devflow-engineering-specify/SKILL.md';p.write_text('user change')
            with self.assertRaises(InstallError):install(ROOT,dest)
    def test_preexisting_files_protected(self):
        with tempfile.TemporaryDirectory() as d:
            dest=Path(d);p=dest/'skills/devflow-engineering-specify/SKILL.md';p.parent.mkdir(parents=True);p.write_text('owner')
            with self.assertRaises(InstallError):install(ROOT,dest)
            self.assertEqual(p.read_text(),'owner')
if __name__=='__main__':unittest.main()
