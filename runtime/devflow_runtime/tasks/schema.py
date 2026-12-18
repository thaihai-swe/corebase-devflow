"""Task schema and semantic validation (pure-stdlib JSON)."""
from __future__ import annotations

import json
import re
from pathlib import Path

from ..common import (
    IDENTIFIER as ID,
    execution_result,
    is_integer,
    json_object,
    project_file,
    shared_dir,
    validate_structure,
)
from ..limits import MAX_TASK_BYTES

EXECUTION = ('pending', 'in_progress', 'implemented', 'blocked')
VERIFICATION = ('not_run', 'passed', 'failed', 'blocked', 'stale')


def parse(raw: bytes | str) -> dict:
    raw_bytes = raw.encode('utf-8') if isinstance(raw, str) else raw
    if len(raw_bytes) > MAX_TASK_BYTES:
        raise ValueError('Task file exceeds 2 MB; move detailed data to evidence/')
    try:
        return json_object(raw_bytes.decode('utf-8'))
    except (ValueError, UnicodeDecodeError) as exc:
        raise ValueError('Invalid task JSON: ' + str(exc)) from exc


def dump(data: dict) -> bytes:
    """Serialize canonical task ledger as deterministic JSON."""
    return (json.dumps(data, indent=2, ensure_ascii=False) + '\n').encode('utf-8')


