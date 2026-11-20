"""Project-owned quality gates over canonical execution checks. No release approval."""
import argparse
import datetime
import hashlib
import json
import os
import platform
import subprocess
import sys
import tempfile
import time
import uuid
import signal
from pathlib import Path

_HOME = Path(__file__).resolve().parent
for _path in (_HOME, _HOME / 'context_harness', _HOME / 'validators'):
    sys.path.insert(0, str(_path))
from common import execution_result, validate_structure, json_object, bounded_json
from context_sources import safe_file, read_source, git_snapshot, redact, present
from tasks.store import load_work
from tasks import lifecycle, store


def configuration(project, locator):
    content, _ = read_source(project, locator, 262144)
    config = json_object(content)
    shared = _HOME / 'shared' if (_HOME / 'shared').is_dir() else _HOME.parent / 'shared'
    validate_structure(config, json.loads((shared / 'quality-gates.schema.json').read_text()), 'gates')
    seen = set()
    for gate in config['gates']:
        if gate['id'] in seen:
            raise ValueError('Duplicate gate ID')
        seen.add(gate['id'])
        if 'command' in gate:
            command = gate['command']
            if Path(command[0]).name.lower() in ('sh', 'bash', 'zsh', 'fish', 'cmd', 'cmd.exe', 'powershell', 'pwsh'):
                raise ValueError('Shell command execution is unsupported')
            if any(any(token in arg for token in ('\x00', '\n', '`', '$(', '&&', '||', ';', '>','<')) for arg in command):
                raise ValueError('Shell expressions and redirection are unsupported')
            if '-c' in command or '-Command' in command:
                raise ValueError('Inline command strings are unsupported; use a reviewed script')
            for argument in command:
                if argument.endswith('.py') or argument.startswith(('./', '../')):
                    safe_file(project, argument.removeprefix('./'), False)
    return config, hashlib.sha256(content.encode()).hexdigest()


def gate_digest(gate):
    return store.digest(json.dumps(gate, sort_keys=True, separators=(',', ':')).encode())


def scope_revision(task, project, gate=None, data=None, work=None):
    values = {'scope': lifecycle.snapshot(task, project)}
    if gate is not None:
        values['gate_sha256'] = gate_digest(gate)
        refs = list(data['plan']['sources'].values()) if data else []
        sources = {}
        for ref in refs:
            if ref is not None:
                locator = (work / ref).relative_to(project).as_posix()
                p = safe_file(project, locator, False)
                if p.is_file() and p.stat().st_size > 512000:
                    raise ValueError('Gate source exceeds 512 KB; narrow source bindings')
                sources[locator] = store.digest(p.read_bytes()) if p.is_file() else 'MISSING'
        for argument in gate.get('command', [])[1:]:
            # Bind explicit local scripts/configs. External modules and libraries
            # require environment/CI review; no complete dependency claim.
            if argument.startswith('-') or ':' in argument or argument.startswith('/'):
                continue
            p = safe_file(project, argument.removeprefix('./'), False)
            if p.is_dir() and not any(argument == target or argument.startswith(target.rstrip('/') + '/') for target in task['spec']['targets']):
                raise ValueError('Directory command inputs must be declared task targets; select explicit test files to narrow freshness scope')
            if p.is_file():
                if p.stat().st_size > 512000:
                    raise ValueError('Command input exceeds 512 KB')
                sources[argument] = store.digest(p.read_bytes())
        values['sources'] = sources
    return 'sha256:' + store.digest(json.dumps(values, sort_keys=True).encode())


def check_observed(check, work, revision):
    execution_result(check['result'], check['exit_code'])
    if check['revision'] != revision:
        return 'STALE'
    try:
        lifecycle.evidence(work, check)
    except (ValueError, OSError):
        return 'BLOCKED'
    if check['command'].startswith('CI '):
        try:
            path = work / check['evidence']
            if path.stat().st_size > 100000:
                return 'BLOCKED'
            header = json.loads(path.read_text())
            ci = header['ci']
            p = safe_file(work, ci['evidence'])
            if p.stat().st_size > 4 * 1024 * 1024 or store.digest(p.read_bytes()) != ci['sha256']:
                return 'BLOCKED'
            receipt = safe_file(work.parents[1], header['receipt'])
            if receipt.stat().st_size > 100000 or store.digest(receipt.read_bytes()) != header['receipt_sha256']:
                return 'BLOCKED'
        except (OSError, ValueError, KeyError, TypeError):
            return 'BLOCKED'
    return check['result']


