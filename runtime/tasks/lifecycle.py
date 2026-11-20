"""Field ownership, task transitions and evidence provenance checks."""
import copy

from .schema import local, shape, strings, text, validate
from .store import atomic, digest

IMPLEMENT = 'devflow-development-implement'
VERIFY = 'devflow-quality-verify'
PLANNER = 'devflow-development-tasks'


def selected(data, identifier):
    for task in data['tasks']:
        if task['id'] == identifier:
            return task
    raise ValueError('Unknown task: ' + str(identifier))


def receipt(project, ref):
    path = local(project, ref, True)
    from common import bounded_json
    return bounded_json(path, 100_000)


def authorize(data, task_id, project, ref, operation, skill):
    record = receipt(project, ref)
    shape(record, ('work_id', 'plan_revision', 'tasks', 'skill', 'operations', 'authority', 'actor', 'evidence'))
    strings(record['tasks'], 'authorization.tasks')
    strings(record['operations'], 'authorization.operations')
    if type(record['plan_revision']) is not int:
        raise ValueError('Authorization plan revision must be an integer')
    for key in ('authority', 'actor', 'evidence'):
        text(record.get(key), 'authorization.' + key)
    if not local(project, record['evidence'], True).stat().st_size:
        raise ValueError('Authorization decision evidence is empty')
    if (record.get('work_id') != data['work_id'] or record.get('plan_revision') != data['plan']['revision']
            or task_id not in record.get('tasks', []) or record.get('skill') != skill
            or operation not in record.get('operations', [])):
        raise ValueError('Authorization does not cover task, skill, operation and current plan revision')
    return record


def archive(section):
    previous = {k: copy.deepcopy(v) for k, v in section.items() if k != 'history'}
    section.setdefault('history', []).append(previous)


def invalidate(task):
    verification = task['verification']
    if verification['status'] not in ('not_run', 'stale'):
        archive(verification)
        verification['status'] = 'stale'


def snapshot(task, project):
    refs = set(task['execution']['changed_files'])
    for target in task['spec']['targets']:
        path = local(project, target)
        if path.is_dir():
            for child in path.rglob('*'):
                if child.is_symlink():
                    raise ValueError('Symlink in scoped target: ' + str(child))
                if child.is_file():
                    refs.add(child.relative_to(project).as_posix())
                    if len(refs) > 10000:
                        raise ValueError('Target scope exceeds 10000 files; narrow task targets')
        else:
            refs.add(target)
    return {ref: digest(local(project, ref).read_bytes()) if local(project, ref).is_file() else 'MISSING'
            for ref in sorted(refs)}


def current_checks(execution, revision):
    # A rerun supersedes the outcome of the same command, while all attempts remain.
    latest = {}
    for check in execution['checks']:
        if check['revision'] == revision:
            latest[check['command']] = check
    return list(latest.values())


def evidence(work, check):
    if check['evidence'] is None:
        raise ValueError('Missing execution evidence')
    path = local(work, check['evidence'], True)
    if not path.stat().st_size or digest(path.read_bytes()) != check['sha256']:
        raise ValueError('Missing, empty or changed execution evidence: ' + check['evidence'])


def quality_ready(project, work_id, identifier, *, _state=None):
    """Project gates constrain PASS; they never establish independent verification."""
    config = local(project, 'docs/project/quality-gates.json')
    if not config.is_file():
        return True
    from quality import evaluate
    result = evaluate(project, work_id, task_id=identifier, check_verification=False, _state=_state)
    required = [g for g in result.get('gates', []) if g['applicability'] == 'required']
    return not required or result['status'] == 'PASS'


def freshness(task, work, project, *, _state=None):
    """Recheck evidence; _state reuses only this invocation's validated plan/root."""
    verification = task['verification']
    if verification['status'] not in ('passed', 'failed', 'blocked'):
        return True
    try:
        if local(project, 'docs/project/quality-gates.json').is_file():
            if _state is None:
                from .store import load
                data, _ = load(work / 'implementation-tasks.yaml', project)
                _state = (data, work)
            data, _ = _state
            if not quality_ready(project, data['work_id'], task['id'], _state=_state):
                return False
        if verification['revision'] != task['execution']['revision'] or verification.get('snapshot') != snapshot(task, project):
            return False
        report = local(work, verification['report'], True)
        if digest(report.read_bytes()) != verification.get('report_sha256'):
            return False
        receipt_path = local(project, verification['receipt'], True)
        if digest(receipt_path.read_bytes()) != verification.get('receipt_sha256'):
            return False
        evaluation = receipt(project, verification['receipt'])
        for entry in evaluation.get('evidence', []):
            independent = local(work, entry['path'], True)
            if digest(independent.read_bytes()) != entry['sha256']:
                return False
        for check in task['execution']['checks']:
            if check['result'] in ('PASS', 'FAIL'):
                evidence(work, check)
    except (ValueError, OSError):
        return False
    return True


