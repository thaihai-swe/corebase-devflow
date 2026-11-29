"""Project-owned quality gates over canonical execution checks + `quality init` starter generator (6.6)."""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import signal
import tempfile
import time
import uuid
from pathlib import Path

from .common import (
    bounded_json,
    execution_result,
    json_object,
    project_file,
    resolve_task_file,
    shared_dir,
    validate_structure,
)
from .context.sources import git_snapshot, present, read_source, redact, safe_file
from .errors import EXIT_ERROR, EXIT_OK, EXIT_REVIEW, classify_error, log_telemetry
from .limits import MAX_EVIDENCE_BYTES, MAX_JSON_INPUT_BYTES, MAX_RECEIPT_BYTES, MAX_SOURCE_BYTES
from .tasks import lifecycle, store
from .tasks.store import load_work

STACK_TEMPLATES = {
    'python': [{'id': 'UNIT', 'category': 'unit', 'applicability': 'required', 'task_id': 'T001',
                'reason': 'Run Python unit tests', 'check_ids': ['UNIT-001', 'UNIT-002'],
                'command': ['python3', '-m', 'unittest', 'discover', '-q'], 'timeout_seconds': 120}],
    'node': [{'id': 'UNIT', 'category': 'unit', 'applicability': 'required', 'task_id': 'T001',
              'reason': 'Run Node test suite', 'check_ids': ['UNIT-001', 'UNIT-002'],
              'command': ['npm', 'test'], 'timeout_seconds': 180}],
    'go': [{'id': 'UNIT', 'category': 'unit', 'applicability': 'required', 'task_id': 'T001',
            'reason': 'Run Go test suite', 'check_ids': ['UNIT-001', 'UNIT-002'],
            'command': ['go', 'test', './...'], 'timeout_seconds': 180}],
    'rust': [{'id': 'UNIT', 'category': 'unit', 'applicability': 'required', 'task_id': 'T001',
              'reason': 'Run Cargo test suite', 'check_ids': ['UNIT-001', 'UNIT-002'],
              'command': ['cargo', 'test'], 'timeout_seconds': 240}],
}


def init_gates(project: Path | str, stack: str, dest: str = '.corebase-devflow/config/quality-gates.json') -> dict:
    if stack not in STACK_TEMPLATES:
        raise ValueError('Unsupported stack; choose python, node, go, or rust')
    target = project_file(project, dest, required=False)
    if target.exists():
        raise ValueError('Quality gates file already exists (never overwritten): ' + dest)
    payload = {'schema_version': '1', 'gates': STACK_TEMPLATES[stack]}
    target.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(payload, indent=2) + '\n').encode('utf-8')
    store.atomic(target, raw)
    return {'status': 'CREATED', 'path': dest, 'stack': stack, 'config_sha256': store.digest(raw),
            'note': 'Review generated gates and update task_id/check_ids before running.'}


def configuration(project: Path | str, locator: str) -> tuple[dict, str]:
    content, _ = read_source(project, locator, MAX_JSON_INPUT_BYTES)
    config = json_object(content)
    validate_structure(config, json.loads((shared_dir() / 'schemas' / 'quality-gates.schema.json').read_text(encoding='utf-8')), 'gates')
    seen = set()
    for gate in config['gates']:
        if gate['id'] in seen:
            raise ValueError('Duplicate gate ID')
        seen.add(gate['id'])
        if 'command' in gate:
            command = gate['command']
            if Path(command[0]).name.lower() in ('sh', 'bash', 'zsh', 'fish', 'cmd', 'cmd.exe', 'powershell', 'pwsh'):
                raise ValueError('Shell command execution is unsupported')
            if any(any(token in arg for token in ('\x00', '\n', '`', '$(', '&&', '||', ';', '>', '<')) for arg in command):
                raise ValueError('Shell expressions and redirection are unsupported')
            if '-c' in command or '-Command' in command:
                raise ValueError('Inline command strings are unsupported; use a reviewed script')
            for argument in command:
                if argument.endswith('.py') or argument.startswith(('./', '../')):
                    safe_file(project, argument[2:] if argument.startswith('./') else argument, False)
    return config, hashlib.sha256(content.encode('utf-8')).hexdigest()