def text(value, label: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(label + ' must be a nonempty string')


def shape(value, required: tuple, optional: tuple = ()) -> None:
    if not isinstance(value, dict) or set(required) - set(value) or set(value) - set(required) - set(optional):
        raise ValueError('Expected fields: ' + ', '.join(required) + '; optional: ' + ', '.join(optional))


def strings(value, label: str) -> None:
    if not isinstance(value, list):
        raise ValueError(label + ' must be an array')
    for item in value:
        text(item, label)
    if len(set(value)) != len(value):
        raise ValueError('Duplicate entries in ' + label)


def local(root: Path | str, ref: str, exists: bool = False) -> Path:
    return project_file(root, ref, required=exists)


def validate_changed_file(project: Path | str, ref: str, spec: dict) -> None:
    local(project, ref)
    if not any(ref == path or ref.startswith(path.rstrip('/') + '/') for path in spec['targets']):
        raise ValueError('Changed file outside authorized targets: ' + ref)
    if any(ref == path or ref.startswith(path.rstrip('/') + '/') for path in spec['exclude']):
        raise ValueError('Changed file is excluded: ' + ref)


def validate(data: dict, work_root: Path | str, project_root: Path | str | None = None) -> dict:
    project_root = project_root or work_root
    formal_validate(data)
    shape(data, ('work_id', 'plan', 'tasks'), ('migration', 'schema_version'))
    if 'schema_version' in data and data['schema_version'] != '2':
        raise ValueError('Unsupported legacy task format')
    if not isinstance(data['work_id'], str) or not re.fullmatch(ID, data['work_id']):
        raise ValueError('Invalid work_id')
    plan = data['plan']
    shape(plan, ('revision', 'approval', 'sources'), ('approval_ref',))
    if not is_integer(plan['revision']) or plan['revision'] < 1:
        raise ValueError('plan.revision must be a positive integer')
    if plan['approval'] not in ('NOT_APPROVED', 'APPROVED', 'REJECTED', 'BLOCKED'):
        raise ValueError('Invalid plan approval')
    if plan['approval'] == 'APPROVED' and not plan.get('approval_ref'):
        raise ValueError('APPROVED requires approval_ref')
    if plan.get('approval_ref'):
        local(project_root, plan['approval_ref'], True)
    if not isinstance(plan['sources'], dict):
        raise ValueError('plan.sources must be a mapping of roles to relative paths or null')
    for role, ref in plan['sources'].items():
        text(role, 'source role')
        if ref is not None:
            local(work_root, ref)
    tasks = data['tasks']
    if not isinstance(tasks, list) or not tasks:
        raise ValueError('tasks must be a nonempty array')
    seen = {}
    for task in tasks:
        shape(task, ('id', 'title', 'spec', 'execution', 'verification'))
        identifier = task['id']
        if not isinstance(identifier, str) or not re.fullmatch(ID, identifier):
            raise ValueError('Missing or invalid task ID')
        if identifier in seen:
            raise ValueError('Duplicate task ID: ' + identifier)
        seen[identifier] = task
        text(task['title'], 'title')
        spec = task['spec']
        shape(spec, ('objective', 'ac', 'tests', 'depends_on', 'targets', 'preserve', 'exclude'),
              ('completion', 'stop_conditions'))
        text(spec['objective'], 'objective')
        for key in ('ac', 'tests', 'depends_on', 'targets', 'preserve', 'exclude'):
            strings(spec[key], key)
        for key in ('completion', 'stop_conditions'):
            if key in spec:
                strings(spec[key], key)
        for ref in spec['targets']:
            local(project_root, ref)
        execution = task['execution']
        shape(execution, ('status', 'changed_files', 'checks', 'blockers', 'revision'),
              ('actor', 'authorization', 'plan_revision', 'snapshot', 'history'))
        if execution['status'] not in EXECUTION:
            raise ValueError('Invalid execution status')
        for key in ('changed_files', 'blockers'):
            strings(execution[key], key)
        for ref in execution['changed_files']:
            validate_changed_file(project_root, ref, task['spec'])
        if not isinstance(execution['checks'], list):
            raise ValueError('checks must be an array')
        checks = set()
        for check in execution['checks']:
            shape(check, ('id', 'result', 'command', 'exit_code', 'revision', 'environment', 'timestamp', 'evidence', 'sha256'),
                  ('scope_sha256',))
            if 'scope_sha256' in check and not re.fullmatch(r'sha256:[a-f0-9]{64}', str(check['scope_sha256'])):
                raise ValueError('Invalid check scope digest')
            for key in ('id', 'command', 'revision', 'environment', 'timestamp'):
                text(check[key], 'check.' + key)
            if check['id'] in checks:
                raise ValueError('Duplicate check ID')
            checks.add(check['id'])
            if check['result'] not in ('PASS', 'FAIL', 'BLOCKED', 'NOT_RUN'):
                raise ValueError('Invalid check result')
            if check['exit_code'] is not None and not is_integer(check['exit_code']):
                raise ValueError('Invalid exit_code')
            if check['result'] in ('PASS', 'FAIL'):
                if any(check[k].upper() in ('UNKNOWN', 'NOT_RUN', 'N/A') for k in ('command', 'revision', 'environment', 'timestamp')):
                    raise ValueError('Executed checks require resolved provenance')
                if not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z', check['timestamp']):
                    raise ValueError('Executed check requires UTC timestamp')
            execution_result(check['result'], check['exit_code'])
            if check['evidence'] is None:
                if check['result'] in ('PASS', 'FAIL') or check['sha256'] is not None:
                    raise ValueError('Executed result requires evidence; use NOT_RUN/BLOCKED for missing evidence')
            else:
                local(work_root, check['evidence'])
                if not re.fullmatch(r'[a-f0-9]{64}', str(check['sha256'])):
                    raise ValueError('Evidence requires SHA-256')
        verification = task['verification']
        shape(verification, ('status', 'report', 'revision'),
              ('report_sha256', 'receipt', 'history', 'snapshot', 'actor', 'receipt_sha256', 'upstream_digest'))
        if 'upstream_digest' in verification:
            text(verification['upstream_digest'], 'upstream_digest')
            if not re.fullmatch('sha256:[a-f0-9]{64}', verification['upstream_digest']):
                raise ValueError('Invalid upstream digest')
        if verification['status'] not in VERIFICATION:
            raise ValueError('Invalid verification status')
        for section in (execution, verification):
            if section['revision'] is not None:
                text(section['revision'], 'revision')
            if 'history' in section and not isinstance(section['history'], list):
                raise ValueError('history must be an array')
        if verification['report'] is not None:
            local(work_root, verification['report'])
        if verification['status'] == 'passed':
            if execution['status'] != 'implemented' or verification['revision'] != execution['revision']:
                raise ValueError('Passed verification must evaluate implemented revision')
            for key in ('report', 'report_sha256', 'receipt', 'snapshot', 'actor'):
                if not verification.get(key):
                    raise ValueError('Passed verification missing ' + key)
    visiting, visited = set(), set()

    def visit(identifier: str) -> None:
        if identifier in visiting:
            raise ValueError('Circular task dependency: ' + identifier)
        if identifier in visited:
            return
        visiting.add(identifier)
        for dep in seen[identifier]['spec']['depends_on']:
            if dep not in seen:
                raise ValueError('Missing dependency: ' + dep)
            visit(dep)
        visiting.remove(identifier)
        visited.add(identifier)

    for identifier in seen:
        visit(identifier)
    return data


def formal_validate(data: dict) -> None:
    schema = json.loads((shared_dir() / 'schemas' / 'implementation-tasks.schema.json').read_text(encoding='utf-8'))
    validate_structure(data, schema, 'tasks')