def execution_update(data, identifier, action, project, work, auth_ref, **values):
    task = selected(data, identifier)
    auth = authorize(data, identifier, project, auth_ref, action, IMPLEMENT)
    if data['plan']['approval'] != 'APPROVED':
        raise ValueError('Plan is not approved')
    # Approval must cover this task and revision, not merely be a string in YAML.
    authorize(data, identifier, project, data['plan']['approval_ref'], 'approve', 'reviewer')
    execution = task['execution']
    state = execution['status']
    if action == 'start':
        if state == 'in_progress':
            if execution.get('actor') != auth['actor']:
                raise ValueError('Task already in progress under another actor')
            execution['plan_revision'] = data['plan']['revision']
            return
        if state not in ('pending', 'blocked', 'implemented'):
            raise ValueError('Illegal execution transition')
        if state == 'implemented' and 'rework' not in auth.get('operations', []):
            raise ValueError('Implemented task requires authorized rework')
        if not task['spec']['targets'] or not task['spec']['ac'] or not task['spec']['tests']:
            raise ValueError('Task readiness requires bounded targets and resolved AC/test references')
        for dep in task['spec']['depends_on']:
            if selected(data, dep)['execution']['status'] != 'implemented':
                raise ValueError('Dependency not implemented: ' + dep)
        previous_plan_revision = execution.get('plan_revision')
        archive(execution)
        invalidate(task)
        execution.update(status='in_progress', blockers=[], actor=auth['actor'],
                         authorization=auth_ref, plan_revision=data['plan']['revision'])
        if state == 'implemented' or (previous_plan_revision is not None and previous_plan_revision != data['plan']['revision']):
            execution.update(checks=[], revision=None, snapshot={})
    elif action in ('check', 'progress', 'finish', 'block'):
        if state != 'in_progress':
            # Safe retries do not create duplicate history.
            if action == 'finish' and state == 'implemented' and execution['revision'] == values.get('revision'):
                return
            if action == 'block' and state == 'blocked' and values['reason'] in execution['blockers']:
                return
            raise ValueError('Illegal execution transition: ' + state + ' -> ' + action)
        if execution.get('actor') != auth['actor'] or execution.get('plan_revision') != data['plan']['revision']:
            raise ValueError('Execution actor or plan revision changed; resume with start')
        if action == 'check':
            check = values['check']
            # Validate the full document before indexing caller-supplied fields.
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
            for ref in values['changed_files']:
                local(project, ref)
                targets = task['spec']['targets']
                if not any(ref == p or ref.startswith(p.rstrip('/') + '/') for p in targets):
                    raise ValueError('Changed file outside authorized targets: ' + ref)
                if any(ref == p or ref.startswith(p.rstrip('/') + '/') for p in task['spec']['exclude']):
                    raise ValueError('Changed file is excluded: ' + ref)
                if ref not in execution['changed_files']:
                    execution['changed_files'].append(ref)
            invalidate(task)
        elif action == 'block':
            text(values['reason'], 'blocker reason')
            execution.update(status='blocked', blockers=[values['reason']])
        else:
            text(values['revision'], 'revision')
            checks = current_checks(execution, values['revision'])
            if not checks or any(c['result'] != 'PASS' for c in checks):
                raise ValueError('Finish requires actual passing checks at the implementation revision; otherwise block')
            for check in checks:
                evidence(work, check)
            execution.update(status='implemented', revision=values['revision'], snapshot=snapshot(task, project))
    else:
        raise ValueError('Unknown execution action')


