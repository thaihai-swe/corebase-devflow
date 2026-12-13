"""Host-owned tool integration and migration boundaries."""
import subprocess
import tempfile
import unittest
from pathlib import Path

from test_distribution import ROOT, install_command


class NativeToolTests(unittest.TestCase):
    def test_no_provider_runtime_or_starter(self):
        with tempfile.TemporaryDirectory() as folder:
            project = Path(folder)
            subprocess.run(install_command(project, '--apply'), check=True, capture_output=True)
            kit = project / '.corebase-devflow'
            self.assertTrue((kit / 'devflow_runtime/common.py').is_file())
            for path in ('config/tool-providers.md', 'devflow_runtime/providers.py',
                         'shared/schemas/tool-providers-registry.json'):
                self.assertFalse((kit / path).exists(), path)
            for suffix in ('', '.cmd'):
                self.assertNotIn('providers', (kit / 'bin' / ('corebase-devflow' + suffix)).read_text())

    def test_upgrade_preserves_adopter_files(self):
        with tempfile.TemporaryDirectory() as folder:
            project = Path(folder)
            subprocess.run(install_command(project, '--apply'), check=True, capture_output=True)
            files = {
                '.corebase-devflow/config/tool-providers.md': '---\nproviders:\n  review:\n    mode: required\n---\n',
                'artifacts/work/FEAT-001-demo/evidence/review.log': 'historical findings',
                'shared/schemas/tool-providers-registry.json': '{"providers": []}',
            }
            for name, data in files.items():
                path = project / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(data)
            subprocess.run(install_command(project, '--upgrade'), check=True, capture_output=True)
            for name, data in files.items():
                self.assertEqual((project / name).read_text(), data)

    def test_skills_use_host_tools_without_a_language_adapter(self):
        protocol = (ROOT / 'shared/policies/core-protocol.md').read_text()
        for name in ('GitNexus MCP', 'Context Mode'):
            self.assertIn(name, protocol)
        for path in (ROOT / 'skills').rglob('*.md'):
            self.assertNotRegex(path.read_text(), r'(?i)providers run|open-code-review|\bruff\b')
