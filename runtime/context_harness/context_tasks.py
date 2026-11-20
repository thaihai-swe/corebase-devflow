"""Read-only projections of canonical task state and evidence; no shadow ledger."""
import sys
from pathlib import Path
_runtime_home = Path(__file__).resolve().parent.parent
for _folder in (_runtime_home, _runtime_home / 'validators', _runtime_home / 'context_harness'):
    sys.path.insert(0, str(_folder))

import hashlib
import json
import re
from context_sources import (safe_file, read_source, limits, git_snapshot, instruction_paths, MAX_EVIDENCE_BYTES, _source_reader)

from common import IDENTIFIER
WORK_ID = re.compile('^' + IDENTIFIER + '$')


def task_modules():
    """Use the canonical task parser and lifecycle; never parse another task format."""
    try:
        from tasks.store import load_work
        from tasks.lifecycle import selected, freshness
    except SystemExit as exc:
        raise ValueError(str(exc)) from None
    return load_work, selected, freshness


def task_selection(project, work_id, task_id):
    if not isinstance(work_id, str) or not WORK_ID.fullmatch(work_id):
        raise ValueError('Invalid work ID')
    if not isinstance(task_id, str) or not WORK_ID.fullmatch(task_id):
        raise ValueError('Invalid task ID')
    load_work, select, _ = task_modules()
    data, digest, work = load_work(project, work_id)
    return data, select(data, task_id) if data is not None else None, digest, work