def gate_digest(gate: dict) -> str:
    return store.digest(json.dumps(gate, sort_keys=True, separators=(',', ':')).encode('utf-8'))


def scope_revision(task: dict, project: Path | str, gate=None, data=None, work=None) -> str:
    values = {'scope': lifecycle.snapshot(task, project)}
    if gate is not None:
        values['gate_sha256'] = gate_digest(gate)
        refs = list(data['plan']['sources'].values()) if data else []
        sources = {}
        base = Path(project).resolve()
        for ref in refs:
            if ref is not None:
                locator = (work / ref).relative_to(base).as_posix()
                p = safe_file(base, locator, False)
                if p.is_file() and p.stat().st_size > MAX_SOURCE_BYTES:
                    raise ValueError('Gate source exceeds 512 KB; narrow source bindings')
                sources[locator] = store.digest(p.read_bytes()) if p.is_file() else 'MISSING'
        for argument in gate.get('command', [])[1:]:
            if argument.startswith('-') or ':' in argument or argument.startswith('/'):
                continue
            cleaned = argument[2:] if argument.startswith('./') else argument
            p = safe_file(base, cleaned, False)
            if p.is_dir() and not any(argument == target or argument.startswith(target.rstrip('/') + '/') for target in task['spec']['targets']):
                raise ValueError('Directory command inputs must be declared task targets')
            if p.is_file():
                if p.stat().st_size > MAX_SOURCE_BYTES:
                    raise ValueError('Command input exceeds 512 KB')
                sources[argument] = store.digest(p.read_bytes())
        values['sources'] = sources
    return 'sha256:' + store.digest(json.dumps(values, sort_keys=True).encode('utf-8'))


def check_observed(check: dict, work: Path, revision: str) -> str:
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
            if path.stat().st_size > MAX_RECEIPT_BYTES:
                return 'BLOCKED'
            header = json.loads(path.read_text(encoding='utf-8'))
            ci = header['ci']
            p = safe_file(work, ci['evidence'])
            if p.stat().st_size > MAX_EVIDENCE_BYTES or store.digest(p.read_bytes()) != ci['sha256']:
                return 'BLOCKED'
            receipt = safe_file(work.parents[1], header['receipt'])
            if receipt.stat().st_size > MAX_RECEIPT_BYTES or store.digest(receipt.read_bytes()) != header['receipt_sha256']:
                return 'BLOCKED'
        except (OSError, ValueError, KeyError, TypeError):
            return 'BLOCKED'
    return check['result']


def missing_sources(project: Path | str, data: dict, work: Path) -> list[str]:
    base = Path(project).resolve()
    return [ref for ref in data['plan']['sources'].values()
            if ref is not None and not safe_file(base, (work / ref).relative_to(base).as_posix(), False).is_file()]


def validate_disposition(project: Path | str, data: dict, gate: dict, locator: str) -> str:
    decision = lifecycle.receipt(project, locator)
    required = {'work_id', 'gate_id', 'plan_revision', 'status', 'authority', 'reason', 'revisit', 'evidence'}
    if (set(decision) != required or decision['work_id'] != data['work_id']
            or decision['gate_id'] != gate['id'] or decision['plan_revision'] != data['plan']['revision']
            or type(decision['plan_revision']) is not int):
        raise ValueError('Disposition does not cover this gate and plan revision')
    if decision['status'] not in ('WAIVED', 'DEFERRED') or any(not isinstance(decision[k], str) or not decision[k].strip() for k in ('authority', 'reason', 'revisit')):
        raise ValueError('Disposition requires authority, reason and revisit condition')
    if not safe_file(project, decision['evidence']).stat().st_size:
        raise ValueError('Disposition authority evidence is empty')
    return decision['status']


