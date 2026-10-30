"""Read-only, explicitly selected DevFlow context planning, symbol lookup and resume preflight.

This helper never invokes a skill, reads arbitrary network resources, changes project files,
claims semantic correctness, or performs model-context compaction. Python 3.9+ stdlib.
"""
from __future__ import annotations
import argparse
import sys
import ast
import hashlib
import json
import re
import subprocess
from pathlib import Path

# Read-only installed helpers must not create __pycache__ on importing validators.
sys.dont_write_bytecode = True
# In installed projects validators live beside the shared runtime, not in a
# coding-host directory. The source kit continues to use tools/ directly.
_installed_validator = Path(__file__).resolve().parent.parent / 'validators'
if _installed_validator.is_dir():
    sys.path.insert(0, str(_installed_validator))


def runtime_project_root():
    here = Path(__file__).resolve()
    if here.parent.name == 'context_harness' and here.parent.parent.name == '.corebase-devflow':
        return here.parent.parent.parent
    return Path.cwd()

WORK_ID = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_.-]{0,100}$')
SKILL_ID = re.compile(r'^devflow-[a-z]+(?:-[a-z]+)+$')
STATES = {'RESOLVED','MISSING','UNKNOWN','CONFLICTED','NOT_APPLICABLE'}
# Never emit raw credentials or unbounded source data. These checks are best effort;
# project owners should still restrict the code host's filesystem permissions.
SENSITIVE_NAMES = {'.env', '.env.local', '.env.production', 'id_rsa', 'id_ed25519'}
READABLE_SUFFIX = {'.py','.js','.jsx','.ts','.tsx','.go','.rs','.java','.md','.json','.yaml','.yml','.toml','.txt','.sh','.sql'}


def safe_file(root, relative, must_exist=True):
    """Resolve a local project-relative regular file, rejecting links even in parents."""
    if not isinstance(relative,str) or not relative or relative.startswith('/') or '\\' in relative or '://' in relative:
        raise ValueError('Unsupported or unsafe local path: '+str(relative))
    parts=Path(relative).parts
    if not parts or any(part in ('.','..') for part in parts) or ':' in parts[0]:
        raise ValueError('Unsupported path components: '+str(relative))
    base=Path(root).resolve()
    cursor=base
    for part in parts:
        cursor=cursor/part
        if cursor.is_symlink():
            raise ValueError('Symlink in source path: '+relative)
    if not cursor.resolve().is_relative_to(base):
        raise ValueError('Source escapes repository: '+relative)
    if must_exist and not cursor.is_file():
        raise ValueError('File not found: '+relative)
    if cursor.name.lower() in SENSITIVE_NAMES or cursor.suffix.lower() in ('.pem', '.key', '.p12'):
        raise ValueError('Sensitive source type is not inspectable: '+relative)
    return cursor


def read_json_file(root, locator):
    return json.loads(safe_file(root,locator).read_text(encoding='utf-8'))


def git_snapshot(project):
    """Git is advisory; absence or failure is UNKNOWN, never CLEAN."""
    if not (Path(project)/'.git').exists():
        return {'revision':'UNKNOWN','working_tree':'UNKNOWN'}
    try:
        def cmd(*args):
            proc=subprocess.run(['git','-C',str(project)]+list(args),capture_output=True,text=True,timeout=5,check=True)
            return proc.stdout.strip()
        revision=cmd('rev-parse','--verify','HEAD')
        state='DIRTY' if cmd('status','--porcelain','--untracked-files=normal') else 'CLEAN'
        return {'revision':revision if re.fullmatch('[a-f0-9]{40,64}',revision) else 'UNKNOWN','working_tree':state}
    except (OSError,subprocess.SubprocessError):
        return {'revision':'UNKNOWN','working_tree':'UNKNOWN'}


