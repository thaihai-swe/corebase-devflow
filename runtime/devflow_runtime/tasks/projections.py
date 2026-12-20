"""Read-only task detail, readiness and dependency graph projections."""
from __future__ import annotations

from pathlib import Path

from .lifecycle import IMPLEMENT, VERIFY, selected
from .freshness import freshness_details, upstream_problems


def view(data: dict, task: dict, token: str, work: Path, project: Path,
         deps: bool = False, history: bool = False) -> dict:
    execution = dict(task['execution'])
    verification = dict(task['verification'])
    is_fresh, stale_reasons = freshness_details(task, work, project, _state=(data, work))
    if not is_fresh:
        verification['status'] = 'stale'
        verification['stale_reasons'] = stale_reasons
    if not history:
        execution.pop('history', None)
        verification.pop('history', None)
    result = {
        'work_id': data['work_id'], 'plan_revision': data['plan']['revision'],
        'approval': data['plan']['approval'], 'expected': token,
        'task_id': task['id'], 'title': task['title'], 'spec': task['spec'],
        'sources': data['plan']['sources'], 'execution': execution, 'verification': verification,
    }
    if deps:
        result['dependencies'] = []
        for dep in (selected(data, i) for i in task['spec']['depends_on']):
            dep_fresh, _ = freshness_details(dep, work, project, _state=(data, work))
            result['dependencies'].append({
                'id': dep['id'], 'status': dep['execution']['status'],
                'verification': dep['verification']['status'] if dep_fresh else 'stale',
            })
    return result


def mutation_summary(task_view: dict, action: str, check=None) -> dict:
    """AI-facing update. The full view remains available via task show."""
    execution = task_view['execution']
    verification = task_view['verification']
    result = {key: task_view[key] for key in ('work_id', 'task_id', 'expected', 'approval')}
    result.update(status='UPDATED', action=action, execution=execution['status'],
                  verification=verification['status'], check_count=len(execution['checks']),
                  details='task show')
    if execution['blockers']:
        result['blockers'] = execution['blockers']
    if verification.get('stale_reasons'):
        result['stale_reasons'] = verification['stale_reasons']
    if action == 'progress':
        result['changed_file_count'] = len(execution['changed_files'])
    elif action == 'check':
        result['check'] = {key: check[key] for key in ('id', 'result', 'exit_code', 'revision', 'evidence')}
    elif action == 'finish':
        result['revision'] = execution['revision']
    elif action == 'verify':
        result['report'] = verification.get('report')
    return result


def next_ready_task(data: dict, work: Path | str, project: Path | str, token: str = '') -> dict:
    """Deterministically select the next unblocked task (in_progress first, else first ready pending task)."""
    cache = {}
    reviews, ready_pending, in_progress, blocked_ids, issues = {}, [], [], [], {}
    for task in data['tasks']:
        tid = task['id']
        state = task['execution']['status']
        if state == 'implemented':
            fresh, reasons = freshness_details(task, work, project, _state=(data, work), _cache=cache)
            reviews[tid] = task['verification']['status'] if fresh else 'stale'
            if reasons:
                issues[tid] = reasons
            continue
        problems = upstream_problems(task, data, work, project, cache)
        if problems or state == 'blocked':
            blocked_ids.append(tid)
            issues[tid] = problems or [{'path': tid, 'reason': msg} for msg in task['execution']['blockers']]
        else:
            (in_progress if state == 'in_progress' else ready_pending).append(task)
    all_done = len(reviews) == len(data['tasks'])
    chosen = in_progress[0] if in_progress else (ready_pending[0] if ready_pending else None)
    blockers = []
    if data['plan']['approval'] != 'APPROVED':
        blockers.append(f'plan.approval is {data["plan"]["approval"]}; run `corebase-devflow task approve` before implementing')
    if blockers:
        status = 'BLOCKED'
    elif all_done:
        status = 'ALL_IMPLEMENTED'
    elif chosen is None:
        status = 'BLOCKED'
        blockers.append('No ready task; resolve blocked tasks or incomplete dependencies')
    else:
        status = 'READY'
    wid = data['work_id']
    suggested = []
    action_id = chosen['id'] if chosen else None
    skill = IMPLEMENT
    if data['plan']['approval'] != 'APPROVED':
        delivery, skill, reason = 'AWAITING_APPROVAL', 'human-plan-approval', blockers[0]
        suggested.append(f'corebase-devflow task approve --work-id {wid} --expected {token or "DIGEST"} --actor REVIEWER --note NOTE')
    elif 'failed' in reviews.values():
        action_id = next(tid for tid, state in reviews.items() if state == 'failed')
        delivery = 'REWORK_REQUIRED'
        reason = f'{action_id}: independent verification failed; obtain explicit rework authorization'
        blockers.append(reason)
        suggested.append(f'corebase-devflow task authorize --work-id {wid} --skill {IMPLEMENT} --task-id {action_id} --rework --actor NAME --note DECISION')
    elif chosen is not None:
        tid = chosen['id']
        delivery = 'READY' if chosen['execution']['status'] == 'pending' else 'IN_PROGRESS'
        reason = f'{tid}: {chosen["execution"]["status"]}; confirm scope and authorization before continuing'
        suggested.append(f'corebase-devflow context assemble --work-id {wid} --skill {IMPLEMENT} --task-id {tid}')
        if delivery == 'READY':
            suggested.append(f'corebase-devflow task start {tid} --work-id {wid} --expected {token or "DIGEST"} --authorization AUTH_FILE')
        else:
            suggested.append(f'corebase-devflow task check {tid} --work-id {wid} --expected {token or "DIGEST"} --authorization AUTH_FILE --run -- <test-cmd>')
    elif not all_done and not {'blocked', 'stale'}.intersection(reviews.values()):
        delivery = 'BLOCKED'
        action_id = next((t['id'] for t in data['tasks'] if t['execution']['status'] == 'blocked'), blocked_ids[0])
        reason = action_id + ': resolve blocker before resuming: ' + '; '.join(row['reason'] for row in issues[action_id])
        blockers.append(reason)
    else:
        delivery, skill, reason = 'VERIFIED', None, 'All tasks have current independent PASS; release not authorized'
        for state, outcome, message in (
            ('blocked', 'VERIFICATION_BLOCKED', 'resolve verification prerequisites'),
            ('stale', 'STALE', 'inspect stale inputs and reassess; changed implementation requires authorized rework'),
            ('not_run', 'AWAITING_VERIFICATION', 'obtain independent verification'),
        ):
            if state in reviews.values():
                action_id = next(tid for tid, value in reviews.items() if value == state)
                delivery, skill, reason = outcome, VERIFY, f'{action_id}: {message}'
                if state != 'not_run':
                    blockers.append(reason)
                suggested.append(f'corebase-devflow context assemble --work-id {wid} --skill {VERIFY} --task-id {action_id}')
                break
    return {
        'schema': 'devflow-task-next',
        'delivery_status': delivery, 'verification_states': reviews, 'action_task_id': action_id,
        'recommended_next_manual_skill': skill, 'reason': reason,
        'status': status,
        'work_id': wid,
        'plan_approval': data['plan']['approval'],
        'expected': token,
        'task_id': chosen['id'] if chosen else None,
        'title': chosen['title'] if chosen else None,
        'execution_status': chosen['execution']['status'] if chosen else None,
        'ready_tasks': [t['id'] for t in in_progress + ready_pending],
        'blocked_tasks': blocked_ids, 'task_issues': issues,
        'blockers': blockers,
        'suggested_commands': suggested,
        'approval': 'NOT_EVALUATED',
        'next_skill_auto_invoked': False,
    }