def evaluate(project: Path | str, work_id: str, locator: str = '.corebase-devflow/config/quality-gates.json',
             require_verification: bool = False, task_id: str | None = None,
             check_verification: bool = True, *, _state=None) -> dict:
    base = Path(project).resolve()
    config, config_hash = configuration(base, locator)
    if _state is None:
        data, _, work = load_work(base, work_id)
    else:
        data, work = _state
    if data is None:
        return {'schema': 'devflow-quality-v1', 'status': 'BLOCKED',
                'reason': 'No canonical task plan; retain bounded small-fix review workflow', 'approval': 'NOT_EVALUATED'}
    missing = missing_sources(base, data, work)
    results, check_indexes, ver_fresh = [], {}, {}
    for gate in config['gates']:
        if 'work_ids' in gate and work_id not in gate['work_ids']:
            continue
        if task_id is not None and gate['task_id'] != task_id:
            continue
        task = lifecycle.selected(data, gate['task_id'])
        if task['id'] not in check_indexes:
            check_indexes[task['id']] = {c['id']: (idx, c) for idx, c in enumerate(task['execution']['checks'])}
        cidx = check_indexes[task['id']]
        revision = scope_revision(task, base, gate, data, work)
        entries = []
        for identifier in gate['check_ids']:
            check = cidx.get(identifier, (-1, None))[1]
            state = 'NOT_RUN' if check is None else check_observed(check, work, revision)
            if check is not None and state == 'PASS' and 'command' in gate:
                try:
                    p = safe_file(base, (work / check['evidence']).relative_to(base).as_posix())
                    if p.stat().st_size > MAX_EVIDENCE_BYTES:
                        raise ValueError('Oversized gate evidence')
                    header = json.loads(p.read_text(encoding='utf-8').splitlines()[0])
                    if header.get('gate_sha256') != gate_digest(gate) or header.get('gate') != gate['id']:
                        state = 'STALE'
                    if header.get('command') != gate['command'] or check['command'] != json.dumps(gate['command'], separators=(',', ':')):
                        state = 'BLOCKED'
                except (OSError, ValueError, IndexError, AttributeError):
                    state = 'BLOCKED'
            entries.append({'id': identifier, 'result': state, 'exit_code': None if check is None else check['exit_code'],
                            'evidence': None if check is None else check['evidence'], 'revision': None if check is None else check['revision']})
        observed = [e for e in entries if e['result'] != 'NOT_RUN']
        latest = max(observed, key=lambda e: cidx.get(e['id'], (-1, None))[0]) if observed else None
        if gate['applicability'] == 'not_applicable':
            state = 'NOT_APPLICABLE'
        elif latest is not None and latest['result'] in ('PASS', 'FAIL'):
            state = latest['result']
        else:
            state = 'BLOCKED'
        if gate.get('disposition') is not None:
            state = validate_disposition(base, data, gate, gate['disposition'])
        verification = task['verification']['status']
        if check_verification:
            if task['id'] not in ver_fresh:
                ver_fresh[task['id']] = lifecycle.freshness(task, work, base, _state=(data, work))
            vcurrent = ver_fresh[task['id']]
        else:
            vcurrent = True
        if require_verification and gate['applicability'] == 'required' and (verification != 'passed' or not vcurrent):
            state = 'BLOCKED'
        results.append({'id': gate['id'], 'category': gate['category'], 'applicability': gate['applicability'],
                        'reason': gate['reason'], 'status': state, 'checks': entries,
                        'verification': verification if vcurrent else 'stale'})
    required = [r for r in results if r['applicability'] == 'required']
    status = 'PASS' if required and all(r['status'] == 'PASS' for r in required) else 'BLOCKED'
    if data['plan']['approval'] != 'APPROVED' or missing:
        status = 'BLOCKED'
    if any(r['status'] == 'FAIL' for r in required):
        status = 'FAIL'
    return {
        'schema': 'devflow-quality-v1', 'status': status, 'work_id': work_id,
        'configuration_sha256': config_hash, 'gates': results, 'missing_sources': missing,
        'plan_approval': data['plan']['approval'], 'approval': 'NOT_EVALUATED',
        'state_mutated': False, 'next_skill_auto_invoked': False,
    }


