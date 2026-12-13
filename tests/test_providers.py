"""Provider selection and command boundaries without installed third-party tools."""
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'runtime'))
from devflow_runtime import providers


class ProviderTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.config = self.root / '.corebase-devflow/config/tool-providers.md'
        self.config.parent.mkdir(parents=True)
        self.config.write_bytes((ROOT / 'workspace-assets/project-foundation/tool-providers.md').read_bytes())

    def configure(self, **categories):
        lines = [f'  {key}:\n    active: {value}\n' for key, value in categories.items()]
        self.config.write_text('---\nproviders:\n' + ''.join(lines) + '---\n')

    def test_preferred_catalog(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(providers.main(['list', '--preferred', '--root', str(self.root)]), 0)
        rows = json.loads(out.getvalue())['providers']
        self.assertEqual({p['id'] for p in rows}, {'context-mode', 'gitnexus', 'open-code-review'})
        self.assertEqual(len({p['category'] for p in rows}), 3)
        self.assertFalse(any(p['active'] for p in providers.inspect_providers(self.root)))

    def test_legacy_settings_and_alias(self):
        self.configure(review='open-code-review', mcp='codebase-memory-mcp', **{'code-intelligence': 'ruff'})
        rows = providers.inspect_providers(self.root)
        self.assertEqual({p['id'] for p in rows if p['active']}, {'open-code-review', 'codebase-memory-mcp', 'ruff'})
        self.configure(**{'code-review': 'open-code-review'})
        self.assertTrue(providers.inspect_providers(self.root, 'open-code-review')[0]['active'])
        self.configure(review='none', **{'code-review': 'open-code-review'})
        with self.assertRaisesRegex(ValueError, 'legacy review'):
            providers.inspect_providers(self.root)

    def test_host_plugin_never_runs(self):
        self.configure(**{'context-optimization': 'context-mode'})
        with patch.object(providers.shutil, 'which', return_value='/bin/example'), patch.object(providers, 'bounded_command') as run:
            row = providers.inspect_providers(self.root, 'context-mode')[0]
            self.assertTrue(row['active'] and row['available'])
            self.assertEqual(row['readiness'], 'VERIFY_IN_HOST')
            with self.assertRaisesRegex(ValueError, 'Host plugin'):
                providers.run_provider(self.root, 'context-mode', 'setup', trusted=True)
            run.assert_not_called()

    def test_registry_guards(self):
        target = self.root / 'shared/schemas/tool-providers-registry.json'
        target.parent.mkdir(parents=True)
        items = providers.registry(ROOT)
        plugin = next(p for p in items if p['id'] == 'context-mode')
        for entry, message in [(dict(plugin, actions={'setup': ['context-mode']}), 'Host plugins'),
                               (dict(plugin, integration='cli'), 'host plugin')]:
            target.write_text(json.dumps({'providers': [entry]}))
            with self.assertRaisesRegex(ValueError, message):
                providers.registry(self.root)
        target.write_text(json.dumps({'providers': [plugin, dict(plugin, id='duplicate')]}))
        with self.assertRaisesRegex(ValueError, 'Only one preferred'):
            providers.registry(self.root)

    def test_graph_actions(self):
        self.configure(**{'code-intelligence': 'gitnexus'})
        with patch.object(providers.shutil, 'which', return_value='/bin/example'), patch.object(providers, 'bounded_command') as run:
            run.return_value = providers.CommandCapture(b'graph', b'', 0, None)
            for action in ('query', 'context', 'impact'):
                for args in ([], ['--depth'], ['a', 'b']):
                    with self.assertRaisesRegex(ValueError, 'one search'):
                        providers.run_provider(self.root, 'gitnexus', action, extra_args=args, trusted=True)
                with redirect_stdout(io.StringIO()):
                    self.assertEqual(providers.main(['run', '--root', str(self.root), '--provider', 'gitnexus',
                                                     '--action', action, '--trust-project-registry', '--', 'order total']), 0)
                command = run.call_args.args[0]
                self.assertEqual(command[-1], 'order total')
                self.assertIn('--limit', command)
            self.assertEqual(run.call_count, 3)
