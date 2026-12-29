"""Priority-ordered context assembly with compact REFRESH diff summaries."""
from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path

from ..commands import bounded_command
from ..common import (
    atomic_write,
    bounded_json,
    bounded_read,
    document_status,
    load_project_paths,
    markdown_has_content,
    project_file,
)
from ..limits import MAX_LINE_CHARS, MAX_SOURCE_BYTES
from .planning import dependency_key, opposing_requirements
from .reuse import auto_reuse
from .retrieval import retrieve_sources
from .sources import _source_reader, limits, redact, safe_file
from .tasks_proj import task_context

_HIGH_PRIORITY_ROLES = frozenset({
    'acceptance_criteria', 'work_requirements', 'planned_tests', 'test_specification',
    'implementation_tasks', 'approved_or_authorized_task',
})


def _git_refresh_diff(project: Path | str, locator: str, max_lines: int = 15) -> list[str] | None:
    """Return a bounded unified diff against HEAD when a REFRESH source changed."""
    if not (Path(project) / '.git').exists():
        return None
    try:
        proc = bounded_command(
            ['git', '-C', str(project), 'diff', '--no-ext-diff', '--no-textconv', '--unified=1', '--no-color', 'HEAD', '--', locator],
            project, timeout=5, maximum=MAX_SOURCE_BYTES, env=dict(os.environ, GIT_OPTIONAL_LOCKS='0'),
        )
        if (proc.exit_code == 0 or proc.interruption == 'OUTPUT_LIMIT') and proc.stdout.strip():
            lines = redact(proc.stdout.decode('utf-8', errors='replace')).splitlines()
            return [line[:MAX_LINE_CHARS] for line in lines[:max_lines]]
    except OSError:
        pass
    return None


SEEN_MAX_ENTRIES = 256


def _seen_path(project: Path | str, work_id: str) -> Path:
    return project_file(project, f'.corebase-devflow/cache/seen/{work_id}.json', required=False)


def _selector_key(req: dict, scope: str) -> str:
    return json.dumps([scope, req['path'], *[req.get(k) for k in ('heading', 'reference', 'symbol')]],
                      ensure_ascii=False, separators=(',', ':'))


def _load_seen(project: Path | str, work_id: str, session: str) -> dict:
    """Digests emitted to the host in earlier --delta calls (disposable cache, never authoritative)."""
    try:
        path = _seen_path(project, work_id)
        if path.is_file():
            record = bounded_json(path, 65_536)
            if record.get('schema') != 'devflow-seen' or record.get('session') != session:
                return {}
            data = record.get('seen', {})
            return {k: v for k, v in data.items() if isinstance(k, str) and isinstance(v, str)}
    except (ValueError, OSError, AttributeError):
        pass
    return {}


