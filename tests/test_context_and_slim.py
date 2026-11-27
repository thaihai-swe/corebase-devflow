"""Context 4-verb CLI, polyglot outlines, slim/short-hash format, auto-binding, and precision redaction tests."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'runtime'))

from devflow_runtime.context.sources import outline_source, redact  # noqa: E402


def run_ctx(argv):
    run = subprocess.run(
        [sys.executable, '-m', 'devflow_runtime.context.cli', *argv],
        env={'PYTHONPATH': str(ROOT / 'runtime'), 'PATH': '/usr/bin:/bin:/usr/local/bin'},
        capture_output=True, text=True, check=False,
    )
    txt = run.stdout.strip()
    payload = json.loads(txt) if txt.startswith('{') else {'raw': run.stdout, 'stderr': run.stderr}
    return run.returncode, payload


class ContextAndSlimTests(unittest.TestCase):
    def test_legacy_context_aliases_are_removed(self):
        for legacy in ('plan', 'sources', 'symbol', 'inspect', 'resume', 'reuse-auto', 'handoff-create', 'prompt-layout'):
            rc, _ = run_ctx([legacy, '--project', str(ROOT)])
            self.assertEqual(rc, 2, f'Legacy context alias {legacy} must be rejected')

    def test_polyglot_outline_and_missing_heading_suggestions(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / 'app.ts').write_text('export function greet(name: string) {\n  return name;\n}\nexport class UserService {}\n', encoding='utf-8')
            (p / 'main.go').write_text('package main\nfunc Compute(x int) int { return x }\ntype Store struct{}\n', encoding='utf-8')
            (p / 'lib.rs').write_text('pub struct Engine;\npub fn run_engine() {}\n', encoding='utf-8')
            (p / 'doc.md').write_text('# Title\n\n## Authentication Flow\nDetails.\n\n## Token Expiry\nRules.\n', encoding='utf-8')

            ts_out = outline_source(tmp, 'app.ts')
            self.assertTrue(any(s['name'] == 'greet' for s in ts_out['items']))
            go_out = outline_source(tmp, 'main.go')
            self.assertTrue(any(s['name'] == 'Compute' for s in go_out['items']))
            rs_out = outline_source(tmp, 'lib.rs')
            self.assertTrue(any(s['name'] == 'run_engine' for s in rs_out['items']))

            # Missing heading suggests closest_headings (9.1)
            rc, miss = run_ctx(['get', '--project', tmp, '--file', 'doc.md', '--heading', 'Auth Flow', '--format', 'slim'])
            self.assertEqual(rc, 3)
            self.assertIn('closest_headings=', miss['raw'])
            self.assertIn('Authentication Flow', miss['raw'])

    def test_symbol_with_imports_multi_section_and_slim_short_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / 'src').mkdir()
            (p / 'src/helper.py').write_text('def clean(x):\n    return x.strip()\n', encoding='utf-8')
            (p / 'src/service.py').write_text(
                'from src.helper import clean\n\ndef handle(val):\n    return clean(val)\n',
                encoding='utf-8',
            )
            (p / 'a.md').write_text('# A\n\n## Scope\nItem A\n', encoding='utf-8')
            (p / 'b.md').write_text('# B\n\n## Risks\nItem B\n', encoding='utf-8')

            # Slim plain-text envelope with short-hash and local imports
            rc, sym_slim = run_ctx([
                'get', '--project', tmp, '--file', 'src/service.py', '--symbol', 'handle',
                '--with-imports', '--format', 'slim', '--short-hash',
            ])
            self.assertEqual(rc, 0, sym_slim)
            self.assertIn('# devflow-slim-v1', sym_slim['raw'])
            self.assertIn('def handle(val):', sym_slim['raw'])

            # Compact JSON encoding
            rc, sym_compact = run_ctx([
                'get', '--project', tmp, '--file', 'src/service.py', '--symbol', 'handle',
                '--with-imports', '--format', 'compact',
            ])
            self.assertEqual(rc, 0, sym_compact)
            self.assertEqual(sym_compact.get('excerpt_line_encoding'), 'number-text-pairs-v1')
            self.assertTrue(any('local_imports' in s for s in sym_compact.get('sources', [])))

            # Multi-file --section path.md#Heading (9.8)
            rc, sec = run_ctx([
                'get', '--project', tmp, '--section', 'a.md#Scope', '--section', 'b.md#Risks',
                '--format', 'json',
            ])
            self.assertEqual(rc, 0, sec)
            self.assertEqual(len(sec.get('sources', [])), 2)

            # Multi-policy repeatable --policy
            rc, pol = run_ctx([
                'get', '--project', tmp, '--policy', 'core-protocol.md', '--policy', 'engineering-integrity.md',
                '--heading', 'Shared completion checks', '--format', 'slim',
            ])
            self.assertIn(rc, (0, 3))

    def test_handoff_create_validate_compact_summary_and_embed(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            work = p / 'artifacts/FEAT-001-ctx'
            work.mkdir(parents=True)
            req = work / 'requirements.md'
            req.write_text(
                '---\nwork_id: FEAT-001\nstatus: DRAFT\nowner_skill: devflow-engineering-specify\n'
                'source_refs: []\napproval: NOT_APPROVED\n---\n\n'
                '# Req\n\n## Work identity and scope\nScope\n\n## Behavioral specification\nAC-001\n\n'
                '## Risks, assumptions and blockers\nNone\n\n## Review and evidence status\nNOT_RUN\n\n'
                '## Portable handoff\nReady\n',
                encoding='utf-8',
            )
            rc, ho = run_ctx([
                'handoff', '--project', tmp, '--create', '--validate',
                '--work-id', 'FEAT-001', '--skill', 'devflow-engineering-specify',
            ])
            self.assertEqual(rc, 0, ho)
            self.assertIn('payload_stats', ho)
            self.assertIn('validation_findings', ho)

            rc, summary = run_ctx(['handoff', '--project', tmp, '--compact-summary', '--work-id', 'FEAT-001'])
            self.assertEqual(rc, 0, summary)
            self.assertEqual(summary['work_id'], 'FEAT-001')

    def test_precision_redaction(self):
        safe = 'def validate_token(user_id): return token_count > 0'
        self.assertEqual(redact(safe), safe)
        leaked = 'token = "ghp_1234567890abcdef1234567890abcdef1234"\naws = "AKIAIOSFODNN7EXAMPLE"'
        redacted = redact(leaked)
        self.assertNotIn('ghp_1234567890abcdef', redacted)
        self.assertNotIn('AKIAIOSFODNN7EXAMPLE', redacted)
        self.assertIn('REDACTED', redacted)


if __name__ == '__main__':
    unittest.main()