def run_gate(project: Path | str, work_id: str, locator: str, gate_id: str, expected: str,
             authorization: str, trusted: bool = False, expected_config: str | None = None) -> dict:
    import platform
    import subprocess
    base = Path(project).resolve()
    config, config_hash = configuration(base, locator)
    if not trusted or expected_config != config_hash:
        raise ValueError('Execution requires --trust-project-config and exact --expected-config digest')
    gate = next((g for g in config['gates'] if g['id'] == gate_id and ('work_ids' not in g or work_id in g['work_ids'])), None)
    if gate is None or 'command' not in gate or gate['applicability'] == 'not_applicable' or 'disposition' in gate:
        raise ValueError('Gate has no applicable authorized local command')
    data, token, work = load_work(base, work_id)
    if data is None or token != expected:
        raise ValueError('Missing plan or concurrent update conflict; reload before executing')
    task = lifecycle.selected(data, gate['task_id'])
    auth = lifecycle.authorize(data, task['id'], base, authorization, 'check', lifecycle.IMPLEMENT)
    lifecycle.authorize(data, task['id'], base, data['plan'].get('approval_ref'), 'approve', 'reviewer')
    if data['plan']['approval'] != 'APPROVED' or task['execution']['status'] != 'in_progress' or task['execution'].get('actor') != auth['actor'] or task['execution'].get('plan_revision') != data['plan']['revision']:
        raise ValueError('Gate execution requires approved, authorized in-progress implementation')
    identifier = next((v for v in gate['check_ids'] if all(c['id'] != v for c in task['execution']['checks'])), None)
    if identifier is None:
        raise ValueError('All configured check IDs already used; add a new run ID')
    if missing_sources(base, data, work):
        raise ValueError('Declared engineering sources are missing')
    revision = scope_revision(task, base, gate, data, work)
    start = time.monotonic()
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat().replace('+00:00', 'Z')
    outcome, exit_code = 'BLOCKED', None
    with tempfile.TemporaryFile() as stream:
        proc = subprocess.Popen(gate['command'], cwd=base, stdout=stream, stderr=subprocess.STDOUT,
                                shell=False, start_new_session=os.name != 'nt')
        def stop():
            if os.name == 'nt':
                proc.kill()
            else:
                os.killpg(proc.pid, signal.SIGKILL)
        try:
            while proc.poll() is None:
                if time.monotonic() - start >= gate.get('timeout_seconds', 60) or os.fstat(stream.fileno()).st_size > MAX_EVIDENCE_BYTES:
                    stop()
                    break
                time.sleep(0.01)
            proc.wait(timeout=5)
            truncated = os.fstat(stream.fileno()).st_size > MAX_EVIDENCE_BYTES
            if time.monotonic() - start < gate.get('timeout_seconds', 60) and not truncated:
                exit_code = proc.returncode
                outcome = 'PASS' if exit_code == 0 else 'FAIL'
            stream.seek(0)
            output = stream.read(MAX_EVIDENCE_BYTES).decode('utf-8', errors='replace')
        finally:
            if proc.poll() is None:
                stop()
                proc.wait(timeout=5)
    if scope_revision(task, base, gate, data, work) != revision:
        outcome = 'BLOCKED'
    elapsed = round(time.monotonic() - start, 6)
    name = f'evidence/gate-{gate_id}-{uuid.uuid4().hex}.log'
    path = safe_file(base, (work / name).relative_to(base).as_posix(), False)
    path.parent.mkdir(parents=True, exist_ok=True)
    body = json.dumps({'gate': gate_id, 'command': gate['command'], 'config_sha256': config_hash, 'gate_sha256': gate_digest(gate),
                       'result': outcome, 'elapsed_seconds': elapsed, 'source_snapshot': git_snapshot(base),
                       'incomplete': outcome == 'BLOCKED', 'output_truncated': truncated}) + '\n' + output
    raw = redact(body).encode('utf-8')
    with path.open('xb') as target:
        target.write(raw)
    check = {'id': identifier, 'command': json.dumps(gate['command'], separators=(',', ':')), 'result': outcome,
             'exit_code': exit_code, 'environment': platform.platform() + '; Python ' + platform.python_version(),
             'timestamp': timestamp, 'revision': revision, 'evidence': name, 'sha256': store.digest(raw)}

    def update(current):
        if configuration(base, locator)[1] != config_hash or scope_revision(lifecycle.selected(current, task['id']), base, gate, current, work) != revision:
            raise ValueError('Source/config changed during check; evidence retained, no task update')
        lifecycle.execution_update(current, task['id'], 'check', base, work, authorization, check=check)

    _, token = store.mutate(resolve_task_file(work), base, expected, update)
    return {'status': outcome, 'check': check, 'elapsed_seconds': elapsed, 'expected': token,
            'approval': 'NOT_EVALUATED', 'independently_verified': False}


