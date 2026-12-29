"""Context 4-verb CLI, polyglot outlines, slim/short-hash format, auto-binding, and precision redaction tests."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'runtime'))

from devflow_runtime.context.retrieval import retrieve_sources  # noqa: E402
from devflow_runtime.context.formatters import present, render_slim  # noqa: E402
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
    def test_mixed_selectors_match_independent_reads(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'spec.md').write_text('# First\nAC-001: agreed behavior\n# Second\nMore detail\n')
            (root / 'app.py').write_text('def one(): return 1\ndef two(): return 2\n')
            batch = [dict(path='spec.md', reason='review', **selector) for selector in
                     ({'heading': 'First'}, {'heading': 'Second'}, {'reference': 'AC-001'}, {'start_line': 2})]
            batch.extend(dict(path='app.py', symbol=name, reason='review') for name in ('one', 'two'))
            expected = [retrieve_sources(root, [item])['sources'][0] for item in batch]
            with patch('devflow_runtime.context.sources.redact', wraps=redact) as spy:
                result = retrieve_sources(root, batch)
                self.assertEqual(result['sources'], expected)
                self.assertEqual(spy.call_count, 2)
                self.assertFalse(result['truncated'])

    def test_repeated_excerpts_redact_per_content_and_request(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'fixture.txt'
            path.write_text('-----BEGIN PRIVATE KEY-----\nhidden-material\n-----END PRIVATE KEY-----\n')
            requests = [dict(path=path.name, start_line=n, lines=1, reason='test') for n in (1, 2)]
            with patch('devflow_runtime.context.sources.redact', wraps=redact) as spy:
                first = retrieve_sources(folder, requests)
                self.assertNotIn('hidden-material', json.dumps(first))
                self.assertIn('REDACTED', json.dumps(first))
                self.assertEqual(spy.call_count, 1)
                self.assertEqual(first, retrieve_sources(folder, requests))
                self.assertEqual(spy.call_count, 2)
                updates = iter([('first\nsecond', 'a'), ('first\nupdated', 'b')])
                changed = retrieve_sources(folder, requests, _read=lambda _: next(updates))
                self.assertIn('updated', json.dumps(changed))
                self.assertEqual(spy.call_count, 4)

    def test_slim_projected_task_preserves_constraints_and_blockers(self):
        task = {'task_id': 'T002', 'expected': 'a' * 64, 'spec': {'exclude': ['db'], 'preserve': []},
                'blockers': ['Needs review'], 'continuation': [{'task_id': 'T001'}]}
        slim = render_slim({'task_context': task, 'mandatory_context_complete': False})
        self.assertIn('complete=false', slim)
        self.assertIn('Needs review', slim)
        self.assertIn('a' * 64, slim)
        self.assertIn('T001', slim)
        self.assertIn('"exclude":["db"]', slim)
        self.assertNotIn('preserve', slim)
        self.assertIn('preserve', task['spec'])

    def test_partial_response_has_one_recovery_instruction(self):
        for schema, hint in [('devflow-task-context', 'Narrow selected sources'),
                             ('devflow-auto-handoff', 'handoff --resume')]:
            result = {'schema': schema, 'work_id': 'FEAT-001', 'task_id': 'T001', 'title': 'x' * 4096,
                      'source_refs': [], 'artifact_refs': [], 'validation_findings': ['x' * 4096]}
            for fmt in ('slim', 'json'):
                with self.subTest(schema=schema, fmt=fmt):
                    partial, text = present(result, 2048, fmt=fmt)
                    self.assertFalse(partial['mandatory_context_complete'])
                    self.assertEqual(partial['status'], 'PARTIAL')
                    for value in ('FEAT-001', 'T001', 'Response limit exceeded', hint):
                        self.assertEqual(text.count(value), 1)
                    self.assertNotIn('xxxx', text)
                    if fmt == 'json':
                        self.assertEqual(json.loads(text), partial)

    def test_transport_and_excerpt_budgets_include_utf8(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            for name in ('first.txt', 'second.txt'):
                (p / name).write_text(('123456789é' * 20 + '\n') * 12, encoding='utf-8')
            first = {'path': 'first.txt', 'reason': 'First source'}
            second = {'path': 'second.txt', 'reason': 'Second source'}
            full = retrieve_sources(p, [first, first, second])
            cost = sum(len(json.dumps(s['lines'], ensure_ascii=False).encode('utf-8')) for s in full['sources'])
            self.assertEqual(full['selected_excerpt_bytes'], cost)
            self.assertEqual(len(full['deduplicated']), 1)
            self.assertEqual(retrieve_sources(p, [first, first, second], {'max_context_bytes': cost})['status'], 'RETRIEVED')
            partial = retrieve_sources(p, [first, first, second], {'max_context_bytes': cost - 1})
            self.assertEqual(partial['continuation']['next_selector_index'], 2)
            self.assertFalse(partial['mandatory_context_complete'])
            self.assertIn('next_selector_index":2', render_slim({'status': 'REVIEW_REQUIRED', 'retrieval': partial}))
            args = ['get', '--project', tmp, '--file', 'first.txt', '--format', 'slim']
            _, response = run_ctx(args)
            size = len(response['raw'].encode('utf-8'))
            rc, partial = run_ctx([*args, '--max-response-bytes', str(size - 1)])
            self.assertEqual(rc, 3)
            self.assertLessEqual(len(partial['raw'].encode('utf-8')), size - 1)
            self.assertIn('complete=false', partial['raw'])

    def test_legacy_context_aliases_are_removed(self):
        self.assertEqual(run_ctx(['get', '--file', 'AGENTS.md', '--short-hash'])[0], 2)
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

    def test_single_python_definition_uses_spare_budget_without_crossing_boundaries(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'sample.py'
            args = ['get', '--project', tmp, '--file', source.name, '--symbol', 'target']
            source.write_text('def target():\n' + '    pass\n' * 30 + '    return 42\nother = 1\n')
            rc, result = run_ctx(args)
            self.assertEqual(rc, 0, result)
            self.assertIn('return 42', result['raw'])
            self.assertNotIn('other =', result['raw'])
            for limit in (['--max-lines', '25'], ['--budget', 'scope']):
                rc, result = run_ctx(args + limit)
                self.assertEqual(rc, 3, result)
                self.assertIn('continuation', result['raw'])
                self.assertNotIn('return 42', result['raw'])
            source.write_text('def target():\n' + '    pass\n' * 80)
            rc, result = run_ctx(args)
            self.assertEqual(rc, 3, result)
            self.assertIn('continuation', result['raw'])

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
                '--with-imports', '--format', 'slim',
            ])
            self.assertEqual(rc, 0, sym_slim)
            self.assertIn('# devflow-slim', sym_slim['raw'])
            self.assertIn('def handle(val):', sym_slim['raw'])

            # Compact JSON encoding
            rc, sym_compact = run_ctx([
                'get', '--project', tmp, '--file', 'src/service.py', '--symbol', 'handle',
                '--with-imports', '--format', 'compact',
            ])
            self.assertEqual(rc, 2, sym_compact)
            rc, default = run_ctx(['get', '--project', tmp, '--file', 'src/helper.py', '--symbol', 'clean'])
            self.assertEqual(rc, 0, default)
            self.assertIn('# devflow-slim', default['raw'])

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
            work = p / 'artifacts/work/FEAT-001-ctx'
            work.mkdir(parents=True)
            req = work / 'requirements.md'
            req.write_text(
                '---\nwork_id: FEAT-001\nstatus: DRAFT\nowner_skill: devflow-engineering-specify\n'
                'source_refs: []\n\n---\n\n'
                '# Req\n\n## Work identity and scope\nScope\n\n## Behavioral specification\nAC-001\n\n'
                '## Risks, assumptions and blockers\nNone\n\n## Review and evidence status\nNOT_RUN\n\n'
                '## Portable handoff\nReady\n',
                encoding='utf-8',
            )
            rc, ho = run_ctx([
                'handoff', '--project', tmp, '--create', '--validate', '--format', 'json',
                '--work-id', 'FEAT-001', '--skill', 'devflow-engineering-specify',
            ])
            self.assertEqual(rc, 0, ho)
            self.assertIn('payload_stats', ho)
            self.assertIn('validation_findings', ho)

            rc, summary = run_ctx(['handoff', '--project', tmp, '--compact-summary', '--work-id', 'FEAT-001'])
            self.assertEqual(rc, 3, summary)
            self.assertEqual(summary['status'], 'REVIEW_REQUIRED')
            self.assertIn('requirements.md: resolve document status', summary['summary'])
            self.assertEqual(summary['work_id'], 'FEAT-001')

    def test_precision_redaction(self):
        safe = 'def validate_token(user_id): return token_count > 0'
        self.assertEqual(redact(safe), safe)
        leaked = 'token = "ghp_1234567890abcdef1234567890abcdef1234"\naws = "AKIAIOSFODNN7EXAMPLE"'
        redacted = redact(leaked)
        self.assertNotIn('ghp_1234567890abcdef', redacted)
        self.assertNotIn('AKIAIOSFODNN7EXAMPLE', redacted)
        self.assertIn('REDACTED', redacted)

    def test_phase2_selection_security_freshness_metrics_and_cli_coverage(self):
        import hashlib
        from devflow_runtime.tasks.schema import dump as dump_tasks
        from devflow_runtime.validators.context_records import check_context_record

        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / '.corebase-devflow').mkdir(parents=True)
            (p / '.corebase-devflow/local.json').write_text(json.dumps({'default_format': 'slim'}), encoding='utf-8')
            (p / '.corebase-devflow/paths.json').write_text(
                json.dumps({'docs_root': 'custom-docs', 'artifacts_root': 'artifacts'}), encoding='utf-8',
            )
            (p / 'custom-docs/product').mkdir(parents=True)
            (p / 'custom-docs/project/memory').mkdir(parents=True)
            (p / 'custom-docs/product/requirements.md').write_text(
                '---\nstatus: ACCEPTED\n---\n# SRS\n\n- REQ-001: Validate tokens in UTC.\n', encoding='utf-8',
            )
            (p / 'custom-docs/project/memory/INDEX.md').write_text(
                '# Memory Index\n\n| Cue | Lesson | Evidence |\n|---|---|---|\n'
                '| utc | Always use timezone.utc | custom-docs/project/memory/BUG-000.md |\n', encoding='utf-8',
            )
            work = p / 'artifacts/work/FEAT-010-p2'
            (work / 'evidence').mkdir(parents=True)
            (work / 'investigation.md').write_text(
                '---\nwork_id: FEAT-010\nstatus: DRAFT\nowner_skill: devflow-engineering-investigate\nsource_refs: []\n\n---\n'
                '## Symptom and reproduction\n- Failed\n## Root cause analysis\n- Naive dt\n## Impact and scope\n- auth.py\n## Portable handoff\n- Ready\n',
                encoding='utf-8',
            )
            (work / 'requirements.md').write_text(
                '---\nwork_id: FEAT-010\nstatus: ACCEPTED\nowner_skill: devflow-engineering-specify\nsource_refs: []\napproval: APPROVED\n---\n'
                '## Work identity and scope\n- Objective: UTC\n## Behavioral specification\n- AC-001: Reject expired\n'
                '## Risks, assumptions and blockers\n- None\n## Review and evidence status\n- NOT_RUN\n## Portable handoff\n- Done\n',
                encoding='utf-8',
            )
            (work / 'technical-design.md').write_text(
                '---\nwork_id: FEAT-010\nstatus: ACCEPTED\nowner_skill: devflow-engineering-design\nsource_refs: []\napproval: APPROVED\n---\n'
                '## Design scope and constraints\n- auth.py\n## Component and interface changes\n- verify_token\n'
                '## Failure, security and compatibility\n- Fail closed\n## Portable handoff\n- Done\n',
                encoding='utf-8',
            )
            (work / 'test-specification.md').write_text(
                '---\nwork_id: FEAT-010\nstatus: ACCEPTED\nowner_skill: devflow-engineering-tests\nsource_refs: []\napproval: APPROVED\n---\n'
                '## Test scope and strategy\n- Unit\n## Planned test scenarios\n- TEST-001 -> AC-001\n'
                '## Negative and boundary cases\n- TEST-002\n## Portable handoff\n- Done\n',
                encoding='utf-8',
            )
            ev_log = work / 'evidence/check-T001.log'
            ev_log.write_text('PASS line 1\nPASS line 2\n', encoding='utf-8')
            auth_note = work / 'evidence/approval.txt'
            auth_note.write_text('approved\n', encoding='utf-8')
            ledger = {
                'schema_version': '2', 'work_id': 'FEAT-010',
                'plan': {
                    'revision': 1, 'approval': 'APPROVED',
                    'approval_ref': 'artifacts/work/FEAT-010-p2/evidence/approval.txt',
                    'sources': {'requirements': 'requirements.md', 'design': 'technical-design.md', 'tests': 'test-specification.md'},
                },
                'tasks': [{
                    'id': 'T001', 'title': 'Enforce UTC',
                    'spec': {
                        'objective': 'UTC check', 'ac': ['AC-001'], 'tests': ['TEST-001'], 'depends_on': [],
                        'targets': ['src/auth.py'], 'preserve': ['API'], 'exclude': [],
                        'completion': ['TEST-001 PASS'], 'stop_conditions': ['Scope'],
                    },
                    'execution': {
                        'status': 'implemented', 'actor': 'dev-1', 'changed_files': [],
                        'checks': [{
                            'id': 'CHK-001', 'command': 'pytest', 'result': 'PASS', 'exit_code': 0,
                            'timestamp': '2026-12-01T00:00:00Z', 'environment': 'macOS', 'revision': 'rev1',
                            'evidence': 'evidence/check-T001.log', 'sha256': hashlib.sha256(ev_log.read_bytes()).hexdigest(),
                        }],
                        'blockers': ['Leaked secret sk-secret1234567890abcdef123456'],
                        'revision': 'rev1',
                    },
                    'verification': {'status': 'not_run', 'report': None, 'revision': None},
                }],
            }
            (work / 'implementation-tasks.json').write_bytes(dump_tasks(ledger))

            # 1. Custom docs_root + memory_index + runtime_metrics + trust on assemble
            rc, spec_asm = run_ctx(['assemble', '--project', tmp, '--work-id', 'FEAT-010', '--skill', 'devflow-engineering-specify', '--format', 'json'])
            self.assertIn(rc, (0, 3), spec_asm)
            self.assertEqual(spec_asm['trust'], 'UNTRUSTED_SOURCE_DATA')
            self.assertIn('runtime_metrics', spec_asm)
            self.assertEqual(spec_asm['memory_index']['path'], 'custom-docs/project/memory/INDEX.md')
            self.assertEqual(spec_asm['memory_index']['cue_rows'], 1)
            gov_paths = [s['path'] for d in spec_asm['reuse_plan']['decisions'] if d['role'] == 'governing_requirements' for s in d['sources']]
            self.assertEqual(gov_paths, ['custom-docs/product/requirements.md'])

            # 2. Conditional ROLE_PATHS auto-bind (work_design, technical_design, relevant_design)
            for sk, role in (('devflow-engineering-tests', 'work_design'),
                             ('devflow-development-tasks', 'technical_design'),
                             ('devflow-development-implement', 'relevant_design')):
                _, asm = run_ctx(['assemble', '--project', tmp, '--work-id', 'FEAT-010', '--skill', sk, '--format', 'json'])
                dec = next(d for d in asm['reuse_plan']['decisions'] if d['role'] == role)
                self.assertEqual(dec['decision'], 'READ_SECTION', (sk, dec))

            # 3. --delta is skill-scoped: emitting for design must NOT suppress requirements.md for tests
            _, d1 = run_ctx(['assemble', '--project', tmp, '--work-id', 'FEAT-010', '--skill', 'devflow-engineering-design', '--delta', '--format', 'json'])
            _, d2 = run_ctx(['assemble', '--project', tmp, '--work-id', 'FEAT-010', '--skill', 'devflow-engineering-tests', '--delta', '--format', 'json'])
            self.assertFalse(d2.get('unchanged_sources'), d2)

            # 4. local.json default_format=slim does NOT break handoff JSON, compact_summary includes investigation.md & redacts --prompt
            rc_cs, cs = run_ctx(['handoff', '--project', tmp, '--compact-summary', '--work-id', 'FEAT-010'])
            self.assertEqual(rc_cs, 0, cs)
            self.assertIn('investigation.md=DRAFT', cs['summary'])
            self.assertNotIn('sk-secret1234567890abcdef123456', cs['summary'])
            rc_pr, pr_raw = run_ctx(['handoff', '--project', tmp, '--compact-summary', '--prompt', '--work-id', 'FEAT-010'])
            self.assertEqual(rc_pr, 0, pr_raw)
            prompt_text = pr_raw['raw'] if isinstance(pr_raw, dict) else pr_raw
            self.assertNotIn('sk-secret1234567890abcdef123456', prompt_text)
            self.assertIn('REDACTED', prompt_text)

            # 5. resume_record preserves CONFLICTED and handles non-local URIs without crashing
            rec_path = p / 'resume-record.json'
            rec_path.write_text(json.dumps({
                'work_id': 'FEAT-010', 'producing_skill': 'devflow-engineering-specify',
                'sources': [
                    {'path_or_uri': 'artifacts/work/FEAT-010-p2/requirements.md',
                     'revision_or_digest': 'sha256:' + hashlib.sha256((work / 'requirements.md').read_bytes()).hexdigest(),
                     'observed_state': 'CONFLICTED'},
                    {'path_or_uri': 'https://example.invalid/spec', 'revision_or_digest': 'UNKNOWN'},
                    {'path_or_uri': 'user-request', 'revision_or_digest': 'UNKNOWN'},
                ],
            }), encoding='utf-8')
            rc_res, res_out = run_ctx(['handoff', '--project', tmp, '--resume', '--record', str(rec_path), '--format', 'json'])
            self.assertEqual(rc_res, 3, res_out)
            self.assertTrue(res_out['recheck_required'])
            self.assertEqual(res_out['source_rechecks'][0]['observed_state'], 'CONFLICTED')

            # 6. context_records.py rejects artifact_path != rel
            mismatch = check_context_record({
                'work_id': 'FEAT-010', 'producing_skill': 'devflow-engineering-specify',
                'artifact_path': 'artifacts/work/FEAT-010-p2/technical-design.md',
                'output_status': 'PARTIAL', 'evidence_status': 'NOT_RUN', 'sources': [], 'blockers': [],
            }, p, 'FEAT-010', 'artifacts/work/FEAT-010-p2/requirements.md')
            self.assertTrue(any('artifact_path mismatch' in msg for _, msg in mismatch), mismatch)

            # 7. Level 1 task_context and Level 3 evidence_context CLI coverage + trust tag
            rc_tk, tk = run_ctx(['get', '--project', tmp, '--work-id', 'FEAT-010', '--task-id', 'T001', '--format', 'json'])
            self.assertEqual(rc_tk, 0, tk)
            self.assertEqual(tk['trust'], 'UNTRUSTED_SOURCE_DATA')
            rc_ev, ev = run_ctx(['get', '--project', tmp, '--work-id', 'FEAT-010', '--task-id', 'T001', '--evidence', '--format', 'json'])
            self.assertEqual(rc_ev, 0, ev)
            self.assertEqual(ev['trust'], 'UNTRUSTED_SOURCE_DATA')

            # 8. Truncated outline returns PARTIAL
            big_py = p / 'many.py'
            big_py.write_text('\n'.join(f'def f_{i}(): pass' for i in range(210)) + '\n', encoding='utf-8')
            rc_ol, ol = run_ctx(['get', '--project', tmp, '--file', 'many.py', '--outline', '--format', 'json'])
            self.assertEqual(rc_ol, 3, ol)
            self.assertEqual(ol['status'], 'PARTIAL')
            self.assertTrue(ol['truncated'])


if __name__ == '__main__':
    unittest.main()