def task_fingerprint(data, task):
    """Selected canonical projection; unrelated task progress does not change this hash."""
    projection = {'task': task, 'plan': data['plan'],
                  'dependencies': [t for t in data['tasks'] if t['id'] in task['spec']['depends_on']]}
    return 'sha256:' + hashlib.sha256(json.dumps(projection, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def material_source(project, path, role, _read=None):
    try:
        _, digest = _read(path) if _read else read_source(project, path)
        return {'path': path, 'role': role, 'revision_or_digest': digest, 'status': 'CURRENT_AS_CHECKED'}
    except (OSError, ValueError) as exc:
        return {'path': path, 'role': role, 'revision_or_digest': 'UNKNOWN',
                'status': 'UNKNOWN' if safe_file(project,path,False).is_file() else 'MISSING', 'blocker': str(exc)}


def verification_freshness(task, work, project, fresh):
    """Bound every canonical freshness read before calling the shared lifecycle check."""
    if task['verification']['status'] not in ('passed', 'failed', 'blocked'):
        return 'NOT_RUN'
    refs = set(task['execution']['changed_files'])
    references = []
    for target in task['spec']['targets']:
        path = safe_file(project, target, False)
        if path.is_dir():
            for index, child in enumerate(path.rglob('*')):
                if index >= 128:
                    return 'UNKNOWN'
                relative = child.relative_to(project).as_posix()
                safe_file(project, relative, False)
                if child.is_file():
                    refs.add(relative)
        else:
            refs.add(target)
    for field in ('report',):
        if task['verification'].get(field):
            references.append((work / task['verification'][field]).relative_to(project).as_posix())
    if task['verification'].get('receipt'):
        receipt = safe_file(project, task['verification']['receipt'], False)
        references.append(task['verification']['receipt'])
        if receipt.is_file():
            if receipt.stat().st_size > 100000:
                return 'UNKNOWN'
            try:
                data = json.loads(receipt.read_text(encoding='utf-8'))
                for entry in data.get('evidence', []):
                    references.append((work / entry['path']).relative_to(project).as_posix())
            except (ValueError, KeyError, TypeError):
                return 'CHANGED'
    references.extend((work / c['evidence']).relative_to(project).as_posix()
                      for c in task['execution']['checks'] if c.get('evidence'))
    refs.update(references)
    if len(refs) > 128:
        return 'UNKNOWN'
    total = 0
    for locator in refs:
        file = safe_file(project, locator, False)
        if file.is_file():
            size = file.stat().st_size
            total += size
            if size > MAX_EVIDENCE_BYTES or total > 8 * 1024 * 1024:
                return 'UNKNOWN'
    return 'CURRENT_AS_CHECKED' if fresh(task, work, project) else 'CHANGED'


def task_context(project, work_id, task_id, preferences=None):
    return _task_context(project, work_id, task_id, preferences)


def _task_context(project, work_id, task_id, preferences=None, _selection=None, _read=None, _snapshot=None):
    options = limits(preferences)
    data, task, digest, work = _selection if _selection is not None else task_selection(project, work_id, task_id)
    read = _read or _source_reader(project)
    if data is None:
        return {'schema': 'devflow-task-context-v1', 'level': 1, 'work_id': work_id, 'task_id': task_id,
                'status': 'REVIEW_REQUIRED', 'blockers': ['No canonical YAML task plan; use an existing bounded decision or explicitly migrate legacy work'],
                'legacy_compatible': True, 'next_skill_auto_invoked': False}
    _, select, fresh = task_modules()
    project = Path(project).resolve()
    plan_path = (work / 'implementation-tasks.yaml').relative_to(project).as_posix()
    verification = {k: task['verification'].get(k) for k in ('status', 'revision', 'report')}
    observed = verification_freshness(task, work, project,
        lambda task, work, project: fresh(task, work, project, _state=(data, work)))
    verification['source_state'] = observed
    if observed == 'CHANGED':
        verification['status'] = 'stale'
    dependencies, remaining, seen = [], list(task['spec']['depends_on']), set()
    frontier = list(remaining)
    for depth in range(options['retrieval_depth']):
        frontier_next = []
        for identifier in frontier:
            if identifier in seen:
                continue
            if len(dependencies) >= options['max_sources']:
                break
            dep = select(data, identifier)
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
            locator = (work / ref).relative_to(project).as_posix()
            safe_file(project, locator, False)
            sources.append(material_source(project, locator, role, _read=read))
    instructions = instruction_paths(project, task['spec']['targets'])
    sources.extend(material_source(project, p, 'project_instructions', _read=read) for p in instructions)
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
    return {'schema': 'devflow-task-context-v1', 'level': 1, 'work_id': work_id, 'task_id': task_id,
            'status': 'PARTIAL' if continuation else 'RETRIEVED', 'title': task['title'], 'spec': task['spec'],
            'plan_revision': data['plan']['revision'], 'approval': data['plan']['approval'],
            'approval_ref': data['plan'].get('approval_ref'), 'task_authorization': task['execution'].get('authorization'),
            'execution': {k: task['execution'][k] for k in ('status', 'revision', 'changed_files', 'blockers')},
            'verification': verification, 'check_count': len(task['execution']['checks']),
            'dependencies': dependencies, 'material_sources': sources[:options['max_sources']],
            'source_snapshot': (_snapshot or git_snapshot)(project),
            'task_snapshot': {'path': plan_path, 'task_id': task_id, 'plan_revision': data['plan']['revision'],
                              'fingerprint': task_fingerprint(data, task)},
            'blockers': blockers, 'continuation': continuation, 'truncated': bool(continuation),
            'readiness': 'REVIEW_REQUIRED' if blockers or continuation else 'STRUCTURALLY_AVAILABLE',
            'semantic_sufficiency': 'NOT_EVALUATED', 'next_skill_auto_invoked': False}


def evidence_context(project, work_id, task_id, failed_only=False, check_id=None, start_line=1, preferences=None, history=False):
    return _evidence_context(project, work_id, task_id, failed_only, check_id, start_line, preferences, history)


def _evidence_context(project, work_id, task_id, failed_only=False, check_id=None, start_line=1, preferences=None, history=False, _selection=None, _read=None):
    options = limits(preferences)
    if type(start_line) is not int or not 1 <= start_line <= 1000000:
        raise ValueError('Invalid evidence line range')
    data, task, digest, work = _selection if _selection is not None else task_selection(project, work_id, task_id)
    if data is None:
        return {'status': 'REVIEW_REQUIRED', 'level': 3, 'work_id': work_id, 'task_id': task_id,
                'blockers': ['No YAML execution evidence; inspect explicitly referenced bounded-change evidence instead']}
    project = Path(project).resolve()
    read = _read or _source_reader(project)
    if _selection is not None:
        locator = (work / 'implementation-tasks.yaml').relative_to(project).as_posix()
        _, observed = read(locator, 2_000_000)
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
    selected_checks = [c for c in unique.values() if (not failed_only or c['result'] == 'FAIL') and (check_id is None or c['id'] == check_id)]
    output = []
    for check in selected_checks[:options['max_sources']]:
        row = {k: check.get(k) for k in ('id', 'result', 'exit_code', 'command', 'revision', 'environment', 'timestamp')}
        row.update(evidence=check.get('evidence'), expected_sha256=check.get('sha256'), source_state='UNKNOWN')
        if check.get('evidence'):
            path = (work / check['evidence']).relative_to(project).as_posix()
            source = safe_file(project, path, False)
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
                    from context_sources import excerpt
                    row['excerpt'] = excerpt(content, path, actual, start_line, options['max_excerpt_lines'])
        output.append(row)
    partial = len(output) < len(selected_checks) or any(r.get('excerpt', {}).get('truncated') for r in output)
    unavailable = any(r['source_state'] != 'CURRENT_AS_CHECKED' for r in output)
    missing = check_id is not None and not output
    return {'schema': 'devflow-context-evidence-v1', 'level': 3, 'work_id': work_id, 'task_id': task_id,
            'status': 'PARTIAL' if partial else 'MISSING' if missing else 'REVIEW_REQUIRED' if unavailable else 'RETRIEVED',
            'checks': output, 'matching_check_count': len(selected_checks), 'truncated': partial,
            'outcome_counts': {state: sum(c['result'] == state for c in selected_checks) for state in ('PASS','FAIL','BLOCKED','NOT_RUN')},
            'omitted_check_count': len(selected_checks) - len(output),
            'continuation': {'action': 'Select a check-id and line range; use --history for prior attempts'} if partial else None,
            'verification': task['verification']['status'], 'interpretation': 'NOT_PERFORMED',
            'note': 'Outcomes are recorded execution data; changed or missing evidence cannot support a new PASS claim.'}
