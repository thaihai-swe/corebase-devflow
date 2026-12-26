"""Verification freshness and transitive prerequisite checks."""
from __future__ import annotations
from pathlib import Path
from ..workflow.workspace import resolve_task_file
from ..limits import MAX_EVIDENCE_BYTES, MAX_FRESHNESS_ENTRIES, MAX_FRESHNESS_TOTAL_BYTES, MAX_RECEIPT_BYTES
from .schema import local
from .authorization import receipt
from .evidence import check_scope, current_checks, evaluation_entries, evidence, file_digest, scope_digest, snapshot


def verification_freshness(task, work: Path, project, *, inspect_path, _state=None):
    """Bound projection reads using the caller's path policy before checking digests."""
    verification = task['verification']
    if verification['status'] not in ('passed', 'failed', 'blocked'):
        return 'NOT_RUN', []
    base = Path(project).resolve()
    refs = set(task['execution']['changed_files'])
    for target in task['spec']['targets']:
        path = inspect_path(base, target, False)
        if not path.is_dir():
            refs.add(target)
            continue
        for index, child in enumerate(path.rglob('*')):
            if index >= MAX_FRESHNESS_ENTRIES:
                return 'UNKNOWN', [{'path': target, 'reason': 'Target directory exceeds bounded freshness scan'}]
            relative = child.relative_to(base).as_posix()
            inspect_path(base, relative, False)
            if child.is_file():
                refs.add(relative)
    if verification.get('report'):
        refs.add((work / verification['report']).relative_to(base).as_posix())
    ref = verification.get('receipt')
    if ref:
        path = inspect_path(base, ref, False)
        refs.add(ref)
        if path.is_file():
            if path.stat().st_size > MAX_RECEIPT_BYTES:
                return 'UNKNOWN', [{'path': ref, 'reason': 'Receipt exceeds size bound'}]
            try:
                entries = evaluation_entries(receipt(base, ref))
                refs.update((work / entry['path']).relative_to(base).as_posix() for entry in entries)
            except ValueError:
                return 'CHANGED', [{'path': ref, 'reason': 'Malformed evaluation receipt'}]
    refs.update((work / c['evidence']).relative_to(base).as_posix()
                for c in task['execution']['checks'] if c.get('evidence'))
    if len(refs) > MAX_FRESHNESS_ENTRIES:
        return 'UNKNOWN', [{'path': str(work), 'reason': 'Freshness scope exceeds bounded entry limit'}]
    total = 0
    for locator in sorted(refs):
        file = inspect_path(base, locator, False)
        if file.is_file():
            size = file.stat().st_size
            total += size
            if size > MAX_EVIDENCE_BYTES or total > MAX_FRESHNESS_TOTAL_BYTES:
                return 'UNKNOWN', [{'path': locator, 'reason': 'Evidence size exceeds bounded freshness limit'}]
    current, reasons = freshness_details(task, work, base, _state=_state)
    return ('CURRENT_AS_CHECKED' if current else 'CHANGED'), reasons


def quality_ready(project: Path | str, work_id: str, identifier: str, *, _state=None) -> bool:
    config = local(project, '.corebase-devflow/config/quality-gates.json')
    if not config.is_file():
        return True
    from ..quality import evaluate
    result = evaluate(project, work_id, task_id=identifier, check_verification=False, _state=_state)
    required = [g for g in result.get('gates', []) if g['applicability'] == 'required']
    return not required or result['status'] == 'PASS'


