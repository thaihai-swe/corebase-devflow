"""Authorized task transitions and independent verification."""
from __future__ import annotations
import copy
import json
from pathlib import Path
from ..common import json_object
from ..errors import DevFlowError
from ..limits import MAX_EVIDENCE_BYTES, MAX_FRESHNESS_ENTRIES, MAX_FRESHNESS_TOTAL_BYTES, MAX_RECEIPT_BYTES
from .schema import local, shape, text, validate, validate_changed_file
from .store import atomic, digest
from .authorization import authorize, rework_basis
from .evidence import check_scope, current_checks, evidence, file_digest, read_evidence, scope_digest, snapshot
from .execution import run_check_command
from .freshness import dependency_problem, freshness, freshness_details, quality_ready, upstream_digest, upstream_problems

IMPLEMENT = 'devflow-development-implement'
VERIFY = 'devflow-quality-verify'
PLANNER = 'devflow-development-tasks'


def selected(data: dict, identifier: str) -> dict:
    for task in data['tasks']:
        if task['id'] == identifier:
            return task
    raise ValueError('Unknown task: ' + str(identifier))


def archive(section: dict) -> None:
    previous = {k: copy.deepcopy(v) for k, v in section.items() if k != 'history'}
    section.setdefault('history', []).append(previous)


def invalidate(task: dict) -> None:
    verification = task['verification']
    if verification['status'] not in ('not_run', 'stale'):
        archive(verification)
        verification['status'] = 'stale'


def require_dependencies(task, data, work, project):
    problems = upstream_problems(task, data, work, project)
    if problems:
        issue = problems[0]
        raise DevFlowError('DF_ERR_DEPENDENCY', issue['reason'] + ': ' + issue['path'],
                           'Resolve the upstream task first.')


def execution_update(data: dict, identifier: str, action: str, project: Path | str, work: Path | str,
                     auth_ref: str, **values) -> None:
    task = selected(data, identifier)
    auth = authorize(data, identifier, project, auth_ref, action, IMPLEMENT)
    if data['plan']['approval'] != 'APPROVED':
        raise ValueError('Plan is not approved')
    authorize(data, identifier, project, data['plan']['approval_ref'], 'approve', 'reviewer')
    execution = task['execution']
    state = execution['status']
    if action in ('start', 'progress', 'check', 'finish'):
        require_dependencies(task, data, work, project)
    if action == 'start':
        if state == 'in_progress':
            if execution.get('actor') != auth['actor']:
                raise ValueError('Task already in progress under another actor')
            execution['plan_revision'] = data['plan']['revision']
            return
        if state not in ('pending', 'blocked', 'implemented'):
            raise ValueError('Illegal execution transition')
        if state == 'implemented' and ('rework' not in auth['operations'] or not isinstance(auth.get('rework_basis'), dict)
                                       or auth['rework_basis'].get(identifier) != rework_basis(task)):
            raise DevFlowError('DF_ERR_REWORK_REQUIRED', 'Implemented task requires authorized rework',
                               'Obtain explicit rework permission for the current named task.')
        if not task['spec']['targets'] or not task['spec']['ac'] or not task['spec']['tests']:
            raise ValueError('Task readiness requires bounded targets and resolved AC/test references')
        previous_plan_revision = execution.get('plan_revision')
        archive(execution)
        invalidate(task)
        execution.update(status='in_progress', blockers=[], actor=auth['actor'],
                         authorization=auth_ref, plan_revision=data['plan']['revision'])
        if state == 'implemented' or (previous_plan_revision is not None and previous_plan_revision != data['plan']['revision']):
            execution.update(checks=[], revision=None, snapshot={})
    elif action in ('check', 'progress', 'finish', 'block'):
        if state != 'in_progress':
            if action == 'finish' and state == 'implemented' and execution['revision'] == values.get('revision'):
                return
            if action == 'block' and state == 'blocked' and values['reason'] in execution['blockers']:
                return
            raise DevFlowError('DF_ERR_TRANSITION', 'Illegal execution transition: ' + state + ' -> ' + action,
                               'Check task next and reload the current execution state.')
        if execution.get('actor') != auth['actor'] or execution.get('plan_revision') != data['plan']['revision']:
            raise ValueError('Execution actor or plan revision changed; resume with start')
        if action == 'check':
            check = values['check']
            candidate = copy.deepcopy(data)
            selected(candidate, identifier)['execution']['checks'] = [check]
            validate(candidate, work, project)
            if check['evidence'] is not None:
                evidence(work, check)
            existing = next((x for x in execution['checks'] if x['id'] == check['id']), None)
            if existing is not None:
                if existing != check:
                    raise ValueError('Check ID already exists; use a new run ID')
                return
            execution['checks'].append(check)
        elif action == 'progress':
            changed = False
            for ref in values['changed_files']:
                validate_changed_file(project, ref, task['spec'])
                if ref not in execution['changed_files']:
                    execution['changed_files'].append(ref)
                    changed = True
            if changed:
                invalidate(task)
        elif action == 'block':
            text(values['reason'], 'blocker reason')
            execution.update(status='blocked', blockers=[values['reason']])
        else:
            text(values['revision'], 'revision')
            checks = current_checks(execution, values['revision'])
            if not checks or any(c['result'] != 'PASS' for c in checks):
                raise ValueError('Finish requires actual passing checks at the implementation revision; otherwise block')
            current_snapshot = snapshot(task, project)
            current_scope = scope_digest(current_snapshot)
            for check in checks:
                evidence(work, check)
                check_scope(check, current_scope)
            execution.update(status='implemented', revision=values['revision'], snapshot=current_snapshot)
    else:
        raise ValueError('Unknown execution action')


