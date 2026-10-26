from __future__ import annotations
from pathlib import Path
from dataclasses import dataclass, asdict
import hashlib, json, re, tempfile, os, fcntl, subprocess, time, functools, shlex
from contextlib import contextmanager

SKILLS = ('product-init', 'product-discover', 'product-define', 'architecture-design', 'planning-roadmap', 'planning-milestone', 'engineering-specify', 'engineering-design', 'engineering-tests', 'development-tasks', 'development-implement', 'quality-verify', 'quality-release', 'architecture-decision', 'system-knowledge', 'system-maintain')
TRUST = {'authoritative_project', 'trusted_configuration', 'source_code', 'untrusted_external'}

class ContractError(ValueError): pass

@contextmanager
def locked(root: Path):
    # POSIX project-scoped writer lock, held across read-modify-write.
    project = within(root, '.specharness')
    project.mkdir(parents=True, exist_ok=True)
    with open(project / '.write.lock', 'a+b') as lock_file:
        fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
        try: yield
        finally: fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)

def mutation(fn):
    @functools.wraps(fn)
    def wrapper(root, *args, **kwargs):
        with locked(root): return fn(root,*args,**kwargs)
    return wrapper


def within(root: Path, relative: str) -> Path:
    if not relative or Path(relative).is_absolute(): raise ContractError('Only relative paths accepted')
    r=root.resolve(); p=(r / relative).resolve()
    if not p.is_relative_to(r): raise ContractError('Path outside project root')
    return p