def load_contract(kit,skill):
    if not SKILL_ID.fullmatch(skill): raise ValueError('Invalid skill name')
    path=Path(kit)/'skills'/skill/'references/contract.json'
    if not path.is_file() and (Path(kit) / 'manifest.json').is_file():
        manifest = json.loads((Path(kit) / 'manifest.json').read_text(encoding='utf-8'))
        if manifest.get('schema') != 2 or not isinstance(manifest.get('hosts'), dict):
            raise ValueError('Invalid installed harness manifest')
        project = Path(kit).resolve().parent
        candidates = []
        for host in sorted(manifest['hosts']):
            # Only manifest-registered hosts are eligible; never follow symlinks.
            candidate = safe_file(project, host + '/skills/' + skill + '/references/contract.json', must_exist=False)
            if candidate.is_file():
                candidates.append(candidate)
        if candidates:
            digests = {hashlib.sha256(x.read_bytes()).hexdigest() for x in candidates}
            if len(digests) != 1:
                raise ValueError('Installed hosts have mismatched skill contracts: '+skill)
            path = candidates[0]
    if not path.is_file(): raise ValueError('Unknown or unavailable selected skill: '+skill)
    data=json.loads(path.read_text(encoding='utf-8'))
    if data.get('skill')!=skill or data.get('invocation')!={'mode':'manual','auto_next':False}:
        raise ValueError('Skill contract is not a valid manual-only contract')
    return data


