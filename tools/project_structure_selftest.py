"""Regression checks for complete, non-destructive adopter directory scaffolding."""
import tempfile
import unittest
from pathlib import Path
from install_skills import install

class ProjectStructureTests(unittest.TestCase):
    def test_standard_scaffold(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            install(root, 'codex')
            for item in ['AGENTS.md','docs/README.md','docs/00-project/project-context.md','docs/00-project/engineering-conventions.md','docs/00-project/code-design.md','docs/00-project/glossary.md','docs/00-project/tool-providers.md','docs/01-product/product-definition.md','docs/02-requirements/software-requirements.md','docs/03-architecture/architecture-overview.md','docs/04-design/design-overview.md','docs/05-delivery/milestone-roadmap.md','artifacts']:
                self.assertTrue((root/item).exists(), item)
            for item in ['docs/00-project/memory', 'docs/01-product', 'docs/02-requirements', 'docs/02-requirements/milestone-requirements', 'docs/03-architecture', 'docs/03-architecture/decisions', 'docs/03-architecture/diagrams', 'docs/04-design', 'docs/04-design/component-designs', 'docs/05-delivery', 'docs/05-delivery/development-steps']:
                self.assertTrue((root/item).is_dir(), item)
            for item in ['docs/PROJECT_PROFILE.md','docs/00-project/project-profile.md','docs/06-quality','docs/07-release-operations','docs/00-project/providers']:
                self.assertFalse((root/item).exists(), item)
            template = root/'docs/01-product/product-definition.md'
            self.assertIn('NOT_STARTED', template.read_text())
            template.write_text('My customized product definition')
            install(root,'codex')
            self.assertEqual(template.read_text(), 'My customized product definition')
            install(root,'codex',mode='validate')
            install(root,'codex',mode='uninstall')
            self.assertTrue((root/'docs/00-project/code-design.md').exists())
    def test_legacy_documents_preserved(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            for p in ['docs/PROJECT_PROFILE.md','docs/06-quality/verification-reports/old.md','docs/07-release-operations/report.md']:
                dest=root/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text('project-owned')
            install(root,'claude')
            install(root,'claude')
            install(root,'claude',mode='uninstall')
            for p in ['docs/PROJECT_PROFILE.md','docs/06-quality/verification-reports/old.md','docs/07-release-operations/report.md']:
                self.assertEqual((root/p).read_text(),'project-owned')
            self.assertFalse((root/'docs/00-project/project-profile.md').exists())
    def test_no_init(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            install(root,'codex',initialize=False)
            self.assertFalse((root/'docs').exists())
            self.assertTrue((root/'.corebase-devflow/bin/corebase-devflow').exists())

if __name__=='__main__':unittest.main()