def verify(data, identifier, project, work, auth_ref, evaluation_ref):
    task = selected(data, identifier)
    auth = authorize(data, identifier, project, auth_ref, 'verify', VERIFY)
    execution = task['execution']
    if execution['status'] != 'implemented':
        raise ValueError('Only implemented tasks may be independently verified')
    evaluation = receipt(project, evaluation_ref)
    shape(evaluation, ('work_id', 'task_id', 'revision', 'actor', 'independent_from', 'result',
                       'report', 'report_sha256', 'evidence', 'ac', 'findings'))
    if (evaluation['work_id'] != data['work_id'] or evaluation['task_id'] != identifier
            or evaluation['revision'] != execution['revision'] or evaluation['actor'] != auth['actor']
            or evaluation['independent_from'] != execution.get('actor')
            or evaluation['actor'] == execution.get('actor')):
        raise ValueError('Verification must identify a separate authorized evaluator and implemented revision')
    if evaluation['result'] not in ('passed', 'failed', 'blocked'):
        raise ValueError('Invalid independent verification result')
    if snapshot(task, project) != execution.get('snapshot'):
        raise ValueError('Implementation changed since finish; authorized rework required')
    report = local(work, evaluation['report'], True)
    if report.name != 'verification-report.md' or not report.stat().st_size:
        raise ValueError('Expected nonempty verification-report.md')
    if digest(report.read_bytes()) != evaluation['report_sha256']:
        raise ValueError('Verification report digest mismatch')
    if not isinstance(evaluation['evidence'], list) or not evaluation['evidence']:
        raise ValueError('Independent evaluation requires recorded evidence')
    for entry in evaluation['evidence']:
        shape(entry, ('path', 'sha256'))
        path = local(work, entry['path'], True)
        if not path.stat().st_size or digest(path.read_bytes()) != entry['sha256']:
            raise ValueError('Invalid independent evaluation evidence')
    if not isinstance(evaluation['ac'], dict) or set(evaluation['ac']) != set(task['spec']['ac']):
        raise ValueError('Independent evaluation must account for every applicable AC')
    if any(v not in ('PASS', 'FAIL', 'BLOCKED', 'NOT_RUN') for v in evaluation['ac'].values()):
        raise ValueError('Invalid AC outcome')
    text(evaluation['findings'], 'independent findings')
    if evaluation['result'] == 'passed':
        if not quality_ready(project, data['work_id'], identifier, _state=(data, work)):
            raise ValueError('Required project quality gates are not current PASS')
        if not evaluation['ac'] or any(v != 'PASS' for v in evaluation['ac'].values()):
            raise ValueError('Passed verification requires supported PASS for all ACs')
        current = current_checks(execution, evaluation['revision'])
        if not current or any(c['result'] != 'PASS' for c in current):
            raise ValueError('Passed verification requires current execution evidence')
        for check in current:
            evidence(work, check)
    verification = task['verification']
    if verification.get('receipt_sha256') == digest(local(project, evaluation_ref, True).read_bytes()) and verification['status'] == evaluation['result'] and freshness(task, work, project, _state=(data, work)):
        return
    # Preserve the previous report before accepting a replacement. Each evaluation receipt
    # must reference an immutable report snapshot as evidence; current report is presentation.
    report_snapshot = 'evidence/verification-' + digest(report.read_bytes()) + '.md'
    archive_path = local(work, report_snapshot)
    archive_path.parent.mkdir(exist_ok=True)
    if archive_path.exists() and archive_path.read_bytes() != report.read_bytes():
        raise ValueError('Verification archive collision')
    if not archive_path.exists():
        atomic(archive_path, report.read_bytes())
    evaluation_snapshot = 'evidence/evaluation-' + digest(local(project, evaluation_ref, True).read_bytes()) + '.json'
    snapshot_path = local(work, evaluation_snapshot)
    if snapshot_path.exists() and snapshot_path.read_bytes() != local(project, evaluation_ref, True).read_bytes():
        raise ValueError('Evaluation receipt archive collision')
    if not snapshot_path.exists():
        atomic(snapshot_path, local(project, evaluation_ref, True).read_bytes())
    archive(verification)
    verification.update(status=evaluation['result'], report=report_snapshot,
                        report_sha256=evaluation['report_sha256'], revision=evaluation['revision'],
                        receipt=snapshot_path.relative_to(project).as_posix(), receipt_sha256=digest(local(project, evaluation_ref, True).read_bytes()), actor=auth['actor'], snapshot=snapshot(task, project))
    if not freshness(task, work, project, _state=(data, work)):
        raise ValueError('Evidence or source changed during evaluation; reload and re-evaluate')


def revise(data, proposal, project, work, auth_ref):
    validate(proposal, work, project)
    authorize(data, '*', project, auth_ref, 'revise', PLANNER)
    if proposal['work_id'] != data['work_id'] or proposal['schema_version'] != data['schema_version']:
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
    # Preserve task order for existing tasks, append new identities.
    data['plan'] = proposal['plan']
    data['tasks'] = [new[i] for i in old] + [t for i, t in new.items() if i not in old]