def plan(kit, project, skill, work_id, request):
    """Build an honest context decision record from explicit bindings; no repository-wide scan."""
    if not WORK_ID.fullmatch(work_id): raise ValueError('Invalid work ID')
    if not isinstance(request,dict): raise ValueError('Context request must be an object')
    unknown=set(request)-{'objective','bindings','excluded_candidates','semantic_tools_available','scope_paths'}
    if unknown: raise ValueError('Unknown request fields: '+', '.join(sorted(unknown)))
    contract=load_contract(kit,skill)
    objective=request.get('objective','')
    if not isinstance(objective,str) or not objective.strip(): raise ValueError('Explicit task objective required')
    bindings=request.get('bindings',{})
    if not isinstance(bindings,dict): raise ValueError('bindings must map input IDs to local source paths')
    declared={i['id']:i for i in contract['inputs']}
    if set(bindings)-set(declared): raise ValueError('Undeclared input binding: '+repr(sorted(set(bindings)-set(declared))))
    decision=[]; blockers=[]; required_roles=[]; selected=set()
    for entry in contract['inputs']:
        role=entry['id']; necessity=entry['necessity']; spec=bindings.get(role)
        selectors={s['input_id']:s for s in contract.get('context',{}).get('source_roles',[])}
        strategy=selectors.get(role,{}).get('retrieval','explicit_reference')
        applicability='REQUIRED' if necessity=='required' else 'UNKNOWN' if necessity=='conditional' else 'OPTIONAL'
        if spec is not None and (not isinstance(spec,dict) or set(spec)-{'paths','applicable','reason'}):
            raise ValueError('Input binding must contain paths, applicable and/or reason')
        spec=spec or {}
        applicable=spec.get('applicable')
        if applicable is not None and type(applicable) is not bool: raise ValueError('applicable must be boolean')
        if necessity=='required' and applicable is False: raise ValueError('Required input cannot be disabled: '+role)
        if necessity=='conditional':
            if applicable is True: applicability='REQUIRED'
            elif applicable is False: applicability='NOT_APPLICABLE'
        if necessity=='optional' and applicable is True: applicability='SELECTED'
        if entry['source']=='user' and not spec and applicability=='REQUIRED':
            decision.append({'role':role,'necessity':necessity,'applicability':applicability,
                'state':'RESOLVED','retrieval':'user_request',
                'reason':'Explicit user task objective (not an authorization or approval)',
                'sources':[{'path':'user-request','revision_or_digest':'UNKNOWN','status':'UNKNOWN'}],
                'findings':[]})
            required_roles.append(role)
            continue
        paths=spec.get('paths',[])
        if not isinstance(paths,list) or any(not isinstance(x,str) for x in paths): raise ValueError('paths must be strings')
        if len(paths)>32: raise ValueError('Too many source paths for '+role)
        reason=spec.get('reason','')
        if not isinstance(reason,str): raise ValueError('reason must be a string')
        selected_paths=[]; errors=[]
        for locator in paths:
            try:
                file=safe_file(project,locator)
                digest='sha256:'+hashlib.sha256(file.read_bytes()).hexdigest()
                selected_paths.append({'path':locator,'revision_or_digest':digest,'status':'CURRENT_AS_CHECKED'})
                selected.add(locator)
            except (ValueError,OSError) as exc:
                errors.append(str(exc))
        if applicability=='NOT_APPLICABLE':
            if paths: errors.append('Not-applicable input must not select sources')
            state='NOT_APPLICABLE'
        elif selected_paths and not errors and (applicability!='UNKNOWN'):
            state='RESOLVED'
        elif selected_paths and not errors and applicability=='UNKNOWN':
            state='UNKNOWN'; errors.append('Conditional input applicability not established')
        else:
            state='MISSING' if not selected_paths else 'UNKNOWN'
            if applicability=='UNKNOWN': errors.append('Conditional applicability unknown')
        if errors and (paths or applicability=='SELECTED'):
            blockers.append(role+': explicitly bound context cannot be verified: '+ ' / '.join(errors))
        if applicability=='REQUIRED': required_roles.append(role)
        if applicability=='REQUIRED' and state!='RESOLVED': blockers.append(role+': '+(' / '.join(errors) if errors else 'missing required binding'))
        if necessity=='conditional' and applicability=='UNKNOWN': blockers.append(role+': conditional applicability unresolved')
        decision.append({'role':role,'necessity':necessity,'applicability':applicability,'state':state,
                         'retrieval':strategy,'reason':reason or 'Source required by selected skill contract',
                         'sources':selected_paths,'findings':errors})
    excluded=request.get('excluded_candidates',[])
    if not isinstance(excluded,list) or len(excluded)>100: raise ValueError('Invalid excluded_candidates')
    verified_excluded=[]
    for entry in excluded:
        if not isinstance(entry,dict) or set(entry)!={'path','reason'} or not isinstance(entry['reason'],str) or not entry['reason'].strip():
            raise ValueError('Excluded candidate requires path and rationale')
        safe_file(project,entry['path'],must_exist=False)
        if entry['path'] in selected: raise ValueError('Cannot include and exclude same context source')
        verified_excluded.append(entry)
    scopes=request.get('scope_paths',[])
    if not isinstance(scopes,list) or len(scopes)>30: raise ValueError('Invalid scope_paths')
    for path in scopes:
        safe_file(project,path,must_exist=False)
    semantic=request.get('semantic_tools_available',False)
    if type(semantic) is not bool: raise ValueError('semantic_tools_available must be boolean')
    return {'schema':'devflow-context-plan-v1','work_id':work_id,'selected_skill':skill,
            'objective':objective,'context_assurance':{
               'coverage_status':'BLOCKED' if blockers else 'READY_AS_DECLARED',
               'required_source_roles':required_roles,'source_decisions':decision,
               'excluded_candidates':verified_excluded,'blocking_questions':blockers,
               'note':'READY_AS_DECLARED confirms paths/digests and declared input completeness only, not semantic sufficiency, approval, or reading.'},
            'retrieval_capabilities':{'semantic_tools_available':semantic,
               'preferred_strategy':'semantic-symbol-query' if semantic else 'scoped-text-or-AST-fallback',
               'scope_paths':scopes},'source_snapshot':git_snapshot(project),
            'next_skill_auto_invoked':False}


def inspect_symbol(project,locator,symbol,max_bytes=512000):
    """Read one explicitly scoped file. Python AST first, bounded text fallback for other languages."""
    if not isinstance(symbol,str) or not re.fullmatch(r'[A-Za-z_$][\w.$-]{0,120}',symbol):
        raise ValueError('Invalid symbol query')
    f=safe_file(project,locator)
    if f.suffix.lower() not in READABLE_SUFFIX: raise ValueError('Unsupported source file type')
    if f.stat().st_size>max_bytes: raise ValueError('Source exceeds bounded scan size')
    text=f.read_text(encoding='utf-8')
    matches=[]
    if f.suffix=='.py':
        try:
            tree=ast.parse(text)
            for node in ast.walk(tree):
                if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and node.name==symbol.rsplit('.',1)[-1]:
                    matches.append({'kind':type(node).__name__,'start_line':node.lineno,'end_line':getattr(node,'end_lineno',node.lineno),'confidence':'AST_DEFINITION'})
        except SyntaxError:
            pass
    if not matches:
        for i,line in enumerate(text.splitlines(),1):
            if re.search(r'(?<![\w$])'+re.escape(symbol.rsplit('.',1)[-1])+r'(?![\w$])',line):
                matches.append({'kind':'text-match','start_line':i,'end_line':i,'confidence':'TEXT_MATCH_NOT_SEMANTIC'})
            if len(matches)>=60: break
    return {'source':locator,'symbol':symbol,'retrieval':'python-ast' if matches and matches[0]['confidence']=='AST_DEFINITION' else 'bounded-text-fallback',
            'matches':matches,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),
            'limitations':'Text matches are not proven definitions or cross-file references; no semantic server is implied.'}


