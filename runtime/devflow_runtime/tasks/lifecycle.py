"""Field ownership, task transitions, freshness diff diagnostics, and E2E check/verify helpers."""
from __future__ import annotations

import copy
import datetime
import hashlib
import json
import os
import re
import uuid
from pathlib import Path

from ..common import bounded_command, bounded_json, bounded_read, json_object, resolve_task_file, valid_identifier
from ..limits import (MAX_EVIDENCE_BYTES, MAX_FRESHNESS_ENTRIES, MAX_FRESHNESS_TOTAL_BYTES, MAX_RECEIPT_BYTES,
                      MAX_SNAPSHOT_ENTRIES, MAX_SNAPSHOT_FILES, MAX_SNAPSHOT_FILE_BYTES, MAX_SNAPSHOT_TOTAL_BYTES)
from .schema import local, shape, strings, text, validate, validate_changed_file
from .store import atomic, digest

IMPLEMENT = 'devflow-development-implement'
VERIFY = 'devflow-quality-verify'
PLANNER = 'devflow-development-tasks'
_IMMUTABLE_REF = re.compile(r'^(?:https://[^\s]+|git:[A-Za-z0-9_./@-]+)$')


def selected(data: dict, identifier: str) -> dict:
    for task in data['tasks']:
        if task['id'] == identifier:
            return task
    raise ValueError('Unknown task: ' + str(identifier))


def receipt(project: Path | str, ref: str) -> dict:
    path = local(project, ref, True)
    return bounded_json(path, MAX_RECEIPT_BYTES)


def authorize(data: dict, task_id: str, project: Path | str, ref: str, operation: str, skill: str) -> dict:
    record = receipt(project, ref)
    shape(record, ('work_id', 'plan_revision', 'tasks', 'skill', 'operations', 'authority', 'actor', 'evidence'),
          ('pr_url', 'git_ref'))
    strings(record['tasks'], 'authorization.tasks')
    strings(record['operations'], 'authorization.operations')
    if type(record['plan_revision']) is not int:
        raise ValueError('Authorization plan revision must be an integer')
    for key in ('authority', 'actor', 'evidence'):
        text(record.get(key), 'authorization.' + key)
    for opt in ('pr_url', 'git_ref'):
        if opt in record:
            text(record[opt], 'authorization.' + opt)
            if not _IMMUTABLE_REF.fullmatch(record[opt]):
                raise ValueError(f'authorization.{opt} must be an HTTPS URL or git:<ref>')
    if not local(project, record['evidence'], True).stat().st_size:
        raise ValueError('Authorization decision evidence is empty')
    if (record.get('work_id') != data['work_id'] or record.get('plan_revision') != data['plan']['revision']
            or task_id not in record.get('tasks', []) or record.get('skill') != skill
            or operation not in record.get('operations', [])):
        raise ValueError('Authorization does not cover task, skill, operation and current plan revision')
    return record


def archive(section: dict) -> None:
    previous = {k: copy.deepcopy(v) for k, v in section.items() if k != 'history'}
    section.setdefault('history', []).append(previous)


def invalidate(task: dict) -> None:
    verification = task['verification']
    if verification['status'] not in ('not_run', 'stale'):
        archive(verification)
        verification['status'] = 'stale'


def snapshot(task: dict, project: Path | str) -> dict:
    refs = set(task['execution']['changed_files'])
    base = Path(project).resolve()
    visited = 0
    for target in task['spec']['targets']:
        path = local(base, target)
        if not path.is_dir():
            refs.add(target)
            continue
        pending = [path]
        while pending:
            with os.scandir(pending.pop()) as children:
                for child in children:
                    visited += 1
                    if visited > MAX_SNAPSHOT_ENTRIES:
                        raise ValueError('Target traversal limit exceeded; narrow task targets')
                    if child.is_symlink():
                        raise ValueError('Symlink in scoped target: ' + child.path)
                    if child.is_dir(follow_symlinks=False):
                        pending.append(child.path)
                    elif child.is_file(follow_symlinks=False):
                        refs.add(Path(child.path).relative_to(base).as_posix())
                        if len(refs) > MAX_SNAPSHOT_FILES:
                            raise ValueError('Target scope exceeds file limit; narrow task targets')
    if len(refs) > MAX_SNAPSHOT_FILES:
        raise ValueError('Target scope exceeds file limit; narrow task targets')
    result, remaining = {}, MAX_SNAPSHOT_TOTAL_BYTES
    for ref in sorted(refs):
        path = local(base, ref)
        if not path.is_file():
            result[ref] = 'MISSING'
            continue
        result[ref], consumed = file_digest(path, min(MAX_SNAPSHOT_FILE_BYTES, remaining))
        remaining -= consumed
    return result