def missing_sources(project, data, work):
    return [ref for ref in data['plan']['sources'].values() if ref is not None and not safe_file(project, (work / ref).relative_to(project).as_posix(), False).is_file()]


def evaluate(project, work_id, locator='docs/project/quality-gates.json', require_verification=False, task_id=None, check_verification=True, *, _state=None):
    project = Path(project).resolve()
    config, config_hash = configuration(project, locator)
    if _state is None:
        data, _, work = load_work(project, work_id)
    else:
        data, work = _state
    if data is None:
        return {'schema': 'devflow-quality-v1', 'status': 'BLOCKED', 'reason': 'No canonical task plan; retain existing bounded small-fix review workflow', 'approval': 'NOT_EVALUATED'}
    missing = missing_sources(project, data, work)
    results = []
    check_indexes = {}
    verification_freshness = {}
    for gate in config['gates']:
        if 'work_ids' in gate and work_id not in gate['work_ids']:
            continue
        if task_id is not None and gate['task_id'] != task_id:
            continue
        task = lifecycle.selected(data, gate['task_id'])
        if task['id'] not in check_indexes:
            check_indexes[task['id']] = {check['id']: (index, check) for index, check in enumerate(task['execution']['checks'])}
        check_index = check_indexes[task['id']]
        revision = scope_revision(task, project, gate, data, work)
        entries = []
        for identifier in gate['check_ids']:
            check = check_index.get(identifier, (-1, None))[1]
            state = 'NOT_RUN' if check is None else check_observed(check, work, revision)
            if check is not None and state == 'PASS' and 'command' in gate:
                try:
                    p = safe_file(project, (work / check['evidence']).relative_to(project).as_posix())
                    if p.stat().st_size > 4 * 1024 * 1024:
                        raise ValueError('Oversized gate evidence')
                    header = json.loads(p.read_text().splitlines()[0])
                    if header.get('gate_sha256') != gate_digest(gate) or header.get('gate') != gate['id']:
                        state = 'STALE'
                    if header.get('command') != gate['command'] or check['command'] != json.dumps(gate['command'], separators=(',', ':')):
                        state = 'BLOCKED'
                except (OSError, ValueError, IndexError, AttributeError):
                    state = 'BLOCKED'
            entries.append({'id': identifier, 'result': state, 'exit_code': None if check is None else check['exit_code'],
                            'evidence': None if check is None else check['evidence'], 'revision': None if check is None else check['revision']})
        observed = [e for e in entries if e['result'] != 'NOT_RUN']
        # IDs name successive attempts. The last recorded attempt is authoritative;
        # keep all prior attempts visible and never let a missing later ID hide FAIL.
        latest = max(observed, key=lambda e: check_index.get(e['id'], (-1, None))[0]) if observed else None
        if gate['applicability'] == 'not_applicable':
            state = 'NOT_APPLICABLE'
        elif latest is not None and latest['result'] in ('PASS', 'FAIL'):
            state = latest['result']
        else:
            state = 'BLOCKED'
        disposition = gate.get('disposition')
        if disposition is not None:
            state = validate_disposition(project, data, gate, disposition)
        verification = task['verification']['status']
        if check_verification:
            if task['id'] not in verification_freshness:
                verification_freshness[task['id']] = lifecycle.freshness(task, work, project, _state=(data, work))
            verification_current = verification_freshness[task['id']]
        else:
            verification_current = True
        if require_verification and gate['applicability'] == 'required' and (verification != 'passed' or not verification_current):
            state = 'BLOCKED'
        results.append({'id': gate['id'], 'category': gate['category'], 'applicability': gate['applicability'],
                        'reason': gate['reason'], 'status': state, 'checks': entries,
                        'verification': verification if verification_current else 'stale'})
    required = [r for r in results if r['applicability'] == 'required']
    status = 'PASS' if required and all(r['status'] == 'PASS' for r in required) else 'BLOCKED'
    if data['plan']['approval'] != 'APPROVED' or missing:
        status = 'BLOCKED'
    if any(r['status'] == 'FAIL' for r in required):
        status = 'FAIL'
    return {'schema': 'devflow-quality-v1', 'status': status, 'work_id': work_id,
            'configuration_sha256': config_hash, 'gates': results, 'missing_sources': missing,
            'plan_approval': data['plan']['approval'], 'approval': 'NOT_EVALUATED',
            'engineering_verification': 'REQUIRED' if require_verification else 'NOT_AGGREGATED',
            'dependency_coverage': 'EXPLICIT_SCOPE_ONLY',
            'unresolved_dependencies': ['Dynamic imports, external tools and environments require host review'],
            'state_mutated': False, 'next_skill_auto_invoked': False}