def resume(project,record):
    """Read-only recheck of previously recorded local sources; unknown is never fresh."""
    if not isinstance(record,dict):raise ValueError('Record must be an object')
    if 'context_assurance' in record and 'source_decisions' in record['context_assurance']:
        entries=[{'path':s['path'],'digest':s.get('revision_or_digest','UNKNOWN')} for d in record['context_assurance']['source_decisions'] for s in d.get('sources',[])]
    else:
        entries=[{'path':s['path_or_uri'],'digest':s.get('revision_or_digest','UNKNOWN')} for s in record.get('sources',[]) if isinstance(s,dict) and isinstance(s.get('path_or_uri'),str)]
    results=[]
    for item in entries:
        path=item['path']; digest=item['digest']; state='UNKNOWN'
        try:
            f=safe_file(project,path)
            actual='sha256:'+hashlib.sha256(f.read_bytes()).hexdigest()
            if isinstance(digest,str) and re.fullmatch(r'sha256:[a-f0-9]{64}',digest):
                state='CURRENT_AS_CHECKED' if digest==actual else 'CHANGED'
        except (ValueError,OSError):
            state='MISSING'
        results.append({'path':path,'observed_state':state,'previous_digest':digest})
    snapshot=git_snapshot(project)
    declared_snapshot=record.get('source_snapshot',{})
    revision_changed=isinstance(declared_snapshot,dict) and declared_snapshot.get('revision') not in (snapshot['revision'],None)
    requires_recheck=any(x['observed_state']!='CURRENT_AS_CHECKED' for x in results) or snapshot['working_tree']!='CLEAN' or revision_changed
    return {'schema':'devflow-context-resume-v1','work_id':record.get('work_id','UNKNOWN'),
            'selected_skill':record.get('selected_skill',record.get('producing_skill','UNKNOWN')),
            'source_rechecks':results,'source_snapshot':snapshot,
            'revision_changed':revision_changed,'recheck_required':requires_recheck,
            'status':'REVIEW_REQUIRED' if requires_recheck else 'LOCALLY_FRESH_AS_CHECKED',
            'note':'Does not invoke skills, assert semantic consistency, or approve outputs.'}


def bounded_json(path, maximum=262144):
    """Read a user-supplied request or receipt with a strict byte bound."""
    path = Path(path)
    if not path.is_file() or path.stat().st_size > maximum:
        raise ValueError('JSON input missing or exceeds size limit')
    data = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(data, dict):
        raise ValueError('JSON input must be an object')
    return data


