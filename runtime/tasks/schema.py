"""Version 2 schema and semantic validation. No execution or approval inference."""
import io
import re
from pathlib import Path

from ruamel.yaml import YAML
from ruamel.yaml.error import YAMLError

EXECUTION = ('pending', 'in_progress', 'implemented', 'blocked')
VERIFICATION = ('not_run', 'passed', 'failed', 'blocked', 'stale')
from common import IDENTIFIER as ID, is_integer, execution_result, relative_parts


def yaml():
    parser = YAML(typ='rt', pure=True)
    parser.preserve_quotes = True
    parser.allow_duplicate_keys = False
    parser.indent(mapping=2, sequence=4, offset=2)
    return parser


def parse(raw):
    if len(raw) > 2_000_000:
        raise ValueError('Task file exceeds 2 MB; move detailed data to evidence/')
    try:
        # Reject aliases, anchors and custom tags: task trees must not share mutable fields.
        from ruamel.yaml.tokens import AliasToken, AnchorToken, TagToken
        if any(isinstance(t, (AliasToken, AnchorToken, TagToken)) for t in yaml().scan(raw)):
            raise ValueError('YAML aliases, anchors and custom tags are not supported')
        return yaml().load(raw)
    except (YAMLError, RecursionError) as exc:
        raise ValueError('Invalid task YAML: ' + str(exc)) from exc


def dump(data):
    output = io.StringIO()
    yaml().dump(data, output)
    return output.getvalue().encode('utf-8')


def text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(label + ' must be a nonempty string')


def shape(value, required, optional=()):
    if not isinstance(value, dict) or set(required) - set(value) or set(value) - set(required) - set(optional):
        raise ValueError('Expected fields: ' + ', '.join(required) + '; optional: ' + ', '.join(optional))


def strings(value, label):
    if not isinstance(value, list):
        raise ValueError(label + ' must be an array')
    for item in value:
        text(item, label)
    if len(set(value)) != len(value):
        raise ValueError('Duplicate entries in ' + label)


def local(root, ref, exists=False):
    parts = relative_parts(ref)
    root = Path(root).resolve()
    path = root
    for part in parts:
        path = path / part
        if path.is_symlink():
            raise ValueError('Symlink path rejected: ' + ref)
    if exists and not path.is_file():
        raise ValueError('Missing evidence/source: ' + ref)
    return path


def validate(data, work_root, project_root=None):
    project_root = project_root or work_root
    formal_validate(data)
    shape(data, ('schema_version', 'work_id', 'plan', 'tasks'), ('migration',))
    if data['schema_version'] != '2':
        raise ValueError('Unsupported schema_version; expected string "2"')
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
    if 'migration' in data:
        shape(data['migration'], ('sources', 'unresolved'))
        strings(data['migration']['unresolved'], 'migration.unresolved')
        if not isinstance(data['migration']['sources'], list):
            raise ValueError('migration.sources must be an array')
        for source in data['migration']['sources']:
            shape(source, ('path', 'sha256'))
            local(work_root, source['path'], True)
            if not re.fullmatch(r'[a-f0-9]{64}', str(source['sha256'])):
                raise ValueError('Invalid migration source digest')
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
        shape(spec, ('objective', 'ac', 'tests', 'depends_on', 'targets', 'preserve', 'exclude'), ('completion', 'stop_conditions'))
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
            local(project_root, ref)
        if not isinstance(execution['checks'], list):
            raise ValueError('checks must be an array')
        checks = set()
        for check in execution['checks']:
            shape(check, ('id', 'result', 'command', 'exit_code', 'revision', 'environment', 'timestamp', 'evidence', 'sha256'))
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
              ('report_sha256', 'receipt', 'history', 'snapshot', 'actor', 'receipt_sha256'))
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
    def visit(identifier):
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


def formal_validate(data):
    """Validate the exact JSON Schema subset used by the shipped task schema.

    This is not a general JSON Schema implementation. Dependency/provenance rules
    are checked separately by validate() and lifecycle operations.
    """
    import json
    here = Path(__file__).resolve().parent.parent
    shared = here / 'shared'
    if not shared.is_dir():
        shared = here.parent / 'shared'
    schema = json.loads((shared / 'implementation-tasks.schema.json').read_text(encoding='utf-8'))
    from common import validate_structure
    validate_structure(data, schema, 'tasks')
