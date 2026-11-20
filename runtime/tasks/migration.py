"""Explicit conservative legacy import. Historical originals are never modified."""
import re

from .schema import dump, local, parse, validate
from .store import atomic, digest, lock

LEGACY = ('implementation-tasks.md', 'implementation-record.md', 'verification-report.md')


def tables(text):
    for line in text.splitlines():
        if line.strip().startswith('|'):
            row = [x.strip().strip('`') for x in line.strip().strip('|').split('|')]
            if row and re.fullmatch(r'(?:T\d+|TASK-[A-Za-z0-9-]+)', row[0]):
                yield row


def migrate(work, project, work_id, apply=False, reviewed=None):
    target = local(work, 'implementation-tasks.yaml')
    sources, contents = [], {}
    for name in LEGACY:
        path = local(work, name)
        if path.is_file():
            raw = path.read_bytes()
            sources.append({'path': name, 'sha256': digest(raw)})
            contents[name] = raw.decode('utf-8')
    if 'implementation-tasks.md' not in contents:
        raise ValueError('Legacy implementation-tasks.md is required')
    tasks, unresolved, ids = [], [], set()
    for row in tables(contents['implementation-tasks.md']):
        identifier = row[0]
        if identifier in ids:
            unresolved.append('Duplicate or conflicting legacy task ' + identifier)
            continue
        ids.add(identifier)
        if len(row) != 7:
            unresolved.append(identifier + ': expected seven-column legacy plan; review mapping')
        values = row + [''] * 7
        objective = values[1] or 'UNKNOWN'
        targets = [x.strip().strip('`') for x in values[4].split(',') if x.strip()]
        deps = re.findall(r'\b(?:T\d+|TASK-[A-Za-z0-9-]+)\b', values[5])
        state = values[6].lower()
        if not targets or objective == 'UNKNOWN' or state not in ('pending', 'ready', 'not_started', ''):
            unresolved.append(identifier + ': scope or legacy progress requires explicit review')
        tasks.append({'id': identifier, 'title': objective, 'spec': {
            'objective': objective, 'ac': re.findall(r'\bAC-[A-Za-z0-9-]+', values[2]),
            'tests': re.findall(r'\bTEST-[A-Za-z0-9-]+', values[3]), 'depends_on': deps,
            'targets': targets, 'preserve': [], 'exclude': []},
            'execution': {'status': 'pending', 'changed_files': [], 'checks': [], 'blockers': [], 'revision': None},
            'verification': {'status': 'not_run', 'report': None, 'revision': None}})
    if not tasks:
        unresolved.append('No unambiguous task table rows found; supply reviewed plan')
    if 'implementation-record.md' in contents:
        unresolved.append('Execution record retained in full; map checks, blockers and revisions in reviewed plan')
    if 'verification-report.md' in contents:
        unresolved.append('Verification report retained; review evaluated revision and independent provenance')
    candidate = {'schema_version': '2', 'work_id': work_id,
                 'plan': {'revision': 1, 'approval': 'NOT_APPROVED', 'sources': {
                     k: v if local(work, v).is_file() else None for k, v in (
                         ('requirements', 'requirements.md'), ('design', 'technical-design.md'), ('tests', 'test-specification.md'))}},
                 'tasks': tasks, 'migration': {'sources': sources, 'unresolved': unresolved}}
    if reviewed:
        candidate = parse(local(project, reviewed, True).read_bytes())
        validate(candidate, work, project)
        if candidate['work_id'] != work_id or (ids and set(t['id'] for t in candidate['tasks']) != ids):
            raise ValueError('Reviewed mapping must preserve all discovered task IDs and work identity')
        if candidate['plan']['approval'] != 'NOT_APPROVED':
            raise ValueError('Migration never imports approval; obtain a new reviewer decision')
        if candidate.get('migration', {}).get('sources') != sources or candidate.get('migration', {}).get('unresolved') != []:
            raise ValueError('Reviewed mapping must record exact source digests and resolve all mapping issues')
        unresolved = []
    summary = {'operation': 'migrate', 'applied': False, 'sources': sources,
               'task_ids': sorted(ids), 'unresolved': unresolved, 'candidate': candidate,
               'originals_preserved': True}
    if target.exists():
        existing = validate(parse(target.read_bytes()), work, project)
        if existing.get('migration', {}).get('sources') == sources:
            summary.update(already_migrated=True)
            return summary
        raise ValueError('Canonical YAML already exists; migration will not overwrite it')
    if apply:
        if unresolved:
            raise ValueError('Migration requires review: ' + '; '.join(unresolved) + '. Run --dry-run, resolve candidate and use --reviewed-plan')
        validate(candidate, work, project)
        from .lifecycle import evidence, freshness
        for task in candidate['tasks']:
            for check in task['execution']['checks']:
                if check['result'] in ('PASS', 'FAIL'):
                    evidence(work, check)
            if task['verification']['status'] == 'passed' and not freshness(task, work, project):
                raise ValueError('Migrated passed verification lacks current independent evidence; retain history and mark stale/blocked')
        with lock(target):
            if target.exists():
                raise ValueError('Concurrent migration created YAML; rerun without overwrite')
            for source in sources:
                if digest(local(work, source['path'], True).read_bytes()) != source['sha256']:
                    raise ValueError('Legacy source changed during migration')
            atomic(target, dump(candidate))
        summary['applied'] = True
    return summary