def inspect_excerpt(project, locator, start_line=1, lines=25):
    """Bounded, numbered, best-effort-redacted excerpt from one explicit file."""
    if type(start_line) is not int or type(lines) is not int or not 1 <= start_line <= 1000000 or not 1 <= lines <= 80:
        raise ValueError('Invalid excerpt line range')
    source = safe_file(project, locator)
    if source.suffix.lower() not in READABLE_SUFFIX or source.stat().st_size > 512000:
        raise ValueError('Unsupported or oversized source')
    content = source.read_text(encoding='utf-8')
    relevant = content.splitlines()[start_line - 1:start_line - 1 + lines]
    redacted = []
    for number, line in enumerate(relevant, start_line):
        if re.search(r'-----BEGIN .{0,40}PRIVATE KEY-----|\bAKIA[0-9A-Z]{16}\b|\bghp_[A-Za-z0-9]{20,}\b|\bsk-[A-Za-z0-9]{20,}\b', line):
            safe = '[REDACTED POTENTIAL SECRET]'
        else:
            safe = re.sub(r'(?i)\b(password|api[_-]?key|access[_-]?token|secret|authorization)\b(\s*[:=]\s*)([^\s,;]+)',r'\1\2[REDACTED]',line)
        redacted.append({'line': number, 'text': safe[:320]})
    # Even already-selected context must stay bounded at the tool-output boundary.
    while len(json.dumps(redacted).encode('utf-8')) > 8192:
        redacted.pop()
    return {'schema':'devflow-bounded-excerpt-v1','path':locator,'start_line':start_line,
            'lines':redacted,'truncated':len(redacted) < len(relevant) or any(len(x)>320 for x in relevant),
            'sha256':'sha256:'+hashlib.sha256(source.read_bytes()).hexdigest(),
            'note':'Best-effort redaction only; host permissions must protect sensitive files. No semantic assertion.'}


def context_metrics(project, selection):
    """Measure declared source excerpts only. Input-token values remain NOT_MEASURED unless explicitly supplied."""
    if not isinstance(selection, dict) or set(selection)-{'excerpts','required_source_count','required_resolved_count','host_telemetry'}:
        raise ValueError('Unknown context selection fields')
    excerpts = selection.get('excerpts', [])
    if not isinstance(excerpts,list) or len(excerpts)>32:
        raise ValueError('Maximum 32 selected excerpts')
    collected=[]; total=0; sources=set()
    for item in excerpts:
        if not isinstance(item,dict) or set(item)!={'path','start_line','end_line'}:
            raise ValueError('Excerpt must declare path, start_line and end_line')
        first,last=item['start_line'],item['end_line']
        if type(first) is not int or type(last) is not int or not 1<=first<=last or last-first>=80:
            raise ValueError('Invalid measured excerpt range')
        source=safe_file(project,item['path'])
        if source.suffix.lower() not in READABLE_SUFFIX or source.stat().st_size>512000:
            raise ValueError('Unsupported measured source')
        lines=source.read_text(encoding='utf-8').splitlines(keepends=True)
        if last>len(lines): raise ValueError('Excerpt exceeds end of source')
        excerpt=''.join(lines[first-1:last]); data=excerpt.encode('utf-8')
        total+=len(data)
        if total>65536:raise ValueError('Measured excerpts exceed 64 KiB')
        collected.append(excerpt);sources.add(item['path'])
    required=selection.get('required_source_count',0)
    resolved=selection.get('required_resolved_count',0)
    if any(type(v) is not int or v<0 for v in (required,resolved)) or resolved>required:
        raise ValueError('Invalid required source coverage counts')
    telemetry=selection.get('host_telemetry')
    if telemetry is not None:
        if not isinstance(telemetry,dict) or set(telemetry)!={'model_id','input_tokens'} or not isinstance(telemetry['model_id'],str) or not telemetry['model_id'].strip() or type(telemetry['input_tokens']) is not int or telemetry['input_tokens']<0:
            raise ValueError('Host telemetry requires explicit model_id and nonnegative input_tokens')
    return {'selected_source_count':len(sources),'selected_excerpt_chars':sum(map(len,collected)),
            'selected_excerpt_bytes':total,'duplicate_excerpt_count':len(collected)-len(set(collected)),
            'required_source_count':required,'required_resolved_count':resolved,
            'host_reported_input_tokens':telemetry['input_tokens'] if telemetry else 'NOT_MEASURED',
            'host_model_id':telemetry['model_id'] if telemetry else 'NOT_MEASURED',
            'measurement_origin':'host-telemetry' if telemetry else 'observed-excerpts'}


