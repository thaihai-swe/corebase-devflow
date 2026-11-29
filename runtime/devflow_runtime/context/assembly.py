"""Priority-ordered context assembly with compact REFRESH diff summaries."""
from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path

from ..common import bounded_json, project_file
from .handoff import auto_reuse
from .retrieval import retrieve_sources
from .sources import _source_reader, _source_snapshot, redact
from .tasks_proj import task_context

_HIGH_PRIORITY_ROLES = frozenset({
    'acceptance_criteria', 'work_requirements', 'planned_tests', 'test_specification',
    'implementation_tasks', 'approved_or_authorized_task',
})


def _git_refresh_diff(project: Path | str, locator: str, max_lines: int = 15) -> list[str] | None:
    """Return a bounded unified diff against HEAD when a REFRESH source changed."""
    if not (Path(project) / '.git').exists():
        return None
    import subprocess
    try:
        proc = subprocess.run(
            ['git', '-C', str(project), 'diff', '--unified=1', '--no-color', 'HEAD', '--', locator],
            capture_output=True, text=True, timeout=5, env=dict(os.environ, GIT_OPTIONAL_LOCKS='0'),
        )
        if proc.returncode == 0 and proc.stdout.strip():
            lines = redact(proc.stdout).splitlines()
            return lines[:max_lines]
    except (OSError, subprocess.SubprocessError):
        pass
    return None


SEEN_MAX_ENTRIES = 256


def _seen_path(project: Path | str, work_id: str) -> Path:
    return project_file(project, f'.corebase-devflow/cache/seen/{work_id}.json', required=False)


def _selector_key(req: dict) -> str:
    return req['path'] + '|' + '|'.join(f'{k}={req[k]}' for k in ('heading', 'reference', 'symbol') if k in req)


def _load_seen(project: Path | str, work_id: str) -> dict:
    """Digests emitted to the host in earlier --delta calls (disposable cache, never authoritative)."""
    try:
        path = _seen_path(project, work_id)
        if path.is_file():
            data = bounded_json(path, 65_536).get('seen', {})
            return {k: v for k, v in data.items() if isinstance(k, str) and isinstance(v, str)}
    except (ValueError, OSError, AttributeError):
        pass
    return {}


def _save_seen(project: Path | str, work_id: str, seen: dict) -> None:
    path = _seen_path(project, work_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    trimmed = dict(list(seen.items())[-SEEN_MAX_ENTRIES:])
    payload = json.dumps({'schema': 'devflow-seen-v1', 'work_id': work_id, 'seen': trimmed},
                         sort_keys=True, separators=(',', ':')).encode()
    fd, temp = tempfile.mkstemp(dir=path.parent, prefix='.seen-', suffix='.tmp')
    try:
        with os.fdopen(fd, 'wb') as file:
            file.write(payload)
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def assemble_context(kit: Path | str, project: Path | str, work_id: str, skill: str,
                     from_skill: str | None = None, not_applicable=(), source_bindings=(),
                     detail_selectors=(), preferences: dict | None = None,
                     host_context=None, objective: str | None = None,
                     task_id: str | None = None, delta: bool = False) -> dict:
    """Assemble selected skill inputs in priority order (mandatory ACs/tests first, then design/extras)."""
    snap = _source_snapshot(project)
    plan_result = auto_reuse(kit, project, work_id, skill, from_skill, not_applicable,
                             source_bindings, host_context, objective, task_id=task_id, _snapshot=snap)
    choices = {}
    roles = {d['role'] for d in plan_result['decisions']}
    for kind, entry in detail_selectors:
        if kind not in ('heading', 'reference', 'symbol') or '=' not in entry:
            raise ValueError('Expected selector ROLE=VALUE')
        role, value = entry.split('=', 1)
        if role not in roles or role in choices or not value.strip():
            raise ValueError('Unknown role, duplicate or empty selector')
        choices[role] = {kind: value}

    priority_reqs, secondary_reqs = [], []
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
            if not is_high and role not in choices and source['path'].startswith('docs/'):
                from ..common import document_status
                p_cand = Path(project).resolve() / source['path']
                if p_cand.is_file() and not p_cand.is_symlink():
                    try:
                        if document_status(p_cand.read_text(encoding='utf-8', errors='replace')) == 'NOT_STARTED':
                            skipped_starters.append({'path': source['path'], 'role': role, 'status': 'NOT_STARTED'})
                            continue
                    except OSError:
                        pass
            if source['decision'] == 'REFRESH':
                diff_lines = _git_refresh_diff(project, source['path'])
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
            if is_high:
                priority_reqs.append(req)
            else:
                secondary_reqs.append(req)

    # Priority-ordered budgeting: mandatory ACs/tests/specs always precede optional/secondary sources (9.6).
    ordered_requests = priority_reqs + secondary_reqs
    unchanged_sources, seen_ledger, all_requests = [], {}, ordered_requests
    if delta:
        # Caller asserts the same host session continues; unchanged digests are not re-sent.
        seen_ledger = _load_seen(project, work_id)
        ordered_requests, unchanged_keys = [], set()
        for req in all_requests:
            if seen_ledger.get(_selector_key(req)) == req['expected_digest']:
                if _selector_key(req) not in unchanged_keys:
                    unchanged_keys.add(_selector_key(req))
                    unchanged_sources.append({'path': req['path'], 'role': req['role'], 'sha256': req['expected_digest']})
            else:
                ordered_requests.append(req)
    retrieval = retrieve_sources(project, ordered_requests, preferences, _read=_source_reader(project, snap))
    complete = plan_result['status'] == 'STRUCTURALLY_READY' and retrieval['status'] == 'RETRIEVED' and not assembly_blockers
    result = {
        'schema': 'devflow-context-assembly-v1', 'work_id': work_id, 'selected_skill': skill,
        'status': 'STRUCTURALLY_READY' if complete else 'REVIEW_REQUIRED',
        'reuse_plan': plan_result, 'retrieval': retrieval,
        'selected_selector_count': len(ordered_requests),
        'task_context': projection, 'projected_task_roles': projected_roles,
        'assembly_blockers': assembly_blockers,
        'semantic_sufficiency': 'NOT_EVALUATED', 'model_input_tokens': 'NOT_MEASURED',
        'prior_skill_instructions_included': False, 'approval': 'NOT_EVALUATED',
    }
    if refresh_diffs:
        result['refresh_diffs'] = refresh_diffs
    if delta:
        ok = {(s.get('path'), s.get('role')) for s in retrieval.get('sources', []) if s.get('status') == 'RETRIEVED'}
        for req in ordered_requests:
            if (req['path'], req['role']) in ok:
                seen_ledger[_selector_key(req)] = req['expected_digest']
        _save_seen(project, work_id, seen_ledger)
        result['delta_mode'] = True
        if unchanged_sources:
            result['unchanged_sources'] = unchanged_sources
    if skipped_starters:
        result['skipped_starters'] = skipped_starters
    return result