def task_graph(data: dict, work: Path | str, project: Path | str) -> dict:
    """Build a task dependency DAG with live execution/verification states in JSON, ASCII, and Mermaid."""
    icons = {'pending': '[ ]', 'in_progress': '[~]', 'implemented': '[x]', 'blocked': '[!]'}
    nodes, edges, ascii_lines = [], [], []
    mermaid_lines = ['graph TD']
    for t in data['tasks']:
        is_fresh, _ = freshness_details(t, work, project, _state=(data, work))
        vstat = t['verification']['status'] if is_fresh else 'stale'
        ex = t['execution']['status']
        deps = list(t['spec']['depends_on'])
        nodes.append({'id': t['id'], 'title': t['title'], 'execution': ex, 'verification': vstat, 'depends_on': deps})
        dep_note = f' <- {", ".join(deps)}' if deps else ''
        ascii_lines.append(f'{icons.get(ex, "[?]")} {t["id"]}: {t["title"]} ({ex}/{vstat}){dep_note}')
        safe_title = t['title'].replace('"', "'")
        mermaid_lines.append(f'  {t["id"]}["{t["id"]}: {safe_title}<br/>{ex} / {vstat}"]')
        for dep in deps:
            edges.append({'from': dep, 'to': t['id']})
            mermaid_lines.append(f'  {dep} --> {t["id"]}')
    return {
        'schema': 'devflow-task-graph',
        'status': 'OK',
        'work_id': data['work_id'],
        'plan_approval': data['plan']['approval'],
        'nodes': nodes,
        'edges': edges,
        'ascii': '\n'.join(ascii_lines),
        'mermaid': '\n'.join(mermaid_lines),
        'approval': 'NOT_EVALUATED',
        'next_skill_auto_invoked': False,
    }


def parallel_ready(data, work, project, token='', ready=None, *, recovery=None):
    """Conservative, advisory pending set. Active work still occupies declared targets."""
    from ..workflow.recovery import recovery_findings
    ready = ready or next_ready_task(data, work, project, token)
    blockers = list(ready['blockers'])
    if recovery is None:
        recovery = recovery_findings(Path(work), data)
    blockers.extend(i['code'] for i in recovery if i['blocking'])
    pending, occupied = [], {}
    for task in data['tasks']:
        tid = task['id']
        if task['execution']['status'] == 'pending' and tid in ready['ready_tasks']:
            pending.append(tid)
        elif task['execution']['status'] != 'in_progress':
            continue
        targets = task['spec']['targets']
        if not targets:
            blockers.append(tid + ': undeclared targets')
        for target in targets:
            occupied.setdefault(target.rstrip('/').casefold(), set()).add(tid)
    conflicts, excluded = [], set()
    for target, owners in sorted(occupied.items()):
        shared = owners.copy()
        parent = target
        while '/' in parent:
            parent = parent.rsplit('/', 1)[0]
            shared.update(occupied.get(parent, ()))
        if len(shared) > 1:
            excluded.update(shared)
            conflicts.append({'target': target, 'tasks': sorted(shared)})
    return {'schema': 'devflow-parallel-review', 'work_id': data['work_id'], 'expected': token,
            'status': 'REVIEW_REQUIRED' if blockers or conflicts else 'ADVISORY',
            'eligible_pending': [] if blockers else [t for t in pending if t not in excluded],
            'blocked_tasks': ready['blocked_tasks'], 'conflicts': conflicts, 'blockers': blockers,
            'authorization': 'NOT_EVALUATED', 'state_mutated': False, 'next_skill_auto_invoked': False}