def file_digest(path: Path, maximum: int) -> tuple[str, int]:
    def identity(st):
        return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns

    sha, size = hashlib.sha256(), 0
    with path.open('rb') as stream:
        initial = os.fstat(stream.fileno())
        if initial.st_size > maximum:
            raise ValueError('File exceeds remaining digest byte limit: ' + path.name)
        while chunk := stream.read(min(65536, maximum - size + 1)):
            size += len(chunk)
            if size > maximum:
                raise ValueError('File exceeds remaining digest byte limit: ' + path.name)
            sha.update(chunk)
        if identity(initial) != identity(os.fstat(stream.fileno())) or identity(initial) != identity(path.stat()):
            raise ValueError('File changed while hashing: ' + path.name)
    return sha.hexdigest(), size


def scope_digest(files: dict) -> str:
    return 'sha256:' + digest(json.dumps(files, sort_keys=True).encode('utf-8'))


def read_evidence(path: Path, maximum: int = MAX_EVIDENCE_BYTES) -> bytes:
    raw = bounded_read(path, maximum + 1)
    if not raw or len(raw) > maximum:
        raise ValueError('Evidence is empty or exceeds byte limit: ' + path.name)
    return raw


def check_scope(check: dict, current_scope: str) -> None:
    recorded = check.get('scope_sha256')
    if (recorded is None and check['evidence'] == f'evidence/{check["id"]}.log'
            and re.fullmatch(r'sha256:[a-f0-9]{64}', check['revision'])):
        recorded = check['revision']
    if recorded is not None and recorded != current_scope:
        raise ValueError('Passing check is stale for the current task scope; rerun the check')


def current_checks(execution: dict, revision: str) -> list[dict]:
    latest = {}
    for check in execution['checks']:
        if check['revision'] == revision:
            latest[check['command']] = check
    return list(latest.values())


def evidence(work: Path | str, check: dict, maximum: int = MAX_EVIDENCE_BYTES) -> int:
    if check['evidence'] is None:
        raise ValueError('Missing execution evidence')
    path = local(work, check['evidence'], True)
    observed, size = file_digest(path, min(maximum, MAX_EVIDENCE_BYTES))
    if not size or observed != check['sha256']:
        raise ValueError('Missing, empty or changed execution evidence: ' + check['evidence'])
    return size


def quality_ready(project: Path | str, work_id: str, identifier: str, *, _state=None) -> bool:
    config = local(project, '.corebase-devflow/config/quality-gates.json')
    if not config.is_file():
        return True
    from ..quality import evaluate
    result = evaluate(project, work_id, task_id=identifier, check_verification=False, _state=_state)
    required = [g for g in result.get('gates', []) if g['applicability'] == 'required']
    return not required or result['status'] == 'PASS'


def freshness_details(task: dict, work: Path | str, project: Path | str, *, _state=None) -> tuple[bool, list[dict]]:
    """Return (is_fresh, stale_reasons) identifying exact files/digests that invalidated verification."""
    verification = task['verification']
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
        entries = evaluation.get('evidence', [])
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


def execution_update(data: dict, identifier: str, action: str, project: Path | str, work: Path | str,
                     auth_ref: str, **values) -> None:
    task = selected(data, identifier)
    auth = authorize(data, identifier, project, auth_ref, action, IMPLEMENT)
    if data['plan']['approval'] != 'APPROVED':
        raise ValueError('Plan is not approved')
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
            if action == 'finish' and state == 'implemented' and execution['revision'] == values.get('revision'):
                return
            if action == 'block' and state == 'blocked' and values['reason'] in execution['blockers']:
                return
            raise ValueError('Illegal execution transition: ' + state + ' -> ' + action)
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


