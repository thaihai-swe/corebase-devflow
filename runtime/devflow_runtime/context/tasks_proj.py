"""Read-only projections of canonical task state and Level 3 execution evidence."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from ..common import IDENTIFIER, resolve_task_file
from ..limits import MAX_EVIDENCE_BYTES, MAX_FRESHNESS_ENTRIES, MAX_FRESHNESS_TOTAL_BYTES, MAX_TASK_BYTES
from ..tasks.lifecycle import selected
from ..tasks.freshness import freshness_details
from ..tasks.store import load_work
from .sources import (
    _source_reader,
    excerpt,
    git_snapshot,
    instruction_paths,
    limits,
    read_source,
    safe_file,
)

WORK_ID = re.compile('^' + IDENTIFIER + '$')


def task_selection(project: Path | str, work_id: str, task_id: str):
    if not isinstance(work_id, str) or not WORK_ID.fullmatch(work_id):
        raise ValueError('Invalid work ID')
    if not isinstance(task_id, str) or not WORK_ID.fullmatch(task_id):
        raise ValueError('Invalid task ID')
    data, digest, work = load_work(project, work_id)
    return data, selected(data, task_id) if data is not None else None, digest, work


def task_fingerprint(data: dict, task: dict) -> str:
    projection = {'task': task, 'plan': data['plan'],
                  'dependencies': [t for t in data['tasks'] if t['id'] in task['spec']['depends_on']]}
    return 'sha256:' + hashlib.sha256(json.dumps(projection, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def material_source(project: Path | str, path: str, role: str, _read=None) -> dict:
    try:
        _, digest = _read(path) if _read else read_source(project, path)
        return {'path': path, 'role': role, 'revision_or_digest': digest, 'status': 'CURRENT_AS_CHECKED'}
    except (OSError, ValueError) as exc:
        return {'path': path, 'role': role, 'revision_or_digest': 'UNKNOWN',
                'status': 'UNKNOWN' if safe_file(project, path, False).is_file() else 'MISSING', 'blocker': str(exc)}


def verification_freshness(task: dict, work: Path, project: Path | str, fresh_fn=None) -> tuple[str, list[dict]]:
    if task['verification']['status'] not in ('passed', 'failed', 'blocked'):
        return 'NOT_RUN', []
    refs = set(task['execution']['changed_files'])
    references = []
    base = Path(project).resolve()
    for target in task['spec']['targets']:
        path = safe_file(base, target, False)
        if path.is_dir():
            for index, child in enumerate(path.rglob('*')):
                if index >= MAX_FRESHNESS_ENTRIES:
                    return 'UNKNOWN', [{'path': target, 'reason': 'Target directory exceeds bounded freshness scan'}]
                relative = child.relative_to(base).as_posix()
                safe_file(base, relative, False)
                if child.is_file():
                    refs.add(relative)
        else:
            refs.add(target)
    if task['verification'].get('report'):
        references.append((work / task['verification']['report']).relative_to(base).as_posix())
    if task['verification'].get('receipt'):
        receipt_path = safe_file(base, task['verification']['receipt'], False)
        references.append(task['verification']['receipt'])
        if receipt_path.is_file():
            if receipt_path.stat().st_size > 100_000:
                return 'UNKNOWN', [{'path': task['verification']['receipt'], 'reason': 'Receipt exceeds size bound'}]
            try:
                rec_data = json.loads(receipt_path.read_text(encoding='utf-8'))
                for entry in rec_data.get('evidence', []):
                    references.append((work / entry['path']).relative_to(base).as_posix())
            except (ValueError, KeyError, TypeError):
                return 'CHANGED', [{'path': task['verification']['receipt'], 'reason': 'Malformed evaluation receipt'}]
    references.extend((work / c['evidence']).relative_to(base).as_posix()
                      for c in task['execution']['checks'] if c.get('evidence'))
    refs.update(references)
    if len(refs) > MAX_FRESHNESS_ENTRIES:
        return 'UNKNOWN', [{'path': str(work), 'reason': 'Freshness scope exceeds bounded entry limit'}]
    total = 0
    for locator in refs:
        file = safe_file(base, locator, False)
        if file.is_file():
            size = file.stat().st_size
            total += size
            if size > MAX_EVIDENCE_BYTES or total > MAX_FRESHNESS_TOTAL_BYTES:
                return 'UNKNOWN', [{'path': locator, 'reason': 'Evidence size exceeds bounded freshness limit'}]
    is_fresh, reasons = freshness_details(task, work, base) if fresh_fn is None else fresh_fn(task, work, base)
    return ('CURRENT_AS_CHECKED' if is_fresh else 'CHANGED'), reasons


def task_context(project: Path | str, work_id: str, task_id: str, preferences: dict | None = None,
                 _selection=None, _read=None, _snapshot=None) -> dict:
    options = limits(preferences)
    data, task, digest, work = _selection if _selection is not None else task_selection(project, work_id, task_id)
    read = _read or _source_reader(project)
    if data is None:
        return {'schema': 'devflow-task-context', 'level': 1, 'work_id': work_id, 'task_id': task_id,
                'status': 'REVIEW_REQUIRED',
                'blockers': ['No canonical task plan; use an existing bounded decision or create implementation-tasks.json'],
                'next_skill_auto_invoked': False}
    base = Path(project).resolve()
    plan_path = resolve_task_file(work).relative_to(base).as_posix()
    verification = {k: task['verification'].get(k) for k in ('status', 'revision', 'report')}
    observed, stale_reasons = verification_freshness(
        task, work, base, lambda t, w, p: freshness_details(t, w, p, _state=(data, work))
    )
    verification['source_state'] = observed
    if observed == 'CHANGED':
        verification['status'] = 'stale'
        verification['stale_reasons'] = stale_reasons
    dependencies, seen = [], set()
    frontier = list(task['spec']['depends_on'])
    for depth in range(options['retrieval_depth']):
        frontier_next = []
        for identifier in frontier:
            if identifier in seen:
                continue
            if len(dependencies) >= options['max_sources']:
                break
            dep = selected(data, identifier)
            dependencies.append({'id': identifier, 'execution': dep['execution']['status'],
                                 'verification': dep['verification']['status'], 'revision': dep['execution']['revision'],
                                 'depth': depth + 1, 'verification_freshness': 'NOT_CHECKED'})
            seen.add(identifier)
            frontier_next.extend(dep['spec']['depends_on'])
        frontier = list(dict.fromkeys(frontier_next + [i for i in frontier if i not in seen]))
        if not frontier:
            break
    remaining = [i for i in frontier if i not in seen]
    sources = [{'path': plan_path, 'role': 'implementation_tasks', 'revision_or_digest': 'sha256:' + digest,
                'status': 'CURRENT_AS_CHECKED'}]
    for role, ref in data['plan']['sources'].items():
        if ref is not None:
            locator = (work / ref).relative_to(base).as_posix()
            safe_file(base, locator, False)
            sources.append(material_source(base, locator, role, _read=read))
    for p in instruction_paths(base, task['spec']['targets']):
        sources.append(material_source(base, p, 'project_instructions', _read=read))
    blockers = list(task['execution']['blockers'])
    if data['plan']['approval'] != 'APPROVED':
        blockers.append('Plan approval is ' + data['plan']['approval'] + '; explicit task authorization is still required')
    for dep in dependencies:
        if dep['execution'] != 'implemented':
            blockers.append('Dependency ' + dep['id'] + ' is ' + dep['execution'])
    if verification['status'] == 'stale':
        blockers.append('Prior independent verification is stale')
    if observed == 'UNKNOWN':
        blockers.append('Verification freshness exceeds bounded inspection limits; review original evidence with host tools')
    blockers.extend('Missing material source: ' + s['path'] for s in sources if s['status'] != 'CURRENT_AS_CHECKED')
    continuation = [{'task_id': i, 'reason': 'Dependency beyond selected retrieval depth/source limit'} for i in remaining]
    if len(sources) > options['max_sources']:
        continuation.append({'reason': 'Material source references exceed max_sources; raise limit or retrieve by role'})
    return {
        'schema': 'devflow-task-context', 'level': 1, 'work_id': work_id, 'task_id': task_id,
        'status': 'PARTIAL' if continuation else 'RETRIEVED', 'trust': 'UNTRUSTED_SOURCE_DATA',
        'title': task['title'], 'spec': task['spec'], 'expected': digest,
        'plan_revision': data['plan']['revision'], 'approval': data['plan']['approval'],
        'approval_ref': data['plan'].get('approval_ref'), 'task_authorization': task['execution'].get('authorization'),
        'execution': {k: task['execution'][k] for k in ('status', 'revision', 'changed_files', 'blockers')},
        'verification': verification, 'check_count': len(task['execution']['checks']),
        'dependencies': dependencies, 'material_sources': sources[:options['max_sources']],
        'source_snapshot': (_snapshot or git_snapshot)(base),
        'task_snapshot': {'path': plan_path, 'task_id': task_id, 'plan_revision': data['plan']['revision'],
                          'fingerprint': task_fingerprint(data, task)},
        'blockers': blockers, 'continuation': continuation, 'truncated': bool(continuation),
        'readiness': 'REVIEW_REQUIRED' if blockers or continuation else 'STRUCTURALLY_AVAILABLE',
        'semantic_sufficiency': 'NOT_EVALUATED', 'next_skill_auto_invoked': False,
    }


def evidence_context(project: Path | str, work_id: str, task_id: str, failed_only: bool = False,
                     check_id: str | None = None, start_line: int = 1, preferences: dict | None = None,
                     history: bool = False, _selection=None, _read=None) -> dict:
    options = limits(preferences)
    if type(start_line) is not int or not 1 <= start_line <= 1_000_000:
        raise ValueError('Invalid evidence line range')
    data, task, digest, work = _selection if _selection is not None else task_selection(project, work_id, task_id)
    if data is None:
        return {'status': 'REVIEW_REQUIRED', 'level': 3, 'work_id': work_id, 'task_id': task_id,
                'blockers': ['No canonical task plan execution evidence; inspect bounded-change evidence instead']}
    base = Path(project).resolve()
    read = _read or _source_reader(base)
    if _selection is not None:
        locator = resolve_task_file(work).relative_to(base).as_posix()
        _, observed = read(locator, MAX_TASK_BYTES)
        if observed != 'sha256:' + digest:
            return {'status': 'REVIEW_REQUIRED', 'level': 3, 'work_id': work_id, 'task_id': task_id,
                    'blockers': ['Canonical task plan changed during retrieval; reload before relying on evidence summaries']}
    checks = list(task['execution']['checks'])
    if history:
        for previous in task['execution'].get('history', []):
            checks.extend(previous.get('checks', []))
    unique = {}
    for check in checks:
        unique.setdefault(json.dumps(check, sort_keys=True), check)
    selected_checks = [c for c in unique.values()
                       if (not failed_only or c['result'] == 'FAIL') and (check_id is None or c['id'] == check_id)]
    output = []
    for check in selected_checks[:options['max_sources']]:
        row = {k: check.get(k) for k in ('id', 'result', 'exit_code', 'command', 'revision', 'environment', 'timestamp')}
        row.update(evidence=check.get('evidence'), expected_sha256=check.get('sha256'), source_state='UNKNOWN')
        if check.get('evidence'):
            path = (work / check['evidence']).relative_to(base).as_posix()
            source = safe_file(base, path, False)
            row['path'] = path
            if not source.is_file():
                row['source_state'] = 'MISSING'
            elif source.stat().st_size > MAX_EVIDENCE_BYTES:
                row['source_state'] = 'UNKNOWN'
                row['blocker'] = 'Evidence exceeds bounded read size; use host tools for the original file'
            else:
                try:
                    content, actual = read(path, MAX_EVIDENCE_BYTES)
                except (ValueError, OSError) as exc:
                    row['blocker'] = str(exc)
                    output.append(row)
                    continue
                row['sha256'] = actual
                row['source_state'] = 'CURRENT_AS_CHECKED' if actual[7:] == check.get('sha256') else 'CHANGED'
                if check_id is not None:
                    row['excerpt'] = excerpt(content, path, actual, start_line, options['max_excerpt_lines'])
        output.append(row)
    partial = len(output) < len(selected_checks) or any(r.get('excerpt', {}).get('truncated') for r in output)
    unavailable = any(r['source_state'] != 'CURRENT_AS_CHECKED' for r in output)
    missing = check_id is not None and not output
    return {
        'schema': 'devflow-context-evidence', 'level': 3, 'work_id': work_id, 'task_id': task_id,
        'status': 'PARTIAL' if partial else 'MISSING' if missing else 'REVIEW_REQUIRED' if unavailable else 'RETRIEVED',
        'trust': 'UNTRUSTED_SOURCE_DATA',
        'checks': output, 'matching_check_count': len(selected_checks), 'truncated': partial,
        'outcome_counts': {state: sum(c['result'] == state for c in selected_checks) for state in ('PASS', 'FAIL', 'BLOCKED', 'NOT_RUN')},
        'omitted_check_count': len(selected_checks) - len(output),
        'continuation': {'action': 'Select a check-id and line range; use --history for prior attempts'} if partial else None,
        'verification': task['verification']['status'], 'interpretation': 'NOT_PERFORMED',
    }