def validate_disposition(project, data, gate, locator):
    """A recorded disposition stays distinct from PASS and never grants approval."""
    decision = lifecycle.receipt(project, locator)
    required = {'work_id', 'gate_id', 'plan_revision', 'status', 'authority', 'reason', 'revisit', 'evidence'}
    if set(decision) != required or decision['work_id'] != data['work_id'] or decision['gate_id'] != gate['id'] or decision['plan_revision'] != data['plan']['revision'] or type(decision['plan_revision']) is not int:
        raise ValueError('Disposition does not cover this gate and plan revision')
    if decision['status'] not in ('WAIVED', 'DEFERRED') or any(not isinstance(decision[k], str) or not decision[k].strip() for k in ('authority', 'reason', 'revisit')):
        raise ValueError('Disposition requires authority, reason and revisit condition')
    p = safe_file(project, decision['evidence'])
    if not p.stat().st_size:
        raise ValueError('Disposition authority evidence is empty')
    return decision['status']


def run_gate(project, work_id, locator, gate_id, expected, authorization, trusted=False, expected_config=None):
    project = Path(project).resolve()
    config, config_hash = configuration(project, locator)
    if not trusted or expected_config != config_hash:
        raise ValueError('Execution requires reviewed --trust-project-config and exact --expected-config digest; host permissions still apply')
    gate = next((g for g in config['gates'] if g['id'] == gate_id and ('work_ids' not in g or work_id in g['work_ids'])), None)
    if gate is None or 'command' not in gate or gate['applicability'] == 'not_applicable' or 'disposition' in gate:
        raise ValueError('Gate has no applicable authorized local command')
    data, token, work = load_work(project, work_id)
    if data is None or token != expected:
        raise ValueError('Missing plan or concurrent update conflict; reload before executing')
    task = lifecycle.selected(data, gate['task_id'])
    # Validate every lifecycle boundary before executing anything.
    auth = lifecycle.authorize(data, task['id'], project, authorization, 'check', lifecycle.IMPLEMENT)
    lifecycle.authorize(data, task['id'], project, data['plan'].get('approval_ref'), 'approve', 'reviewer')
    if data['plan']['approval'] != 'APPROVED' or task['execution']['status'] != 'in_progress' or task['execution'].get('actor') != auth['actor'] or task['execution'].get('plan_revision') != data['plan']['revision']:
        raise ValueError('Gate execution requires approved, authorized in-progress implementation')
    identifier = next((v for v in gate['check_ids'] if all(c['id'] != v for c in task['execution']['checks'])), None)
    if identifier is None:
        raise ValueError('All configured check IDs already used; retain history and add a new run ID')
    if missing_sources(project, data, work):
        raise ValueError('Declared engineering sources are missing')
    revision = scope_revision(task, project, gate, data, work)
    start = time.monotonic()
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat().replace('+00:00', 'Z')
    output_limit = 4 * 1024 * 1024
    outcome, exit_code = 'BLOCKED', None
    with tempfile.TemporaryFile() as stream:
        process = subprocess.Popen(gate['command'], cwd=project, stdout=stream, stderr=subprocess.STDOUT, shell=False, start_new_session=os.name != 'nt')
        def stop():
            if os.name == 'nt':
                process.kill()
            else:
                os.killpg(process.pid, signal.SIGKILL)
        try:
            while process.poll() is None:
                if time.monotonic() - start >= gate.get('timeout_seconds', 60) or os.fstat(stream.fileno()).st_size > output_limit:
                    stop()
                    break
                time.sleep(0.01)
            process.wait(timeout=5)
            truncated = os.fstat(stream.fileno()).st_size > output_limit
            if time.monotonic() - start < gate.get('timeout_seconds', 60) and os.fstat(stream.fileno()).st_size <= output_limit:
                exit_code = process.returncode
                outcome = 'PASS' if exit_code == 0 else 'FAIL'
            stream.seek(0)
            output = stream.read(output_limit).decode('utf-8', errors='replace')
        finally:
            if process.poll() is None:
                stop(); process.wait(timeout=5)
    if scope_revision(task, project, gate, data, work) != revision:
        outcome = 'BLOCKED'
    elapsed = round(time.monotonic() - start, 6)
    # Evidence is immutable and unique. A conflicting YAML write leaves useful orphan
    # evidence and reports the conflict, never an unsupported persisted PASS.
    name = 'evidence/gate-' + gate_id + '-' + uuid.uuid4().hex + '.log'
    path = safe_file(project, (work / name).relative_to(project).as_posix(), False)
    path.parent.mkdir(parents=True, exist_ok=True)
    body = json.dumps({'gate': gate_id, 'command': gate['command'], 'config_sha256': config_hash, 'gate_sha256': gate_digest(gate),
                       'result': outcome, 'elapsed_seconds': elapsed, 'source_snapshot': git_snapshot(project),
                       'incomplete': outcome == 'BLOCKED', 'output_truncated': truncated}) + '\n' + output
    raw = redact(body).encode()
    with path.open('xb') as target:
        target.write(raw)
    check = {'id': identifier, 'command': json.dumps(gate['command'], separators=(',', ':')), 'result': outcome,
             'exit_code': exit_code, 'environment': platform.platform() + '; Python ' + platform.python_version(),
             'timestamp': timestamp, 'revision': revision, 'evidence': name, 'sha256': store.digest(raw)}
    def update(current):
        # Recheck config and source fingerprints under the task lock.
        if configuration(project, locator)[1] != config_hash or scope_revision(lifecycle.selected(current, task['id']), project, gate, current, work) != revision:
            raise ValueError('Source/config changed during check; evidence retained, no task update')
        lifecycle.execution_update(current, task['id'], 'check', project, work, authorization, check=check)
    _, token = store.mutate(work / 'implementation-tasks.yaml', project, expected, update)
    return {'status': outcome, 'check': check, 'elapsed_seconds': elapsed, 'expected': token,
            'approval': 'NOT_EVALUATED', 'independently_verified': False}


