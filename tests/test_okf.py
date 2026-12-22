"""Open Knowledge Format (OKF v0.3) YAML parser, trust/freshness, validator, exporter, and template tests."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'runtime'))

from devflow_runtime.common import document_status, parse_frontmatter, update_frontmatter  # noqa: E402
from devflow_runtime.okf import (  # noqa: E402
    derive_trust,
    parse_yaml_frontmatter,
    validate_bundle,
)


def run_mod(module: str, args: list[str]) -> tuple[int, dict]:
    if module in ('devflow_runtime.okf', 'devflow_runtime.validators.check_cli', 'devflow_runtime.context.cli') and '--format' not in args:
        args = [*args, '--format', 'json']
    env = dict(os.environ, PYTHONPATH=str(ROOT / 'runtime'))
    proc = subprocess.run(
        [sys.executable, '-m', module, *args],
        env=env, capture_output=True, text=True, check=False,
    )
    payload = json.loads(proc.stdout) if proc.stdout.strip().startswith('{') else {'raw': proc.stdout, 'stderr': proc.stderr}
    return proc.returncode, payload


class OkfTests(unittest.TestCase):
    def test_yaml_frontmatter_nested_parse_and_roundtrip_update(self):
        doc = (
            '---\n'
            'type: KnowledgeRecord\n'
            'title: "Caching Policy: Tier 1"\n'
            'status: draft\n'
            'tags: [architecture, caching]\n'
            'generated:\n'
            '  by: agent:devflow-system-knowledge\n'
            '  at: 2026-10-01T10:00:00Z\n'
            'verified:\n'
            '  - by: human:Alice\n'
            '    at: 2026-10-02T12:30:00Z\n'
            'sources:\n'
            '  - id: "1"\n'
            '    title: "RFC 109: Core Cache"\n'
            '    uri: docs/architecture/overview.md\n'
            'x_custom_ext: keep-me\n'
            '---\n\n'
            '# Caching Policy\n\nBody text[^1].\n'
        )
        meta, body, err = parse_yaml_frontmatter(doc)
        self.assertIsNone(err)
        self.assertEqual(meta['type'], 'KnowledgeRecord')
        self.assertEqual(meta['title'], 'Caching Policy: Tier 1')
        self.assertEqual(meta['tags'], ['architecture', 'caching'])
        self.assertEqual(meta['generated']['by'], 'agent:devflow-system-knowledge')
        self.assertEqual(meta['verified'][0]['by'], 'human:Alice')
        self.assertEqual(meta['sources'][0]['id'], '1')
        self.assertEqual(meta['x_custom_ext'], 'keep-me')
        self.assertIn('Body text[^1].', body)
        self.assertEqual(document_status(doc), 'DRAFT')

        # Updating status preserves nested generated/verified/sources and unknown extension keys
        updated = update_frontmatter(doc, {'status': 'stable', 'approval': 'APPROVED'})
        meta2, body2, err2 = parse_yaml_frontmatter(updated)
        self.assertIsNone(err2)
        self.assertEqual(meta2['status'], 'stable')
        self.assertEqual(meta2['approval'], 'APPROVED')
        self.assertEqual(meta2['generated']['by'], 'agent:devflow-system-knowledge')
        self.assertEqual(meta2['verified'][0]['by'], 'human:Alice')
        self.assertEqual(meta2['sources'][0]['uri'], 'docs/architecture/overview.md')
        self.assertEqual(meta2['x_custom_ext'], 'keep-me')
        self.assertEqual(document_status(updated), 'ACCEPTED')
        self.assertIn('Body text[^1].', body2)

        # Malformed YAML cases return parse errors
        _, _, unclosed_err = parse_yaml_frontmatter('---\ntype: Concept\n# Forgot closing fence\n')
        self.assertIsNotNone(unclosed_err)
        _, _, tab_err = parse_yaml_frontmatter('---\ngenerated:\n\tby: bot\n---\nBody\n')
        self.assertIsNotNone(tab_err)
        _, _, dup_err = parse_yaml_frontmatter('---\ntype: A\ntype: B\n---\nBody\n')
        self.assertIsNotNone(dup_err)

    def test_derive_trust_tiers_and_freshness(self):
        now = datetime(2026, 12, 7, 12, 0, 0, tzinfo=timezone.utc)
        # Human reviewed at >= generated.at and fresh stale_after
        t1 = derive_trust({
            'generated': {'by': 'agent:bot', 'at': '2026-11-01T00:00:00Z'},
            'verified': [{'by': 'human:Alice', 'at': '2026-11-02T00:00:00Z'}],
            'stale_after': '2027-01-01',
            'status': 'ACCEPTED',
        }, now_utc=now)
        self.assertEqual(t1['trust_tier'], 'human-reviewed')
        self.assertEqual(t1['freshness'], 'fresh')
        self.assertEqual(t1['okf_status'], 'stable')

        # Machine confirmed
        t2 = derive_trust({
            'generated': {'by': 'process:extractor', 'at': '2026-11-01T00:00:00Z'},
            'verified': [{'by': 'process:ci-validator', 'at': '2026-11-01T00:05:00Z'}],
            'stale_after': '2026-11-15',
        }, now_utc=now)
        self.assertEqual(t2['trust_tier'], 'machine-confirmed')
        self.assertEqual(t2['freshness'], 'expired')

        # Stale verification (verified.at < generated.at)
        t3 = derive_trust({
            'generated': {'by': 'agent:bot', 'at': '2026-11-10T00:00:00Z'},
            'verified': [{'by': 'human:Alice', 'at': '2026-11-05T00:00:00Z'}],
        }, now_utc=now)
        self.assertEqual(t3['trust_tier'], 'stale-verification')

        # Legacy DevFlow reviewed_by/reviewed_at fallback
        t4 = derive_trust({'reviewed_by': 'Bob', 'reviewed_at': '2026-11-05T00:00:00Z'}, now_utc=now)
        self.assertEqual(t4['trust_tier'], 'human-reviewed')
        self.assertEqual(t4['trust_source'], 'devflow_legacy')

    def test_all_17_skill_markdown_templates_have_valid_okf_frontmatter(self):
        templates = sorted((ROOT / 'skills').glob('*/templates/*.md'))
        self.assertEqual(len(templates), 17)
        for tpl in templates:
            meta, _, err = parse_yaml_frontmatter(tpl.read_text(encoding='utf-8'))
            self.assertIsNone(err, f'{tpl}: {err}')
            self.assertIsInstance(meta, dict, str(tpl))
            self.assertTrue(str(meta.get('type') or '').strip(), f'{tpl}: missing OKF type')
            self.assertNotIn('source_refs', meta, f'{tpl}: redundant source_refs key')

    def test_scope_a_install_lifecycle_validate_check_okf_and_assembly(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            inst = subprocess.run(
                [sys.executable, str(ROOT / 'tools/install_skills.py'), '--target', tmp, '--host', 'codex', '--apply', '--docs', 'full'],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(inst.returncode, 0, inst.stderr or inst.stdout)
            self.assertTrue((p / 'docs/index.md').is_file())
            self.assertTrue((p / 'docs/log.md').is_file())
            self.assertFalse((p / 'docs/README.md').exists())

            # Freshly scaffolded docs/ passes OKF validation and check --docs --okf
            rc, val = run_mod('devflow_runtime.okf', ['validate', '--project', tmp])
            self.assertEqual(rc, 0, val)
            self.assertEqual(val['status'], 'OKF_CONFORMANT')
            self.assertIsNone(val['detected_okf_version'])
            self.assertEqual(val['summary']['concepts'], 22)
            self.assertEqual(val['summary']['index_files'], 3)
            self.assertEqual(val['summary']['log_files'], 1)
            self.assertEqual(val['summary']['ignored_non_okf'], 0)

            rc_chk, chk = run_mod('devflow_runtime.validators.check_cli', ['--project', tmp, '--docs', '--okf'])
            self.assertEqual(rc_chk, 0, chk)
            self.assertEqual(chk['status'], 'STRUCTURALLY_CHECKED')

            # Lifecycle transition to ACCEPTED writes OKF verified block while preserving custom/nested fields
            prof = p / 'docs/project/project-profile.md'
            prof.write_text(
                '---\n'
                'type: ProjectProfile\n'
                'title: Project Profile\n'
                'status: NOT_STARTED\n'
                'owner: devflow-product-discover\n'
                'source_refs: [README.md]\n'
                'sources:\n'
                '  - id: "1"\n'
                '    uri: README.md\n'
                '\n'
                'x_team: core\n'
                '---\n\n'
                '# Project Profile\n\n## Project identity and scope\n- Project name: Demo\n',
                encoding='utf-8',
            )
            for state, extra in (('DRAFT', []), ('IN_REVIEW', []), ('ACCEPTED', ['--authority', 'Alice'])):
                rc_lc, res_lc = run_mod('devflow_runtime.doctor', [
                    'lifecycle', '--project', tmp, '--file', 'docs/project/project-profile.md',
                    '--propose', state, '--apply', *extra,
                ])
                self.assertEqual(rc_lc, 0, res_lc)
            prof_meta = parse_frontmatter(prof.read_text(encoding='utf-8'))
            self.assertEqual(prof_meta['status'], 'ACCEPTED')
            self.assertEqual(prof_meta['approval'], 'APPROVED')
            self.assertEqual(prof_meta['x_team'], 'core')
            self.assertEqual(prof_meta['sources'][0]['uri'], 'README.md')
            self.assertEqual(prof_meta['verified'][0]['by'], 'human:Alice')
            self.assertEqual(derive_trust(prof_meta)['trust_tier'], 'human-reviewed')

            # Lowercase docs/project/memory/index.md preferred by context assemble + okf_signals surfaced
            mem_dir = p / 'docs/project/memory'
            mem_dir.mkdir(parents=True, exist_ok=True)
            (mem_dir / 'index.md').write_text(
                '---\ntitle: Memory Index\n---\n\n| Domain | Cue | Scope | Record path | Status |\n|---|---|---|---|---|\n'
                '| auth | refresh token | domain | docs/project/memory/KNOW-001.md | OBSERVED |\n',
                encoding='utf-8',
            )
            work = p / 'artifacts/work/FEAT-001-demo'
            work.mkdir(parents=True)
            (work / 'requirements.md').write_text(
                '---\ntype: WorkRequirements\ntitle: Req\nwork_id: FEAT-001\nstatus: DRAFT\n'
                'owner_skill: devflow-engineering-specify\nsource_refs: []\n\n'
                'stale_after: 2020-01-01\n\n---\n\n# Req\n\n'
                '## Work identity and scope\nScope\n\n## Behavioral specification\nAC-001\n\n'
                '## Risks, assumptions and blockers\nNone\n\n## Review and evidence status\nNOT_RUN\n\n'
                '## Portable handoff\nReady\n',
                encoding='utf-8',
            )
            rc_asm, asm = run_mod('devflow_runtime.context.cli', [
                'assemble', '--project', tmp, '--work-id', 'FEAT-001', '--skill', 'devflow-engineering-design',
                '--not-applicable', 'architecture_constraints', '--not-applicable', 'existing_code_and_tests',
            ])
            self.assertIn(rc_asm, (0, 3), asm)
            self.assertEqual(asm['memory_index']['path'], 'docs/project/memory/index.md')
            self.assertTrue(any(s['freshness'] == 'expired' for s in asm.get('okf_signals', [])))
            # Slim mode renders okf_signals in one compact line without verbose JSON keys
            slim_proc = subprocess.run(
                [sys.executable, '-m', 'devflow_runtime.context.cli', 'assemble', '--project', tmp,
                 '--work-id', 'FEAT-001', '--skill', 'devflow-engineering-design', '--format', 'slim',
                 '--not-applicable', 'architecture_constraints', '--not-applicable', 'existing_code_and_tests'],
                env=dict(os.environ, PYTHONPATH=str(ROOT / 'runtime')),
                capture_output=True, text=True, check=False,
            )
            self.assertIn('# okf_signals=artifacts/work/FEAT-001-demo/requirements.md(unverified,expired:2020-01-01)', slim_proc.stdout)

    def test_scope_b_and_c_init_work_validation_edge_cases_and_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            inst = subprocess.run(
                [sys.executable, str(ROOT / 'tools/install_skills.py'), '--target', tmp, '--host', 'codex', '--apply', '--docs', 'full'],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(inst.returncode, 0, inst.stderr or inst.stdout)

            # Seed work via quick and from-incident and validate with --include-work
            inc = p / 'incidents/inc-1.log'
            inc.parent.mkdir(parents=True)
            inc.write_text('Timeout on /v1/token\n', encoding='utf-8')
            rc_q, _ = run_mod('devflow_runtime.workflow.cli', ['init-work', '--project', tmp, '--type', 'FEAT', '--slug', 'fast', '--from-incident', 'incidents/inc-1.log'])
            self.assertEqual(rc_q, 0)
            rc_i, _ = run_mod('devflow_runtime.workflow.cli', ['init-work', '--project', tmp, '--type', 'BUG', '--slug', 'timeout', '--from-incident', 'incidents/inc-1.log'])
            self.assertEqual(rc_i, 0)
            rc_v, vres = run_mod('devflow_runtime.okf', ['validate', '--project', tmp, '--include-work'])
            self.assertEqual(rc_v, 0, vres)
            self.assertEqual(vres['status'], 'OKF_CONFORMANT')
            self.assertEqual(vres['summary']['concepts'], 24)  # 22 concepts + 2 work requirements

            # Add legacy uppercase memory/INDEX.md, a verified doc, and export standalone OKF v0.3 bundle
            mem_dir = p / 'docs/project/memory'
            mem_dir.mkdir(parents=True, exist_ok=True)
            (mem_dir / 'INDEX.md').write_text('# Memory Index\n', encoding='utf-8')
            (mem_dir / 'KNOW-001.md').write_text(
                '---\nwork_id: KNOW-001\nstatus: ACCEPTED\nowner_skill: devflow-system-knowledge\n'
                'source_refs: [docs/project/conventions.md]\napproval: APPROVED\n'
                'reviewed_by: Alice\nreviewed_at: 2026-11-01T12:00:00Z\nx_domain: payments\n---\n\n'
                '# Payment Retry Note\n\nUse idempotency keys.\n',
                encoding='utf-8',
            )

            out_bundle = p / 'dist/okf-bundle'
            rc_exp, exp = run_mod('devflow_runtime.okf', [
                'export', '--project', tmp, '--output', str(out_bundle),
                '--include-work', '--license', 'Apache-2.0',
            ])
            self.assertEqual(rc_exp, 0, exp)
            self.assertEqual(exp['status'], 'EXPORTED')
            self.assertEqual(exp['validation']['status'], 'OKF_CONFORMANT')
            self.assertTrue((out_bundle / 'index.md').is_file())
            self.assertTrue((out_bundle / 'log.md').is_file())
            self.assertFalse((out_bundle / 'README.md').exists())
            self.assertIn('index.md', {e.name for e in (out_bundle / 'project/memory').iterdir()})

            # Verify exported KNOW-001 normalized to strict OKF v0.3 while preserving extension keys
            exp_know = parse_frontmatter((out_bundle / 'project/memory/KNOW-001.md').read_text(encoding='utf-8'))
            self.assertEqual(exp_know['type'], 'KnowledgeRecord')
            self.assertEqual(exp_know['status'], 'stable')
            self.assertEqual(exp_know['devflow_status'], 'ACCEPTED')
            self.assertEqual(exp_know['verified'][0]['by'], 'human:Alice')
            self.assertEqual(exp_know['sources'][0]['uri'], 'docs/project/conventions.md')
            self.assertEqual(exp_know['x_domain'], 'payments')

            # Exported root index.md has okf_version 0.3 and Apache-2.0 license
            root_idx = parse_frontmatter((out_bundle / 'index.md').read_text(encoding='utf-8'))
            self.assertEqual(root_idx['okf_version'], '0.3')
            self.assertEqual(root_idx['license'], 'Apache-2.0')

            # Strict validation on exported bundle passes cleanly (only INFO on empty log if copied from starter)
            (out_bundle / 'log.md').write_text('# Changelog\n\n## 2026-12-07\n\n- Initial export.\n', encoding='utf-8')
            strict_val = validate_bundle(out_bundle, bundle_dir='.', strict=True)
            self.assertEqual(strict_val['status'], 'OKF_CONFORMANT', strict_val)

            # Negative validation checks: missing type, expired stale_after, stale verification, dangling footnote, log order
            bad_bundle = p / 'bad-okf'
            bad_bundle.mkdir()
            (bad_bundle / 'index.md').write_text('---\nokf_version: "0.3"\n---\n# Index\n', encoding='utf-8')
            (bad_bundle / 'log.md').write_text('# Log\n\n## 2026-01-01\n- Old\n\n## 2026-06-01\n- Newer\n', encoding='utf-8')
            (bad_bundle / 'missing-type.md').write_text('---\ntitle: No Type\n---\n# No Type\n', encoding='utf-8')
            (bad_bundle / 'stale-doc.md').write_text(
                '---\n'
                'type: Concept\n'
                'status: stable\n'
                'stale_after: 2020-01-01\n'
                'generated:\n  by: agent:test\n  at: 2026-05-10T00:00:00Z\n'
                'verified:\n  - by: human:Alice\n    at: 2026-05-01T00:00:00Z\n'
                'sources:\n  - id: "1"\n    uri: index.md\n'
                'x_allowed_extension: ok\n'
                '---\n\n'
                '# Stale Doc\n\nCites valid[^1] and dangling[^99].\n',
                encoding='utf-8',
            )
            res_bad = validate_bundle(bad_bundle, bundle_dir='.', strict=True)
            self.assertEqual(res_bad['status'], 'REVIEW_REQUIRED')
            codes = {f['code'] for f in res_bad['findings']}
            self.assertIn('OKF_MISSING_TYPE', codes)
            self.assertIn('OKF_STALE_AFTER', codes)
            self.assertIn('OKF_STALE_VERIFICATION', codes)
            self.assertIn('OKF_UNDECLARED_SOURCE_REF', codes)
            self.assertIn('OKF_LOG_ORDER', codes)
            # Unknown extension keys must NOT trigger any finding
            self.assertFalse(any('x_allowed_extension' in f['message'] for f in res_bad['findings']))

            # POSIX launcher integration check (slim mode omits INFO noise -> single-line summary on clean bundle)
            launcher = subprocess.run(
                [str(ROOT / 'runtime/bin/corebase-devflow'), 'okf', 'validate', '--project', str(out_bundle), '--dir', '.', '--format', 'slim'],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(launcher.returncode, 0, launcher.stderr or launcher.stdout)
            self.assertIn('# devflow-okf-validate | status=OKF_CONFORMANT', launcher.stdout)
            self.assertEqual(len(launcher.stdout.strip().splitlines()), 1, launcher.stdout)


if __name__ == '__main__':
    unittest.main()