def ingest_ci(project: Path | str, work_id: str, locator: str, gate_id: str, expected: str,
              authorization: str, receipt_ref: str, trusted: bool = False) -> dict:
    from urllib.parse import urlsplit
    if not trusted:
        raise ValueError('CI ingestion requires explicit --trust-ci-receipt')
    base = Path(project).resolve()
    config, config_hash = configuration(base, locator)
    gate = next((g for g in config['gates'] if g['id'] == gate_id and ('work_ids' not in g or work_id in g['work_ids'])), None)
    if gate is None or gate['applicability'] == 'not_applicable' or 'disposition' in gate or 'command' in gate:
        raise ValueError('CI ingestion needs an applicable evidence-only gate')
    record_path = safe_file(base, receipt_ref)
    record = bounded_json(record_path, MAX_RECEIPT_BYTES)
    fields = {'work_id', 'gate_id', 'check_id', 'job_url', 'source_revision', 'timestamp', 'environment',
              'result', 'exit_code', 'evidence', 'sha256', 'configuration_sha256'}
    if not isinstance(record, dict) or set(record) != fields:
        raise ValueError('Invalid CI receipt fields')
    url = urlsplit(record['job_url'])
    if url.scheme != 'https' or not url.hostname or url.username or url.password or url.query or url.fragment:
        raise ValueError('CI job requires an immutable HTTPS reference without credentials/query/fragment')
    snap = git_snapshot(base)
    if snap['revision'] == 'UNKNOWN' or snap['working_tree'] != 'CLEAN' or record['source_revision'] != snap['revision']:
        raise ValueError('CI source revision must match current clean checkout')
    if record['work_id'] != work_id or record['gate_id'] != gate_id or record['configuration_sha256'] != config_hash or record['check_id'] not in gate['check_ids']:
        raise ValueError('CI receipt does not cover this work, gate, configuration and check')
    execution_result(record['result'], record['exit_code'])
    if record['result'] not in ('PASS', 'FAIL'):
        raise ValueError('CI ingestion requires PASS or FAIL')
    data, token, work = load_work(base, work_id)
    if data is None or token != expected:
        raise ValueError('Concurrent task update conflict')
    task = lifecycle.selected(data, gate['task_id'])
    ev = safe_file(base, (work / record['evidence']).relative_to(base).as_posix())
    if not ev.stat().st_size or ev.stat().st_size > MAX_EVIDENCE_BYTES or store.digest(ev.read_bytes()) != record['sha256']:
        raise ValueError('Missing, oversized or changed CI artifact')
    provenance_name = 'evidence/ci-' + uuid.uuid4().hex + '.log'
    provenance_path = safe_file(base, (work / provenance_name).relative_to(base).as_posix(), False)
    raw = json.dumps({'ci': record, 'receipt': receipt_ref, 'receipt_sha256': store.digest(record_path.read_bytes()),
                      'config_sha256': config_hash, 'gate_sha256': gate_digest(gate), 'gate': gate_id}).encode('utf-8')
    provenance_path.parent.mkdir(parents=True, exist_ok=True)
    with provenance_path.open('xb') as stream:
        stream.write(raw)
    check = {'id': record['check_id'], 'command': 'CI ' + record['job_url'], 'result': record['result'],
             'exit_code': record['exit_code'], 'environment': record['environment'], 'timestamp': record['timestamp'],
             'revision': scope_revision(task, base, gate, data, work),
             'evidence': provenance_name, 'sha256': store.digest(raw)}

    def update(current):
        if git_snapshot(base)['revision'] != snap['revision'] or configuration(base, locator)[1] != config_hash or scope_revision(lifecycle.selected(current, task['id']), base, gate, current, work) != check['revision']:
            raise ValueError('CI source/config changed before recording; evidence retained')
        lifecycle.execution_update(current, task['id'], 'check', base, work, authorization, check=check)

    _, token = store.mutate(resolve_task_file(work), base, expected, update)
    return {'status': check['result'], 'check': check, 'expected': token,
            'ci_authenticity': 'CALLER_ATTESTED_NOT_AUTHENTICATED', 'approval': 'NOT_EVALUATED'}