def verify(data: dict, identifier: str, project: Path | str, work: Path | str,
           auth_ref: str, evaluation_ref: str | None, *, result=None, paths=(), findings=None) -> None:
    from .verification import from_report, report_outcomes
    task = selected(data, identifier)
    auth = authorize(data, identifier, project, auth_ref, 'verify', VERIFY)
    execution = task['execution']
    if execution['status'] != 'implemented':
        raise ValueError('Only implemented tasks may be independently verified')
    if evaluation_ref:
        eval_bytes = read_evidence(local(project, evaluation_ref, True), MAX_RECEIPT_BYTES)
        evaluation = json_object(eval_bytes)
    else:
        evaluation = from_report(data, task, work, auth['actor'], result, paths, findings)
        eval_bytes = json.dumps(evaluation, indent=2).encode('utf-8')
        if len(eval_bytes) > MAX_RECEIPT_BYTES:
            raise ValueError('Evaluation receipt exceeds byte limit')
    shape(evaluation, ('work_id', 'task_id', 'revision', 'actor', 'independent_from', 'result',
                       'report', 'report_sha256', 'evidence', 'ac', 'findings'))
    if (evaluation['work_id'] != data['work_id'] or evaluation['task_id'] != identifier
            or evaluation['revision'] != execution['revision'] or evaluation['actor'] != auth['actor']
            or evaluation['independent_from'] != execution.get('actor')
            or evaluation['actor'].strip().casefold() == (execution.get('actor') or '').strip().casefold()):
        raise ValueError('Verification must identify a separate authorized evaluator and implemented revision')
    if evaluation['result'] not in ('passed', 'failed', 'blocked'):
        raise ValueError('Invalid independent verification result')
    task_files = snapshot(task, project)
    if task_files != execution.get('snapshot'):
        raise ValueError('Implementation changed since finish; authorized rework required')
    report = local(work, evaluation['report'], True)
    if evaluation['report'] != 'verification-report.md':
        raise ValueError('Expected nonempty verification-report.md')
    report_bytes = read_evidence(report)
    report_digest = digest(report_bytes)
    if report_digest != evaluation['report_sha256']:
        raise ValueError('Verification report digest mismatch')
    if not isinstance(evaluation['evidence'], list) or not 1 <= len(evaluation['evidence']) <= MAX_FRESHNESS_ENTRIES:
        raise ValueError('Independent evaluation requires recorded evidence')
    remaining = MAX_FRESHNESS_TOTAL_BYTES - len(report_bytes) - len(eval_bytes)
    for entry in evaluation['evidence']:
        shape(entry, ('path', 'sha256'))
        path = local(work, entry['path'], True)
        if path.samefile(report):
            raise ValueError('Report cannot serve as its own evidence')
        observed, size = file_digest(path, min(remaining, MAX_EVIDENCE_BYTES))
        if not size or observed != entry['sha256']:
            raise ValueError('Invalid independent evaluation evidence')
        remaining -= size
    if not isinstance(evaluation['ac'], dict) or set(evaluation['ac']) != set(task['spec']['ac']):
        raise ValueError('Independent evaluation must account for every applicable AC')
    if any(v not in ('PASS', 'FAIL', 'BLOCKED', 'NOT_RUN') for v in evaluation['ac'].values()):
        raise ValueError('Invalid AC outcome')
    reported = report_outcomes(report_bytes.decode('utf-8'), data['work_id'], task, evaluation['result'],
                               {entry['path'] for entry in evaluation['evidence']})
    if reported != evaluation['ac']:
        raise ValueError('Report and receipt AC outcomes disagree')
    text(evaluation['findings'], 'independent findings')
    if evaluation['result'] == 'passed':
        require_dependencies(task, data, work, project)
        from ..validators.artifacts import check_work_artifacts
        problems = [f['message'] for f in check_work_artifacts(project, data['work_id'])
                    if f['severity'] == 'MUST_BLOCK' and f['path'].endswith('/verification-report.md')]
        if problems:
            raise ValueError('Cannot verify passed: ' + '; '.join(problems))
        if not quality_ready(project, data['work_id'], identifier, _state=(data, work)):
            raise ValueError('Required project quality gates are not current PASS')
        if not evaluation['ac'] or any(v != 'PASS' for v in evaluation['ac'].values()):
            raise ValueError('Passed verification requires supported PASS for all ACs')
        current = current_checks(execution, evaluation['revision'])
        if not current or any(c['result'] != 'PASS' for c in current):
            raise ValueError('Passed verification requires current execution evidence')
        current_scope = scope_digest(task_files)
        for check in current:
            check_scope(check, current_scope)
            remaining -= evidence(work, check, remaining)
    verification = task['verification']
    eval_digest = digest(eval_bytes)
    if verification.get('receipt_sha256') == eval_digest and verification['status'] == evaluation['result'] and freshness(task, work, project, _state=(data, work)):
        return
    if evaluation['result'] == 'passed' and task['spec']['depends_on']:
        baseline = upstream_digest(task, data)
        for record in [verification, *verification.get('history', [])]:
            if (isinstance(record, dict) and record.get('receipt_sha256') == eval_digest
                    and record.get('upstream_digest', baseline) != baseline):
                raise ValueError('Upstream implementation changed; provide fresh independent evidence')
    report_snapshot = 'evidence/verification-' + report_digest + '.md'
    archive_path = local(work, report_snapshot)
    archive_path.parent.mkdir(exist_ok=True)
    if archive_path.exists() and read_evidence(archive_path) != report_bytes:
        raise ValueError('Verification archive collision')
    if not archive_path.exists():
        atomic(archive_path, report_bytes)
    evaluation_snapshot = 'evidence/evaluation-' + eval_digest + '.json'
    snapshot_path = local(work, evaluation_snapshot)
    if snapshot_path.exists() and read_evidence(snapshot_path, MAX_RECEIPT_BYTES) != eval_bytes:
        raise ValueError('Evaluation receipt archive collision')
    if not snapshot_path.exists():
        atomic(snapshot_path, eval_bytes)
    archive(verification)
    verification.update(
        status=evaluation['result'],
        report=report_snapshot,
        report_sha256=evaluation['report_sha256'],
        revision=evaluation['revision'],
        receipt=snapshot_path.relative_to(Path(project).resolve()).as_posix(),
        receipt_sha256=eval_digest,
        actor=auth['actor'],
        snapshot=task_files,
    )
    if task['spec']['depends_on']:
        verification['upstream_digest'] = upstream_digest(task, data)
    if not freshness(task, work, project, _state=(data, work)):
        raise ValueError('Evidence or source changed during evaluation; reload and re-evaluate')


