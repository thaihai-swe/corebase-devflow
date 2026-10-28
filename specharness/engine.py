from __future__ import annotations
from pathlib import Path
import re, subprocess, time
from .state import ContractError, digest, load, locked, mutation, save, within

TRUST = {'authoritative_project', 'trusted_configuration', 'source_code', 'untrusted_external'}

@mutation
def init(root: Path):
    if (root/'.devflow/project.json').exists(): raise ContractError('Already initialized')
    save(root, {'schema':2,'tasks':{}, 'sources':{}, 'evidence':{},'links':[]})

@mutation
def add_source(root: Path, relative: str, trust: str, required_for: list[str]):
    if trust not in TRUST: raise ContractError('Bad trust classification')
    p=within(root,relative)
    if not p.is_file(): raise ContractError('Source does not exist')
    db=load(root)
    db['sources'][relative]={'trust':trust,'sha256':digest(p.read_bytes()),'required_for':sorted(set(required_for))}
    save(root,db)

@mutation
def add_task(root: Path, task: str, scope='step', prerequisites=None, checks=None, provider_checks=None,profile='standard'):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{1,80}',task): raise ContractError('Invalid task ID')
    if scope not in {'feature','step','milestone','release'}: raise ContractError('Unknown scope')
    if profile not in {'standard','comprehensive'}:raise ContractError('New strict tasks require all six delivery stages')
    db=load(root)
    if task in db['tasks']: raise ContractError('Duplicate task')
    normalized_provider_checks=[]
    for provider_check in provider_checks or []:
        if isinstance(provider_check,str):
            parts=provider_check.split(':',1)
            if len(parts)!=2: raise ContractError('Provider check must use PROVIDER:ACTION')
            provider_check={'provider':parts[0],'action':parts[1]}
        if not isinstance(provider_check,dict) or not isinstance(provider_check.get('provider'),str) or not provider_check['provider'].strip() or not isinstance(provider_check.get('action'),str) or not provider_check['action'].strip():
            raise ContractError('Provider check must declare provider and action')
        from .check_inputs import validate_patterns
        validate_patterns(provider_check.get('inputs'),provider_check.get('exclude_inputs'))
        normalized_provider_checks.append({**provider_check,'inputs':list(provider_check.get('inputs',[])),'exclude_inputs':list(provider_check.get('exclude_inputs',[]))})
    db['tasks'][task]={'scope':scope,'state':'SELECTED','prerequisites':prerequisites or [],'checks':checks or [],'provider_checks':normalized_provider_checks,'accepted':False,'required_approvals':['spec','design'],'acceptance_policy':'strict_v1','completed_stages':[],'profile':profile}
    save(root,db)

def context(root: Path, task: str, skill: str, budget_chars=15000,*,budget_unit='bytes',intent='') -> dict:
    from .context_engine import assemble
    return assemble(root,task,skill,budget_chars,budget_unit=budget_unit,intent=intent)

@mutation
def evidence(root: Path, target: str, check: str, status: str, command: str='', exit_code=None, artifact_path='', revision=''):
    if status not in {'PASS','FAIL','NOT_RUN','BLOCKED','DEFERRED'}: raise ContractError('Invalid evidence status')
    db=load(root)
    if target not in db['tasks']: raise ContractError('Unknown target')
    if status=='PASS' and (not command or exit_code != 0 or not revision):
        raise ContractError('PASS requires command, zero exit code, and revision')
    if artifact_path: within(root,artifact_path)
    db['evidence'].setdefault(target,{})[check]={'status':status,'command':command,'exit_code':exit_code,'artifact_path':artifact_path,'revision':revision,'verified':False,'origin':'external_claim'}
    save(root,db)

def evaluate_gate(root: Path, db: dict, target: str) -> dict:
    from .check_inputs import stale_reason
    from .policy import acceptance_problems, review_problems
    if target not in db['tasks']: raise ContractError('Unknown target')
    item=db['tasks'][target]; problems=[]
    for dep in item['prerequisites']:
        if dep not in db['tasks'] or not db['tasks'][dep].get('accepted') or db['tasks'][dep].get('invalidated'):
            problems.append('Unaccepted prerequisite: '+dep)
    checks=list(item['checks'])+['provider:'+c['provider']+':'+c['action'] for c in item.get('provider_checks',[])]
    for check in checks:
        ev=db['evidence'].get(target,{}).get(check)
        if not ev or ev.get('status')!='PASS' or not ev.get('verified'):
            problems.append('Missing independently verified passing evidence: '+check)
        else:
            command=None
            if not check.startswith('provider:') and 'check_configuration' in ev:
                command=db.get('confirmed_checks',{}).get(check,{}).get('argv',ev['command'])
            reason=stale_reason(root,db,target,check,ev,command)
            if reason: problems.append('Stale evidence: '+check+' / '+reason)
    for stage in sorted(set(item.get('required_approvals',[])) | ({'spec','design'} if item.get('acceptance_policy')=='strict_v1' else set())):
        problems.extend(review_problems(root,db,target,stage))
    if not item['checks']: problems.append('No acceptance evidence checks declared')
    if item.get('invalidated'): problems.append('Task invalidated by upstream changes')
    for rel,meta in db['sources'].items():
        if target not in meta['required_for'] and '*' not in meta['required_for']: continue
        file=within(root,rel)
        if not file.is_file() or digest(file.read_bytes())!=meta['sha256']: problems.append('Stale source: '+rel)
    problems.extend(acceptance_problems(root,db,target))
    return {'target':target,'status':'BLOCKED' if problems else 'PASS','problems':problems,
            'reasons':[{'code':problem.split(':',1)[0].upper().replace(' ','_'),'message':problem} for problem in problems]}