def run_check_command(project: Path | str, work: Path, task: dict, command: list[str],
                      run_id: str | None = None, timeout: int = 120) -> dict:
    """Execute an authorized non-shell command, capture log, and build a check receipt."""
    import platform
    import shlex
    from ..context.sources import redact, redact_command

    if not isinstance(command, list) or not command or not all(isinstance(arg, str) for arg in command) or not command[0]:
        raise ValueError('Provide a command after -- for task check --run')
    if Path(command[0]).name.lower() in ('sh', 'bash', 'zsh', 'fish', 'cmd', 'cmd.exe', 'powershell', 'pwsh'):
        raise ValueError('Direct shell execution is unsupported; pass the test executable directly')
    if any(any(tok in arg for tok in ('\x00', '\n', '`', '$(', '&&', '||', ';', '>', '<')) for arg in command):
        raise ValueError('Shell metacharacters are unsupported in task check --run')
    if type(timeout) is not int or not 1 <= timeout <= 600:
        raise ValueError('Timeout must be 1..600 seconds')
    cid = run_id or ('RUN-' + uuid.uuid4().hex[:8].upper())
    if not valid_identifier(cid):
        raise ValueError('Invalid run ID')
    snap_digest = scope_digest(snapshot(task, project))
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat().replace('+00:00', 'Z')
    log_rel = f'evidence/{cid}.log'
    log_path = local(work, log_rel)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with log_path.open('xb') as reserved:
            reserved.write(b'Check reserved; execution evidence not finalized.\n')
    except FileExistsError as exc:
        raise ValueError('Check evidence already exists; use a new run ID') from exc
    outcome, exit_code = 'BLOCKED', None
    try:
        capture = bounded_command(command, project, timeout=timeout, maximum=MAX_EVIDENCE_BYTES, merge=True)
        exit_code, reason = capture.exit_code, capture.interruption
        output = capture.stdout.decode('utf-8', errors='replace')
        if reason is None:
            try:
                if scope_digest(snapshot(task, project)) != snap_digest:
                    reason = 'TASK_SCOPE_CHANGED'
            except (ValueError, OSError):
                reason = 'TASK_SCOPE_UNAVAILABLE'
        if reason is None:
            outcome = 'PASS' if exit_code == 0 else 'FAIL'
    except OSError:
        reason, output = 'COMMAND_UNAVAILABLE', ''
    message = (f'interruption={reason}\n' if reason else '') + (output or f'exit_code={exit_code}\n')
    raw = redact(message).encode('utf-8')[:MAX_EVIDENCE_BYTES].decode('utf-8', errors='ignore').encode('utf-8')
    atomic(log_path, raw)
    return {
        'id': cid,
        'command': shlex.join(redact_command(command)),
        'exit_code': exit_code,
        'result': outcome,
        'revision': snap_digest,
        'scope_sha256': snap_digest,
        'environment': f'{platform.system()} Python {platform.python_version()}',
        'timestamp': timestamp,
        'evidence': log_rel,
        'sha256': digest(raw),
    }