def revise(data: dict, proposal: dict, project: Path | str, work: Path | str, auth_ref: str) -> None:
    validate(proposal, work, project)
    authorize(data, '*', project, auth_ref, 'revise', PLANNER)
    if proposal['work_id'] != data['work_id'] or proposal.get('schema_version') != data.get('schema_version'):
        raise ValueError('Plan revision cannot change work identity')
    if proposal['plan']['revision'] != data['plan']['revision'] + 1:
        raise ValueError('Plan revision must increment by one')
    if proposal['plan']['approval'] != 'NOT_APPROVED' or proposal['plan'].get('approval_ref'):
        raise ValueError('Revised plan requires a new reviewer decision')
    old = {t['id']: t for t in data['tasks']}
    new = {t['id']: t for t in proposal['tasks']}
    if set(old) - set(new):
        raise ValueError('Preserve stable task identities; task deletion requires explicit historical reconciliation')
    affected = set()
    for identifier, task in new.items():
        if identifier in old:
            if task['execution'] != old[identifier]['execution'] or task['verification'] != old[identifier]['verification']:
                raise ValueError('Planner cannot rewrite execution or verification fields')
            if task['spec'] != old[identifier]['spec'] or task['title'] != old[identifier]['title']:
                affected.add(identifier)
        elif task['execution'] != {'status': 'pending', 'changed_files': [], 'checks': [], 'blockers': [], 'revision': None} or task['verification'] != {'status': 'not_run', 'report': None, 'revision': None}:
            raise ValueError('New tasks must have no claimed progress')
    if proposal['plan']['sources'] != data['plan']['sources']:
        affected.update(new)
    while True:
        expanded = affected | {i for i, t in new.items() if affected.intersection(t['spec']['depends_on'])}
        if expanded == affected:
            break
        affected = expanded
    for identifier in affected:
        task = new[identifier]
        if task['execution']['status'] != 'pending':
            archive(task['execution'])
            task['execution']['status'] = 'blocked'
            task['execution']['blockers'] = ['Plan changed; reconcile prior work and authorize resume']
        invalidate(task)
    data['plan'] = proposal['plan']
    data['tasks'] = [new[i] for i in old] + [t for i, t in new.items() if i not in old]