def gate(root: Path, target: str) -> dict:
    return evaluate_gate(root,load(root),target)

@mutation
def accept(root: Path, target: str):
    db=load(root)
    result=evaluate_gate(root,db,target)
    if result['status']!='PASS': raise ContractError('Gate not passed: '+', '.join(result['problems']))
    db.setdefault('history',[]).append({'target':target,'from':db['tasks'][target]['state'],'to':'ACCEPTED','actor':'unspecified','rationale':'Acceptance gate passed'})
    db['tasks'][target]['accepted']=True;db['tasks'][target]['state']='ACCEPTED';save(root,db)
    return result

def demo(root: Path):
    root.mkdir(parents=True,exist_ok=True)
    init(root)
    docs={'docs/requirements/M04-S01.md':'# M04-S01\nDefine registered tool identities, typed arguments and controlled publication.\n',
          'docs/architecture/kernel.md':'# Kernel interface\nThe kernel alone owns mandatory tool authorization.\n'}
    for rel,content in docs.items():
        path=within(root,rel);path.parent.mkdir(parents=True,exist_ok=True);path.write_text(content)
        add_source(root,rel,'authoritative_project',['M04-S01'])
    add_task(root,'M04-S01','step',checks=['test-tool-descriptor','review-security'])
    evidence(root,'M04-S01','test-tool-descriptor','NOT_RUN')
    evidence(root,'M04-S01','review-security','BLOCKED')
    return gate(root,'M04-S01')


@mutation
def link(root: Path, parent: str, child: str, kind='depends_on'):
    if kind not in {'depends_on','implements','verifies','derives_from'}: raise ContractError('Invalid relation')
    db=load(root)
    if parent==child: raise ContractError('Self link disallowed')
    for node in [parent,child]:
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{1,100}',node): raise ContractError('Invalid artifact ID')
    edge={'parent':parent,'child':child,'kind':kind}
    db.setdefault('links',[])
    if edge in db['links']: raise ContractError('Duplicate relation')
    candidate=db['links']+[edge]
    graph={}
    for e in candidate: graph.setdefault(e['parent'],[]).append(e['child'])
    def reaches(node,target,seen):
        if node==target:return True
        if node in seen:return False
        return any(reaches(x,target,seen|{node}) for x in graph.get(node,[]))
    if reaches(child,parent,set()):raise ContractError('Cycle detected')
    db['links'].append(edge);save(root,db)
    return edge

@mutation
def invalidate(root: Path, source: str):
    db=load(root); edges=db.get('links',[])
    reached=set(); todo=[source]
    while todo:
        node=todo.pop()
        for e in edges:
            if e['parent']==node and e['child'] not in reached:
                reached.add(e['child']);todo.append(e['child'])
    for node in reached:
        if node in db.get('artifacts',{}):
            rec=db['artifacts'][node]
            if rec['status'] not in {'NOT_STARTED','SUPERSEDED'}:rec['status']='STALE'
        if node in db['tasks']:
            db['tasks'][node]['invalidated']=True
            db['tasks'][node]['accepted']=False
            db['tasks'][node]['state']='BLOCKED'
    save(root,db)
    return {'source':source,'affected':sorted(reached)}

@mutation
def acknowledge_change(root: Path, target: str):
    db=load(root)
    if target not in db['tasks']:raise ContractError('Unknown target')
    db['tasks'][target]['invalidated']=False
    db['evidence'].pop(target,None) # old tests must run again after impact review
    save(root,db)

def run_check(root: Path, target: str, check: str, argv: list[str], timeout=60):
    """Run a local check, recording exact required-source snapshots before and after.

    Execution happens OUTSIDE the project write lock. Other mutations may happen;
    they are detected by revalidation before persisting evidence.
    This is not a sandbox: only trusted users should invoke checks.
    """
    if not argv or any(not isinstance(x,str) or not x for x in argv):raise ContractError('argv must be nonempty list of strings')
    if timeout < 1 or timeout > 600:raise ContractError('timeout out of range')
    from .verification_config import required
    required(root,check,argv)
    with locked(root):
        db=load(root)
        if target not in db['tasks']:raise ContractError('Unknown target')
        if check not in db['tasks'][target]['checks']:raise ContractError('Undeclared check')
        from .check_inputs import capture, stale_reason, record, revision, fingerprint
        snapshot=capture(root,db,target,check,argv)
        git_revision=revision(root)
    start=time.monotonic()
    try:
        cp=subprocess.run(argv,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout,text=True,errors='replace',shell=False)
        status='PASS' if cp.returncode==0 else 'FAIL';exit_code=cp.returncode
        output=(cp.stdout+'\n'+cp.stderr)[-12000:]
    except subprocess.TimeoutExpired:
        status='BLOCKED';exit_code=None;output='Timed out'
    with locked(root):
        db=load(root)
        if target not in db['tasks'] or check not in db['tasks'][target]['checks']:raise ContractError('Work item changed during execution')
        if db['tasks'][target].get('invalidated'): raise ContractError('Work item invalidated during execution')
        reason=stale_reason(root,db,target,check,snapshot,argv)
        if reason:status='BLOCKED';output+='\n'+reason
        ev={**snapshot,'status':status,'exit_code':exit_code,'revision':'input-snapshot:'+fingerprint(snapshot),
            'git_revision':git_revision,'verified':status=='PASS','origin':'local_subprocess','output':output,'duration_s':round(time.monotonic()-start,3)}
        record(db,target,check,ev)
        save(root,db)
    return {'target':target,'check':check,'status':status,'exit_code':exit_code,'output':output,'run_id':ev['run_id'],'git_revision':git_revision}
