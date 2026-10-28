"""Shared task acceptance and review prerequisites."""
from .state import ContractError, digest, within

DELIVERY = ('engineering-specify', 'engineering-design', 'engineering-tests',
            'development-tasks', 'development-implement', 'quality-verify')
OUTPUTS = ('feature_specification', 'technical_design', 'test_specification',
           'implementation_tasks', 'implementation_record', 'verification_report')
REVIEW_TYPES = {'spec': 'feature_specification', 'design': 'technical_design'}


def strict(task):
    if task.get('acceptance_policy') not in {None,'legacy','strict_v1'}:
        raise ContractError('Unknown task acceptance policy')
    return task.get('acceptance_policy') == 'strict_v1'


def artifacts_for(db, target, kind=None):
    return [record for identifier, record in db.get('artifacts', {}).items()
            if (record.get('work_item') == target if record.get('work_item') else record.get('parent') == target or identifier == target)
            and (kind is None or record['type'] == kind)]


def artifact_problems(root, db, target, kind, approved=False):
    records = artifacts_for(db, target, kind)
    if len(records) != 1:
        return ['Expected one ' + kind + ' artifact for ' + target]
    record = records[0]
    path = within(root, record['path'])
    if not path.is_file() or digest(path.read_bytes()) != record.get('sha256'):
        return ['Missing or stale artifact: ' + record['id']]
    allowed = {'APPROVED'} if approved else {'DRAFT', 'IN_REVIEW', 'APPROVED'}
    if record.get('status') not in allowed:
        return ['Artifact is not ready: ' + record['id']]
    return []


def review_problems(root, db, target, stage):
    approval = db.get('approvals', {}).get(target, {}).get(stage)
    if not approval:
        return ['Missing required review: ' + stage]
    problems = []
    for relative, sha in approval.get('source_snapshot', {}).items():
        file = within(root, relative)
        if not file.is_file() or digest(file.read_bytes()) != sha:
            problems.append('Stale review: ' + stage + ' / ' + relative)
    for identifier, sha in approval.get('artifact_snapshot', {}).items():
        record = db.get('artifacts', {}).get(identifier)
        if not record or not within(root, record['path']).is_file() or digest(within(root, record['path']).read_bytes()) != sha or record.get('sha256') != sha or record.get('status') != 'APPROVED':
            problems.append('Stale reviewed artifact: ' + identifier)
    if strict(db['tasks'][target]):
        current_sources = {rel: meta['sha256'] for rel, meta in db['sources'].items()
                           if target in meta.get('required_for', []) or '*' in meta.get('required_for', [])}
        if current_sources != approval.get('source_snapshot', {}):
            problems.append('Review source declarations changed: ' + stage)
        if stage in REVIEW_TYPES:
            problems.extend(artifact_problems(root, db, target, REVIEW_TYPES[stage], approved=True))
            expected = {r['id'] for r in artifacts_for(db, target, REVIEW_TYPES[stage])}
            if not expected or not expected.issubset(approval.get('artifact_snapshot', {})):
                problems.append('Review does not cover required artifact: ' + stage)
    return problems


def acceptance_problems(root, db, target):
    task = db['tasks'][target]
    if not strict(task):
        return []
    problems = []
    if task['state'] not in {'VERIFYING', 'ACCEPTED'}:
        problems.append('Strict acceptance requires VERIFYING state')
    for stage in DELIVERY:
        if stage not in task.get('completed_stages', []):
            problems.append('Delivery stage not completed: ' + stage)
        else:
            problems.extend(stage_problems(root, db, target, stage))
    for kind in OUTPUTS:
        problems.extend(artifact_problems(root, db, target, kind, approved=kind in REVIEW_TYPES.values()))
    return problems


def stage_problems(root, db, target, stage):
    snapshot=db['tasks'][target].get('stage_snapshots',{}).get(stage)
    if not snapshot:return ['Missing completed-stage snapshot: '+stage]
    if stage=='quality-verify' and snapshot.get('evidence')!=evidence_snapshot(db,target):
        return ['Verification evidence changed after review: '+stage]
    declarations={rel:meta['sha256'] for rel,meta in db['sources'].items()
                  if target in meta.get('required_for',[]) or '*' in meta.get('required_for',[])}
    if declarations!=snapshot['source_declarations']:
        return ['Completed stage source declarations changed: '+stage]
    for relative,sha in snapshot['inputs'].items():
        file=within(root,relative)
        if not file.is_file() or digest(file.read_bytes())!=sha:return ['Completed stage input changed: '+stage+' / '+relative]
    for identifier,sha in snapshot['outputs'].items():
        record=db.get('artifacts',{}).get(identifier)
        if not record or record.get('sha256')!=sha or not within(root,record['path']).is_file() or digest(within(root,record['path']).read_bytes())!=sha:
            return ['Completed stage output changed: '+stage+' / '+identifier]
    return []


def evidence_snapshot(db,target):
    from .check_inputs import fingerprint
    task=db['tasks'][target]
    checks=task['checks']+['provider:'+c['provider']+':'+c['action'] for c in task.get('provider_checks',[])]
    return {check:fingerprint(db['evidence'].get(target,{}).get(check)) for check in checks}