def local_freshness(task: dict, work: Path | str, project: Path | str, *, _state=None) -> tuple[bool, list[dict]]:
    """Return (is_fresh, stale_reasons) identifying exact files/digests that invalidated verification."""
    verification = task['verification']
    execution = task['execution']
    if verification['status'] == 'not_run' and execution['status'] == 'implemented' and 'snapshot' in execution:
        try:
            if snapshot(task, project) != execution['snapshot']:
                return False, [{'path': task['id'], 'reason': 'Implementation changed since finish'}]
        except (ValueError, OSError) as exc:
            return False, [{'path': task['id'], 'reason': str(exc)}]
    if verification['status'] not in ('passed', 'failed', 'blocked'):
        return True, []
    reasons = []
    try:
        if verification['status'] == 'passed' and local(project, '.corebase-devflow/config/quality-gates.json').is_file():
            if _state is None:
                from .store import load
                data, _ = load(resolve_task_file(work), project)
                _state = (data, work)
            data, _ = _state
            if not quality_ready(project, data['work_id'], task['id'], _state=_state):
                reasons.append({'path': '.corebase-devflow/config/quality-gates.json', 'reason': 'Required quality gate is not current PASS'})
        if verification['revision'] != task['execution']['revision']:
            reasons.append({'path': 'execution.revision', 'reason': 'Execution revision changed',
                            'expected': verification['revision'], 'actual': task['execution']['revision']})
        expected_snap = verification.get('snapshot') or {}
        actual_snap = snapshot(task, project)
        if expected_snap != actual_snap:
            for path in sorted(set(expected_snap) | set(actual_snap)):
                if expected_snap.get(path) != actual_snap.get(path):
                    reasons.append({'path': path, 'reason': 'Scoped file changed since verification',
                                    'expected': expected_snap.get(path, 'ABSENT'), 'actual': actual_snap.get(path, 'ABSENT')})
        current_scope = scope_digest(actual_snap)
        for check in current_checks(task['execution'], verification['revision']):
            if check['result'] == 'PASS':
                try:
                    check_scope(check, current_scope)
                except ValueError as exc:
                    reasons.append({'path': check['evidence'], 'reason': str(exc)})
        report = local(work, verification['report'], True)
        obs_report, total = file_digest(report, MAX_EVIDENCE_BYTES)
        if obs_report != verification.get('report_sha256'):
            reasons.append({'path': verification['report'], 'reason': 'Verification report digest changed',
                            'expected': verification.get('report_sha256'), 'actual': obs_report})
        receipt_path = local(project, verification['receipt'], True)
        obs_receipt, size = file_digest(receipt_path, MAX_RECEIPT_BYTES)
        total += size
        if obs_receipt != verification.get('receipt_sha256'):
            reasons.append({'path': verification['receipt'], 'reason': 'Evaluation receipt digest changed',
                            'expected': verification.get('receipt_sha256'), 'actual': obs_receipt})
        evaluation = receipt(project, verification['receipt'])
        entries = evaluation_entries(evaluation)
        executed = [check for check in task['execution']['checks'] if check['result'] in ('PASS', 'FAIL')]
        if len(entries) + len(executed) > MAX_FRESHNESS_ENTRIES:
            raise ValueError('Evidence freshness entry limit exceeded')
        for entry in entries:
            independent = local(work, entry['path'], True)
            obs, size = file_digest(independent, min(MAX_EVIDENCE_BYTES, MAX_FRESHNESS_TOTAL_BYTES - total))
            total += size
            if obs != entry['sha256']:
                reasons.append({'path': entry['path'], 'reason': 'Independent evidence digest changed',
                                'expected': entry['sha256'], 'actual': obs})
        for check in executed:
            try:
                total += evidence(work, check, MAX_FRESHNESS_TOTAL_BYTES - total)
            except (ValueError, OSError) as exc:
                reasons.append({'path': str(check.get('evidence')), 'reason': str(exc)})
    except (ValueError, OSError) as exc:
        reasons.append({'path': str(work), 'reason': str(exc)})
    return (not reasons), reasons


def freshness(task: dict, work: Path | str, project: Path | str, *, _state=None) -> bool:
    is_fresh, _ = freshness_details(task, work, project, _state=_state)
    return is_fresh


def dependency_problem(task, state):
    if task['execution']['status'] != 'implemented':
        return 'Dependency not implemented'
    if state in ('failed', 'blocked', 'stale'):
        return 'Dependency verification is ' + state
    return None


def ancestors(task, data):
    by_id = {t['id']: t for t in data['tasks']}
    pending = list(task['spec']['depends_on'])
    seen = set()
    while pending:
        tid = pending.pop()
        if tid not in seen:
            seen.add(tid)
            parent = by_id[tid]
            yield parent
            pending.extend(parent['spec']['depends_on'])


def upstream_digest(task, data):
    return scope_digest({t['id']: [t['execution']['revision'], t['execution'].get('snapshot')]
                         for t in ancestors(task, data)})


def upstream_problems(task, data, work, project, cache=None):
    """Reuse file checks only within one read-only projection."""
    if not task['spec']['depends_on']:
        return []
    cache = {} if cache is None else cache
    problems = []
    for parent in ancestors(task, data):
        tid = parent['id']
        if tid not in cache:
            review = parent['verification']
            problem = dependency_problem(parent, review['status'])
            if not problem:
                if not local_freshness(parent, work, project, _state=(data, work))[0]:
                    problem = 'Dependency verification is stale'
                if review.get('upstream_digest') and upstream_digest(parent, data) != review['upstream_digest']:
                    problem = 'Dependency baseline changed'
            cache[tid] = problem
        if cache[tid]:
            problems.append({'path': tid, 'reason': cache[tid]})
    return problems


def freshness_details(task, work, project, *, _state=None, _cache=None):
    fresh, reasons = local_freshness(task, work, project, _state=_state)
    if task['verification']['status'] != 'passed' or not task['spec']['depends_on']:
        return fresh, reasons
    if _state is None:
        from .store import load
        data, _ = load(resolve_task_file(work), project)
    else:
        data, _ = _state
    reasons.extend(upstream_problems(task, data, work, project, _cache))
    recorded = task['verification'].get('upstream_digest')
    if recorded and upstream_digest(task, data) != recorded:
        reasons.append({'path': 'depends_on', 'reason': 'Upstream implementation changed since verification'})
    return not reasons, reasons