def digest(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()

def load(root: Path) -> dict:
    path=within(root,'.specharness/project.json')
    if not path.exists(): raise ContractError('Project not initialized')
    return json.loads(path.read_text())

def save(root: Path, value: dict):
    dest=within(root,'.specharness/project.json')
    dest.parent.mkdir(parents=True,exist_ok=True)
    fd, name = tempfile.mkstemp(prefix='.project-', suffix='.tmp', dir=dest.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as stream:
            stream.write(json.dumps(value,indent=2,sort_keys=True)+'\n')
            stream.flush(); os.fsync(stream.fileno())
        os.replace(name,dest)
        directory = os.open(dest.parent, os.O_RDONLY)
        try: os.fsync(directory)
        finally: os.close(directory)
    finally:
        if os.path.exists(name): os.unlink(name)

@mutation
def init(root: Path):
    if (root/'.specharness/project.json').exists(): raise ContractError('Already initialized')
    save(root, {'schema':2,'tasks':{}, 'sources':{}, 'evidence':{},'links':[], 'skills':['devflow-'+s for s in SKILLS]})

@mutation
def add_source(root: Path, relative: str, trust: str, required_for: list[str]):
    if trust not in TRUST: raise ContractError('Bad trust classification')
    p=within(root,relative)
    if not p.is_file(): raise ContractError('Source does not exist')
    db=load(root)
    db['sources'][relative]={'trust':trust,'sha256':digest(p.read_bytes()),'required_for':sorted(set(required_for))}
    save(root,db)

@mutation
def add_task(root: Path, task: str, scope='step', prerequisites=None, checks=None):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{1,80}',task): raise ContractError('Invalid task ID')
    if scope not in {'feature','step','milestone','release'}: raise ContractError('Unknown scope')
    db=load(root)
    if task in db['tasks']: raise ContractError('Duplicate task')
    db['tasks'][task]={'scope':scope,'state':'SELECTED','prerequisites':prerequisites or [],'checks':checks or [],'accepted':False,'required_approvals':[]}
    save(root,db)

def context(root: Path, task: str, skill: str, budget_chars=15000) -> dict:
    if skill not in ['devflow-'+s for s in SKILLS]: raise ContractError('Unknown skill')
    if budget_chars<1: raise ContractError('Budget must be positive')
    db=load(root)
    if task not in db['tasks']: raise ContractError('Unknown task')
    required=[]; optional=[]; missing=[]; stale=[]; usage=0
    for rel,meta in sorted(db['sources'].items()):
        if task not in meta['required_for'] and '*' not in meta['required_for']: optional.append((rel,meta)); continue
        p=within(root,rel)
        if not p.is_file(): missing.append(rel); continue
        data=p.read_bytes()
        if digest(data)!=meta['sha256']: stale.append(rel)
        required.append((rel,meta,data))
    used=[]; omitted=[]
    for rel,meta,data in required:
        if usage+len(data)>budget_chars: missing.append(rel+' (budget exceeded)'); continue
        usage+=len(data);used.append({'path':rel,'trust':meta['trust'],'sha256':digest(data),'required':True,'text':data.decode('utf-8','replace')})
    for rel,meta in optional:
        p=within(root,rel)
        if not p.is_file(): omitted.append(rel); continue
        data=p.read_bytes()
        if usage+len(data)>budget_chars: omitted.append(rel); continue
        usage+=len(data);used.append({'path':rel,'trust':meta['trust'],'sha256':digest(data),'required':False,'text':data.decode('utf-8','replace')})
    status='CONTEXT_INCOMPLETE' if missing or stale else 'READY'
    return {'task':task,'skill':skill,'status':status,'used_chars':usage,'budget_chars':budget_chars,'sources':used,'missing_required':missing,'stale_required':stale,'omitted_optional':omitted}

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

def gate(root: Path, target: str) -> dict:
    db=load(root)
    if target not in db['tasks']: raise ContractError('Unknown target')
    item=db['tasks'][target]
    problems=[]
    for dep in item['prerequisites']:
        if dep not in db['tasks'] or not db['tasks'][dep].get('accepted') or db['tasks'][dep].get('invalidated'): problems.append('Unaccepted prerequisite: '+dep)
    for check in item['checks']:
        e=db['evidence'].get(target,{}).get(check)
        if e is None or e['status']!='PASS' or not e.get('verified'):
            problems.append('Missing independently verified passing evidence: '+check)
        elif any(db['sources'].get(rel,{}).get('sha256')!=sha or not within(root,rel).exists() or digest(within(root,rel).read_bytes())!=sha for rel,sha in e.get('source_sha256',{}).items()):
            problems.append('Check evidence refers to stale source snapshot: '+check)
    # Review decisions are explicit, source-bound prerequisites; self-declared actors
    # are advisory and never satisfy a host-authenticated approval policy.
    required_stages=item.get('required_approvals',[])
    for stage in required_stages:
        approval=db.get('approvals',{}).get(target,{}).get(stage)
        if not approval: problems.append('Missing required review: '+stage);continue
        for rel,sha in approval.get('source_snapshot',{}).items():
            p=within(root,rel)
            if not p.is_file() or digest(p.read_bytes())!=sha: problems.append('Stale review: '+stage+' / '+rel)
    # Explicitly disallow a milestone PASS with no checks and no prerequisites.
    if not item['checks']: problems.append('No acceptance evidence checks declared')
    if item.get('invalidated'): problems.append('Task invalidated by upstream changes')
    stale=[]
    for rel,meta in db['sources'].items():
        if target not in meta['required_for'] and '*' not in meta['required_for']: continue
        p=within(root,rel)
        if not p.is_file() or digest(p.read_bytes())!=meta['sha256']: stale.append(rel)
    if stale: problems.extend('Stale source: '+x for x in stale)
    return {'target':target,'status':'BLOCKED' if problems else 'PASS','problems':problems}

@mutation
def accept(root: Path, target: str):
    result=gate(root,target)
    if result['status']!='PASS': raise ContractError('Gate not passed: '+', '.join(result['problems']))
    db=load(root);db['tasks'][target]['accepted']=True;db['tasks'][target]['state']='ACCEPTED';save(root,db)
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
        sources={rel:digest(within(root,rel).read_bytes()) if within(root,rel).is_file() else None for rel,meta in db['sources'].items() if target in meta['required_for'] or '*' in meta['required_for']}
        current={rel:db['sources'][rel]['sha256'] for rel in sources}
        if sources!=current:raise ContractError('Cannot execute against stale declared sources')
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
        after={rel:digest(within(root,rel).read_bytes()) if within(root,rel).is_file() else None for rel in sources}
        if after!=sources or any(db['sources'].get(rel,{}).get('sha256')!=sha for rel,sha in sources.items()):status='BLOCKED';output+='\nSource changed during execution'
        ev={'status':status,'command':argv,'exit_code':exit_code,'revision':'source-snapshot:'+digest(json.dumps(sources,sort_keys=True).encode()),
            'verified':status!='BLOCKED','origin':'local_subprocess','output':output,'duration_s':round(time.monotonic()-start,3),'source_sha256':sources}
        db['evidence'].setdefault(target,{})[check]=ev
        save(root,db)
    return {'target':target,'check':check,'status':status,'exit_code':exit_code,'output':output}