def assure_plan(project, receipt):
    """Structural assurance, not semantic verification or approval."""
    if not isinstance(receipt,dict) or not isinstance(receipt.get('selected_skill'),str) or not isinstance(receipt.get('context_assurance'),dict):
        raise ValueError('Expected context plan receipt')
    from validate_artifacts import check_context_assurance
    findings=check_context_assurance(receipt['context_assurance'],project,
                                     {'producing_skill':receipt['selected_skill'],'output_status':'PARTIAL'})
    errors=[message for severity,message in findings if severity=='ERROR']
    if receipt['context_assurance'].get('coverage_status')!='READY_AS_DECLARED':
        errors.append('Declared context not ready')
    return {'status':'BLOCKED' if errors else 'STRUCTURALLY_READY',
            'findings':[{'severity':severity,'message':message} for severity,message in findings],
            'blockers':errors, 'approval':'NOT_EVALUATED',
            'note':'No confirmation of relevance, security of execution, actual source reading or correctness.'}


def handoff_preflight(project, receipt):
    """Check a structured handoff without modifying files or invoking another skill."""
    if not isinstance(receipt,dict):raise ValueError('Expected handoff object')
    from validate_artifacts import check_context_record
    work_id=receipt.get('work_id','')
    path=receipt.get('artifact_path','')
    if not isinstance(work_id,str) or not WORK_ID.fullmatch(work_id):
        raise ValueError('Invalid handoff work ID')
    if not isinstance(path,str):raise ValueError('Invalid artifact path')
    safe_file(project,path,must_exist=False)
    findings=check_context_record(receipt,project,work_id,path)
    blockers=[msg for level,msg in findings if level=='ERROR']
    result=resume(project,receipt)
    if result['recheck_required']:
        blockers.append('Sources or working-tree require review before resumption')
    return {'status':'REVIEW_REQUIRED' if blockers else 'STRUCTURALLY_READY',
            'blockers':blockers,'findings':[{'severity':k,'message':v} for k,v in findings],
            'resumption':result,'next_skill_auto_invoked':False,
            'approval':'NOT_EVALUATED'}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--kit',default=str(Path(__file__).resolve().parent.parent))
    sub=ap.add_subparsers(dest='command',required=True)
    p=sub.add_parser('plan');p.add_argument('--project',default=str(runtime_project_root()));p.add_argument('--skill',required=True);p.add_argument('--work-id',required=True);p.add_argument('--request',required=True)
    p=sub.add_parser('resume');p.add_argument('--project',default=str(runtime_project_root()));p.add_argument('--record',required=True)
    p=sub.add_parser('symbol');p.add_argument('--project',default=str(runtime_project_root()));p.add_argument('--file',required=True);p.add_argument('--name',required=True)
    p=sub.add_parser('inspect');p.add_argument('--project',default=str(runtime_project_root()));p.add_argument('--file',required=True);p.add_argument('--start-line',type=int,default=1);p.add_argument('--lines',type=int,default=25)
    p=sub.add_parser('metrics');p.add_argument('--project',default=str(runtime_project_root()));p.add_argument('--selection',required=True)
    p=sub.add_parser('assure');p.add_argument('--project',default=str(runtime_project_root()));p.add_argument('--record',required=True)
    p=sub.add_parser('handoff');p.add_argument('--project',default=str(runtime_project_root()));p.add_argument('--record',required=True)
    args=ap.parse_args()
    try:
        if args.command=='plan':
            request=bounded_json(args.request)
            result=plan(args.kit,args.project,args.skill,args.work_id,request)
            status=2 if result['context_assurance']['blocking_questions'] else 0
        elif args.command=='resume':
            result=resume(args.project,bounded_json(args.record))
            status=2 if result['recheck_required'] else 0
        elif args.command=='symbol':
            result=inspect_symbol(args.project,args.file,args.name)
            status=0
        elif args.command=='inspect':
            result=inspect_excerpt(args.project,args.file,args.start_line,args.lines)
            status=0
        elif args.command=='metrics':
            result=context_metrics(args.project,bounded_json(args.selection))
            status=0
        elif args.command=='assure':
            result=assure_plan(args.project,bounded_json(args.record))
            status=2 if result['status']=='BLOCKED' else 0
        else:
            result=handoff_preflight(args.project,bounded_json(args.record))
            status=2 if result['status']=='REVIEW_REQUIRED' else 0
        print(json.dumps(result,indent=2,sort_keys=True));return status
    except (OSError,ValueError,KeyError,TypeError) as exc:
        print(json.dumps({'status':'ERROR','message':str(exc)}));return 1

if __name__=='__main__': raise SystemExit(main())