def main(argv=None) -> int:
    started = time.monotonic()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=('validate', 'evaluate', 'run', 'ingest', 'init'))
    parser.add_argument('--project', default='.')
    parser.add_argument('--config', default='.corebase-devflow/config/quality-gates.json')
    parser.add_argument('--stack', choices=tuple(STACK_TEMPLATES))
    parser.add_argument('--work-id')
    parser.add_argument('--task-id')
    parser.add_argument('--gate')
    parser.add_argument('--receipt')
    parser.add_argument('--expected')
    parser.add_argument('--expected-config')
    parser.add_argument('--authorization')
    parser.add_argument('--trust-project-config', action='store_true')
    parser.add_argument('--trust-ci-receipt', action='store_true')
    parser.add_argument('--require-verification', action='store_true')
    parser.add_argument('--human', action='store_true')
    args = parser.parse_args(argv)
    try:
        if args.operation == 'init':
            if not args.stack:
                raise ValueError('quality init requires --stack python|node|go|rust')
            result = init_gates(args.project, args.stack, args.config)
            rc = EXIT_OK
        elif args.operation == 'validate':
            cfg, digest_val = configuration(args.project, args.config)
            result = {'status': 'VALID', 'config': args.config, 'config_sha256': digest_val, 'gate_count': len(cfg['gates'])}
            rc = EXIT_OK
        elif args.operation == 'evaluate':
            if not args.work_id:
                raise ValueError('--work-id required')
            result = evaluate(args.project, args.work_id, args.config, args.require_verification, args.task_id)
            rc = EXIT_OK if result['status'] == 'PASS' else EXIT_REVIEW
        elif args.operation == 'run':
            if not all((args.work_id, args.gate, args.expected, args.authorization)):
                raise ValueError('quality run requires --work-id, --gate, --expected, --authorization')
            result = run_gate(args.project, args.work_id, args.config, args.gate, args.expected,
                              args.authorization, args.trust_project_config, args.expected_config)
            rc = EXIT_OK if result['status'] == 'PASS' else EXIT_REVIEW
        else:
            if not all((args.work_id, args.gate, args.expected, args.authorization, args.receipt)):
                raise ValueError('quality ingest requires --work-id, --gate, --expected, --authorization, --receipt')
            result = ingest_ci(args.project, args.work_id, args.config, args.gate, args.expected,
                               args.authorization, args.receipt, args.trust_ci_receipt)
            rc = EXIT_OK if result['status'] == 'PASS' else EXIT_REVIEW
        _, rendered = present(result, 262_144, args.human)
        print(rendered)
        log_telemetry(args.project, 'quality ' + args.operation, rc, started, len(rendered.encode('utf-8')))
        return rc
    except (ValueError, OSError, KeyError, TypeError) as exc:
        payload = classify_error(exc)
        rendered = json.dumps(payload, ensure_ascii=False, separators=(',', ':'))
        print(rendered)
        log_telemetry(args.project, 'quality ' + getattr(args, 'operation', 'unknown'), EXIT_ERROR, started, len(rendered.encode('utf-8')))
        return EXIT_ERROR


if __name__ == '__main__':
    raise SystemExit(main())