def ingest_ci(project, work_id, locator, gate_id, expected, authorization, receipt_ref, trusted=False):
    """Consume host-verified CI evidence. This does not authenticate a CI service."""
    if not trusted:
        raise ValueError('CI ingestion requires explicit --trust-ci-receipt after host verification of the job and artifact')
    project = Path(project).resolve()
    config, config_hash = configuration(project, locator)
    gate = next((g for g in config['gates'] if g['id'] == gate_id and ('work_ids' not in g or work_id in g['work_ids'])), None)
    if gate is None or gate['applicability'] == 'not_applicable' or 'disposition' in gate or 'command' in gate:
        raise ValueError('CI ingestion needs an applicable evidence-only gate (no local command)')
    record_path = safe_file(project, receipt_ref)
    if record_path.stat().st_size > 100000:
        raise ValueError('CI receipt exceeds 100 KB')
    record = bounded_json(record_path, 100000)
    fields = {'work_id', 'gate_id', 'check_id', 'job_url', 'source_revision', 'timestamp', 'environment',
              'result', 'exit_code', 'evidence', 'sha256', 'configuration_sha256'}
    if not isinstance(record, dict) or set(record) != fields:
        raise ValueError('Invalid CI receipt fields')
    from urllib.parse import urlsplit
    url = urlsplit(record['job_url'])
    if url.scheme != 'https' or not url.hostname or url.username or url.password or url.query or url.fragment:
        raise ValueError('CI job requires an immutable HTTPS reference without credentials/query/fragment')
    snapshot = git_snapshot(project)
    if snapshot['revision'] == 'UNKNOWN' or snapshot['working_tree'] != 'CLEAN' or record['source_revision'] != snapshot['revision']:
        raise ValueError('CI source revision must match the current clean checkout; reconcile dirty sources before ingestion')
    if record['work_id'] != work_id or record['gate_id'] != gate_id or record['configuration_sha256'] != config_hash or record['check_id'] not in gate['check_ids']:
        raise ValueError('CI receipt does not cover this work, gate, configuration and check')
    execution_result(record['result'], record['exit_code'])
    if record['result'] not in ('PASS', 'FAIL'):
        raise ValueError('CI ingestion requires an observed PASS or FAIL, with exit code')
    data, token, work = load_work(project, work_id)
    if data is None or token != expected:
        raise ValueError('Concurrent task update conflict')
    task = lifecycle.selected(data, gate['task_id'])
    evidence = safe_file(project, (work / record['evidence']).relative_to(project).as_posix())
    if not evidence.stat().st_size or evidence.stat().st_size > 4 * 1024 * 1024 or store.digest(evidence.read_bytes()) != record['sha256']:
        raise ValueError('Missing, oversized or changed CI artifact')
    check = {'id': record['check_id'], 'command': 'CI ' + record['job_url'], 'result': record['result'],
             'exit_code': record['exit_code'], 'environment': record['environment'], 'timestamp': record['timestamp'],
             'revision': scope_revision(task, project, gate, data, work),
             'evidence': record['evidence'], 'sha256': record['sha256']}
    # Retain job URL, commit, artifact and receipt provenance in existing evidence;
    # no separate quality-results ledger is created.
    provenance_name = 'evidence/ci-' + uuid.uuid4().hex + '.log'
    provenance_path = safe_file(project, (work / provenance_name).relative_to(project).as_posix(), False)
    raw = json.dumps({'ci': record, 'receipt': receipt_ref, 'receipt_sha256': store.digest(record_path.read_bytes()),
                      'config_sha256': config_hash, 'gate_sha256': gate_digest(gate), 'gate': gate_id}).encode()
    provenance_path.parent.mkdir(parents=True, exist_ok=True)
    with provenance_path.open('xb') as stream:
        stream.write(raw)
    check['evidence'] = provenance_name
    check['sha256'] = store.digest(raw)
    # Creating provenance makes the working tree dirty. Compare the relevant scope
    # and HEAD instead of treating the newly written evidence as a source change.
    def update(current):
        if git_snapshot(project)['revision'] != snapshot['revision'] or configuration(project, locator)[1] != config_hash or scope_revision(lifecycle.selected(current, task['id']), project, gate, current, work) != check['revision']:
            raise ValueError('CI source/config changed before recording; evidence retained')
        lifecycle.execution_update(current, task['id'], 'check', project, work, authorization, check=check)
    _, token = store.mutate(work / 'implementation-tasks.yaml', project, expected, update)
    return {'status': check['result'], 'check': check, 'expected': token, 'ci_authenticity': 'CALLER_ATTESTED_NOT_AUTHENTICATED',
            'approval': 'NOT_EVALUATED', 'independently_verified': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=('validate', 'evaluate', 'run', 'ingest'))
    parser.add_argument('--project', default='.')
    parser.add_argument('--config', default='docs/project/quality-gates.json')
    parser.add_argument('--work-id')
    parser.add_argument('--task-id')
    parser.add_argument('--gate')
    parser.add_argument('--receipt')
    parser.add_argument('--trust-ci-receipt', action='store_true')
    parser.add_argument('--expected')
    parser.add_argument('--authorization')
    parser.add_argument('--trust-project-config', action='store_true')
    parser.add_argument('--expected-config')
    parser.add_argument('--require-verification', action='store_true')
    parser.add_argument('--human', action='store_true')
    args = parser.parse_args()
    if args.operation != 'validate' and not args.work_id:
        parser.error('--work-id is required')
    if args.operation in ('run', 'ingest') and not all((args.gate, args.expected, args.authorization)):
        parser.error('run/ingest requires --gate, --expected, --authorization')
    if args.operation == 'ingest' and not args.receipt:
        parser.error('ingest requires --receipt')
    try:
        if args.operation == 'validate':
            config, digest = configuration(Path(args.project), args.config)
            result = {'status': 'STRUCTURAL_PASS', 'configuration_sha256': digest, 'gates': len(config['gates']), 'approval': 'NOT_EVALUATED'}
        elif args.operation == 'evaluate':
            result = evaluate(args.project, args.work_id, args.config, args.require_verification, args.task_id)
        elif args.operation == 'ingest':
            result = ingest_ci(args.project, args.work_id, args.config, args.gate, args.expected, args.authorization, args.receipt, args.trust_ci_receipt)
        else:
            result = run_gate(args.project, args.work_id, args.config, args.gate, args.expected, args.authorization,
                              args.trust_project_config, args.expected_config)
        presented, output = present(result, 262144, args.human)
        print(output)
        return 0 if presented['status'] in ('PASS', 'STRUCTURAL_PASS') else 2
    except (OSError, ValueError, KeyError, TypeError, RecursionError, subprocess.SubprocessError) as exc:
        print(json.dumps({'status': 'ERROR', 'message': str(exc)}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