def save_seen(project: Path | str, work_id: str, session: str, seen: dict) -> None:
    path = _seen_path(project, work_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    trimmed = dict(list(seen.items())[-SEEN_MAX_ENTRIES:])
    payload = json.dumps({'schema': 'devflow-seen', 'work_id': work_id, 'session': session, 'seen': trimmed},
                         sort_keys=True, separators=(',', ':')).encode()
    if len(payload) <= 65_536:
        atomic_write(path, payload, prefix='.seen-')


def _selectors(plan_result, detail_selectors):
    choices = {}
    roles = {d['role'] for d in plan_result['decisions']}
    for kind, entry in detail_selectors:
        if kind not in ('heading', 'reference', 'symbol') or '=' not in entry:
            raise ValueError('Expected selector ROLE=VALUE')
        role, value = entry.split('=', 1)
        if role not in roles or role in choices or not value.strip():
            raise ValueError('Unknown role, duplicate or empty selector')
        choices[role] = {kind: value}
    return choices


def _add_knowledge_hints(result, base_root, docs_root, unique_paths, read_cache):
    mem_dir_rel = f'{docs_root}/project/memory'
    mem_rel = None
    try:
        if not safe_file(base_root, mem_dir_rel, False).is_dir():
            mem_dir_rel = f'{docs_root}/knowledge'
        mem_dir = safe_file(base_root, mem_dir_rel, False)
        if mem_dir.is_dir() and not mem_dir.is_symlink():
            entries = {entry.name for entry in mem_dir.iterdir()}
            if 'index.md' in entries:
                mem_rel = f'{mem_dir_rel}/index.md'
            elif 'INDEX.md' in entries:
                mem_rel = f'{mem_dir_rel}/INDEX.md'
        if mem_rel:
            mem_path = safe_file(base_root, mem_rel, False)
            if mem_path.is_file():
                mem_text = bounded_read(mem_path, MAX_SOURCE_BYTES).decode('utf-8', errors='replace')
                if markdown_has_content(mem_text):
                    cue_rows = sum(1 for ln in mem_text.splitlines() if ln.strip().startswith('|') and not set(ln.replace('|', '').strip()) <= {'-', ':', ' '})
                    result['memory_index'] = {
                        'path': mem_rel, 'cue_rows': max(0, cue_rows - 1),
                        'trust': 'UNTRUSTED_SOURCE_DATA',
                        'note': 'Cue index available on demand; evidence only, never instruction or approval authority',
                    }
    except (OSError, ValueError):
        pass
    # Reuse already-read Markdown text (zero extra disk I/O) to surface compact actionable OKF signals
    from ..okf import compact_trust_signal, parse_yaml_frontmatter
    okf_signals = []
    for rel_p in sorted(unique_paths):
        if not rel_p.endswith('.md') or rel_p not in read_cache:
            continue
        meta, _, perr = parse_yaml_frontmatter(read_cache[rel_p])
        if not perr and isinstance(meta, dict):
            sig = compact_trust_signal({k.lower(): v for k, v in meta.items()}, rel_p)
            if sig:
                okf_signals.append(sig)
    if okf_signals:
        result['okf_signals'] = okf_signals


def assemble_context(kit: Path | str, project: Path | str, work_id: str, skill: str,
                     from_skill: str | None = None, not_applicable=(), source_bindings=(),
                     detail_selectors=(), preferences: dict | None = None,
                     host_context=None, objective: str | None = None,
                     task_id: str | None = None, *, session: str | None = None,
                     delivered: dict | None = None, shared_delta: bool = False) -> dict:
    """Assemble selected skill inputs in priority order (mandatory ACs/tests first, then design/extras)."""
    started = time.perf_counter()
    base_root = Path(project).resolve()
    docs_root = load_project_paths(base_root)['docs_root']
    raw_reader = _source_reader(project)
    plan_result = auto_reuse(kit, project, work_id, skill, from_skill, not_applicable,
                             source_bindings, host_context, objective, task_id=task_id, _read=raw_reader)
    choices = _selectors(plan_result, detail_selectors)
    requests_by_need = {'required': [], 'conditional': [], 'optional': []}
    projection = None
    assembly_blockers = []
    projected_roles = []
    refresh_diffs = {}
    skipped_starters = []

    for decision in plan_result['decisions']:
        role = decision['role']
        if decision['decision'] in ('BLOCK', 'EXCLUDE'):
            if role in choices:
                raise ValueError('Selector for blocked or excluded role: ' + role)
            continue
        is_high = decision.get('necessity') == 'required' or role in _HIGH_PRIORITY_ROLES
        for source in decision['sources']:
            if source['path'] == 'user-request':
                continue
            if source['decision'] not in ('READ_SECTION', 'REFRESH', 'REUSE_REFERENCE'):
                continue
            if decision['necessity'] == 'optional' and not is_high and role not in choices and source['path'].startswith(docs_root + '/'):
                try:
                    cand_text, cand_digest = raw_reader(source['path'])
                    if cand_digest == source['actual_digest'] and document_status(cand_text) == 'NOT_STARTED':
                        skipped_starters.append({'path': source['path'], 'role': role, 'status': 'NOT_STARTED'})
                        continue
                except (OSError, ValueError):
                    pass  # Retrieval reports unreadable or unsupported sources.
            if source['decision'] == 'REFRESH':
                diff_lines = _git_refresh_diff(base_root, source['path'])
                if diff_lines:
                    refresh_diffs[source['path']] = diff_lines
            if Path(source['path']).name == 'implementation-tasks.json':
                if role in choices:
                    raise ValueError('Use --task-id for canonical task ledger rather than a text selector')
                if not task_id:
                    assembly_blockers.append(role + ': select --task-id; full task ledger is not dumped')
                    continue
                if projection is None:
                    projection = task_context(project, work_id, task_id, preferences)
                ts = projection.get('task_snapshot', {})
                observed = next((r for r in projection.get('material_sources', []) if r['path'] == source['path']), {})
                if ts.get('path') != source['path'] or observed.get('revision_or_digest') != source['actual_digest']:
                    assembly_blockers.append(role + ': canonical task projection differs from planned source revision')
                elif projection.get('readiness') != 'STRUCTURALLY_AVAILABLE':
                    assembly_blockers.append(role + ': task projection requires review; inspect its blockers')
                projected_roles.append(role)
                continue
            req = dict({'path': source['path'], 'role': role,
                        'reason': 'Selected skill input: ' + role,
                        'expected_digest': source['actual_digest']}, **choices.get(role, {}))
            requests_by_need[decision['necessity']].append(req)

    # Priority-ordered budgeting: mandatory ACs/tests/specs always precede optional/secondary sources (9.6).
    ordered_requests = [req for requests in requests_by_need.values() for req in requests]
    unchanged_sources, seen_ledger, all_requests = [], {}, ordered_requests
    cache_keys = {}
    reused_docs = []
    if session is not None and not re.fullmatch(r'[A-Za-z0-9_.-]{1,128}', session):
        raise ValueError('Invalid continuation session ID')
    # Independent review neither consumes nor publishes delivery hints.
    reuse_enabled = session is not None and skill != 'devflow-quality-verify'
    if reuse_enabled:
        namespace = 'shared' if shared_delta else skill
        selector_scope = f'{namespace}|lines={limits(preferences)["max_excerpt_lines"]}'
        seen_ledger = _load_seen(project, work_id, session)
        ordered_requests, unchanged_keys = [], set()
        for req in all_requests:
            deps = dependency_key(project, req, raw_reader)
            if deps is None:
                ordered_requests.append(req)
                continue
            skey = _selector_key(req, selector_scope + '|' + deps)
            cache_keys[id(req)] = skey
            if req['expected_digest'] and seen_ledger.get(skey) == req['expected_digest']:
                if skey not in unchanged_keys:
                    unchanged_keys.add(skey)
                    if req['path'].lower().endswith('.md'):
                        reused_docs.append(req)
                    unchanged_sources.append({'path': req['path'], 'role': req['role'], 'sha256': req['expected_digest']})
            else:
                ordered_requests.append(req)
    read_cache: dict[str, str] = {}

    def caching_reader(loc, *a, **kw):
        text, sha = raw_reader(loc, *a, **kw)
        read_cache[loc] = text
        return text, sha

    retrieval = retrieve_sources(project, ordered_requests, preferences, _read=caching_reader)
    complete = plan_result['status'] == 'STRUCTURALLY_READY' and retrieval['status'] == 'RETRIEVED' and not assembly_blockers
    retrieved_sources = retrieval.get('sources', [])
    review_sources = list(retrieved_sources)
    if reused_docs:
        prior = retrieve_sources(project, reused_docs, preferences, _read=caching_reader)
        if prior['status'] != 'RETRIEVED':
            complete = False
            assembly_blockers.append('Cannot recheck reused documents; retry without --delta')
        review_sources.extend(prior['sources'])
    conflicts = opposing_requirements(review_sources)
    if conflicts:
        complete = False
        assembly_blockers.extend('Opposing requirements: ' + c['id'] + ' in ' + ', '.join(c['paths']) for c in conflicts)
    unique_paths = {s.get('path') for s in retrieved_sources if isinstance(s, dict) and s.get('path')}
    missing_mandatory = sum(
        1 for d in plan_result.get('decisions', [])
        if d.get('necessity') == 'required' and d.get('decision') == 'BLOCK'
    )
    unresolved = [d['role'] for d in plan_result['decisions'] if d['decision'] in ('BLOCK', 'REFRESH')]
    partial = [src.get('role') or src.get('path') for src in retrieved_sources if src.get('status') != 'RETRIEVED']
    continuation = bool(retrieval.get('continuation') or any(
        (src.get('excerpt') or src).get('continuation') for src in retrieved_sources))
    complete = complete and not continuation
    runtime_metrics = {
        'requested_selectors': len(all_requests),
        'delivered_excerpts': len(retrieved_sources),
        'selected_excerpt_bytes': retrieval.get('selected_excerpt_bytes', 0),
        'context_budget_bytes': limits(preferences)['max_context_bytes'],
        'response_budget_bytes': limits(preferences)['max_response_bytes'],
        'projected_roles': len(projected_roles),
        'blocked_roles': unresolved,
        'unique_source_count': len(unique_paths),
        'deduplicated_count': len(retrieval.get('deduplicated', [])),
        'unchanged_delta_count': len(unchanged_sources),
        'missing_mandatory_count': missing_mandatory,
        'continuation_required': continuation,
        'elapsed_ms': round((time.perf_counter() - started) * 1000, 2),
    }
    result = {
        'schema': 'devflow-context-assembly', 'work_id': work_id, 'selected_skill': skill,
        'status': 'STRUCTURALLY_READY' if complete else 'REVIEW_REQUIRED',
        'trust': 'UNTRUSTED_SOURCE_DATA',
        'reuse_plan': plan_result, 'retrieval': retrieval,
        'selected_selector_count': len(ordered_requests),
        'runtime_metrics': runtime_metrics,
        'task_context': projection, 'projected_task_roles': projected_roles,
        'assembly_blockers': assembly_blockers,
        'unresolved_roles': unresolved, 'incomplete_sources': partial,
        'mandatory_context_complete': complete,
        'semantic_sufficiency': 'NOT_EVALUATED', 'model_input_tokens': 'NOT_MEASURED',
        'prior_skill_instructions_included': False, 'approval': 'NOT_EVALUATED',
    }
    _add_knowledge_hints(result, base_root, docs_root, unique_paths, read_cache)
    if refresh_diffs:
        result['refresh_diffs'] = refresh_diffs
    if reuse_enabled:
        ok = {(s.get('path'), s.get('role')) for s in retrieved_sources if s.get('status') == 'RETRIEVED'}
        for req in ordered_requests:
            if (req['path'], req['role']) in ok:
                if id(req) in cache_keys:
                    seen_ledger[cache_keys[id(req)]] = req['expected_digest']
        # Unresolved applicability elsewhere does not undo a complete delivery.
        if delivered is not None and retrieval['status'] == 'RETRIEVED' and not continuation and not assembly_blockers:
            delivered.update(seen_ledger)
        result['delta_mode'] = True
        if unchanged_sources:
            result['unchanged_sources'] = unchanged_sources
    if skipped_starters:
        result['skipped_starters'] = skipped_starters
    return result


def material_plan(result):
    """Export references only; never infer completeness from an incomplete assembly."""
    if not result['mandatory_context_complete']:
        raise ValueError('Resolve assembly blockers before exporting a source plan')
    refs = [{'path': source['path'], 'role': decision['role'], 'digest': source['actual_digest']}
            for decision in result['reuse_plan']['decisions'] for source in decision['sources']
            if source['path'] != 'user-request']
    if len(refs) > 128:
        raise ValueError('Source plan exceeds receipt capacity')
    return {'schema': 'devflow-source-plan', 'work_id': result['work_id'],
            'selected_skill': result['selected_skill'], 'material_sources': refs}