def verify(data: dict, identifier: str, project: Path | str, work: Path | str,
           auth_ref: str, evaluation_ref: str) -> None:
    task = selected(data, identifier)
    auth = authorize(data, identifier, project, auth_ref, 'verify', VERIFY)
    execution = task['execution']
    if execution['status'] != 'implemented':
        raise ValueError('Only implemented tasks may be independently verified')
    eval_bytes = read_evidence(local(project, evaluation_ref, True), MAX_RECEIPT_BYTES)
    evaluation = json_object(eval_bytes)
    shape(evaluation, ('work_id', 'task_id', 'revision', 'actor', 'independent_from', 'result',
                       'report', 'report_sha256', 'evidence', 'ac', 'findings'))
    if (evaluation['work_id'] != data['work_id'] or evaluation['task_id'] != identifier
            or evaluation['revision'] != execution['revision'] or evaluation['actor'] != auth['actor']
            or evaluation['independent_from'] != execution.get('actor')
            or evaluation['actor'] == execution.get('actor')):
        raise ValueError('Verification must identify a separate authorized evaluator and implemented revision')
    if evaluation['result'] not in ('passed', 'failed', 'blocked'):
        raise ValueError('Invalid independent verification result')
    task_files = snapshot(task, project)
    if task_files != execution.get('snapshot'):
        raise ValueError('Implementation changed since finish; authorized rework required')
    report = local(work, evaluation['report'], True)
    if report.name != 'verification-report.md':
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
        observed, size = file_digest(path, min(remaining, MAX_EVIDENCE_BYTES))
        if not size or observed != entry['sha256']:
            raise ValueError('Invalid independent evaluation evidence')
        remaining -= size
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
        current_scope = scope_digest(task_files)
        for check in current:
            check_scope(check, current_scope)
            remaining -= evidence(work, check, remaining)
    verification = task['verification']
    eval_digest = digest(eval_bytes)
    if verification.get('receipt_sha256') == eval_digest and verification['status'] == evaluation['result'] and freshness(task, work, project, _state=(data, work)):
        return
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
    if not freshness(task, work, project, _state=(data, work)):
        raise ValueError('Evidence or source changed during evaluation; reload and re-evaluate')


def revise(data: dict, proposal: dict, project: Path | str, work: Path | str, auth_ref: str) -> None:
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
    data['plan'] = proposal['plan']
    data['tasks'] = [new[i] for i in old] + [t for i, t in new.items() if i not in old]


def next_ready_task(data: dict, work: Path | str, project: Path | str, token: str = '') -> dict:
    """Deterministically select the next unblocked task (in_progress first, else first ready pending task)."""
    by_id = {t['id']: t for t in data['tasks']}
    in_progress = [t for t in data['tasks'] if t['execution']['status'] == 'in_progress']
    ready_pending = [
        t for t in data['tasks']
        if t['execution']['status'] == 'pending'
        and all(by_id[dep]['execution']['status'] == 'implemented' for dep in t['spec']['depends_on'] if dep in by_id)
    ]
    blocked_ids = [
        t['id'] for t in data['tasks']
        if t['execution']['status'] == 'blocked'
        or (t['execution']['status'] == 'pending' and t not in ready_pending)
    ]
    all_done = all(t['execution']['status'] == 'implemented' for t in data['tasks'])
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
    if data['plan']['approval'] != 'APPROVED':
        suggested.append(f'corebase-devflow task approve --work-id {wid} --expected {token or "DIGEST"} --actor REVIEWER --note NOTE')
    elif chosen is not None:
        tid = chosen['id']
        suggested.append(f'corebase-devflow context assemble --work-id {wid} --skill devflow-development-implement --task-id {tid} --format slim')
        if chosen['execution']['status'] == 'pending':
            suggested.append(f'corebase-devflow task start {tid} --work-id {wid} --expected {token or "DIGEST"} --authorization AUTH_FILE')
        else:
            suggested.append(f'corebase-devflow task check {tid} --work-id {wid} --expected {token or "DIGEST"} --authorization AUTH_FILE --run -- <test-cmd>')
    elif all_done:
        for task in data['tasks']:
            verification = task['verification']
            if verification['status'] == 'not_run' or verification['status'] == 'stale' or not freshness(task, work, project, _state=(data, work)):
                suggested.append(f'corebase-devflow context assemble --work-id {wid} --skill devflow-quality-verify --task-id {task["id"]} --format slim')
                break
    return {
        'schema': 'devflow-task-next-v1',
        'status': status,
        'work_id': wid,
        'plan_approval': data['plan']['approval'],
        'expected': token,
        'task_id': chosen['id'] if chosen else None,
        'title': chosen['title'] if chosen else None,
        'execution_status': chosen['execution']['status'] if chosen else None,
        'ready_tasks': [t['id'] for t in in_progress + ready_pending],
        'blocked_tasks': blocked_ids,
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
        'schema': 'devflow-task-graph-v1',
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
