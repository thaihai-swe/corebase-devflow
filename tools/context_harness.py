"""Read-only, explicitly selected DevFlow context planning, symbol lookup and resume preflight.

This helper never invokes a skill, reads arbitrary network resources, changes project files,
claims semantic correctness, or performs model-context compaction. Python 3.9+ stdlib.
"""
from __future__ import annotations
import argparse
import ast
import hashlib
import json
import re
import subprocess
from pathlib import Path

WORK_ID = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_.-]{0,100}$')
SKILL_ID = re.compile(r'^devflow-[a-z]+(?:-[a-z]+)+$')
STATES = {'RESOLVED','MISSING','UNKNOWN','CONFLICTED','NOT_APPLICABLE'}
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


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--kit',default=str(Path(__file__).resolve().parent.parent))
    sub=ap.add_subparsers(dest='command',required=True)
    p=sub.add_parser('plan');p.add_argument('--project',required=True);p.add_argument('--skill',required=True);p.add_argument('--work-id',required=True);p.add_argument('--request',required=True)
    p=sub.add_parser('resume');p.add_argument('--project',required=True);p.add_argument('--record',required=True)
    p=sub.add_parser('symbol');p.add_argument('--project',required=True);p.add_argument('--file',required=True);p.add_argument('--name',required=True)
    args=ap.parse_args()
    try:
        if args.command=='plan':
            request=json.loads(Path(args.request).read_text(encoding='utf-8'))
            result=plan(args.kit,args.project,args.skill,args.work_id,request)
            status=2 if result['context_assurance']['blocking_questions'] else 0
        elif args.command=='resume':
            result=resume(args.project,json.loads(Path(args.record).read_text(encoding='utf-8')))
            status=2 if result['recheck_required'] else 0
        else:
            result=inspect_symbol(args.project,args.file,args.name)
            status=0
        print(json.dumps(result,indent=2,sort_keys=True));return status
    except (OSError,ValueError,KeyError,TypeError) as exc:
        print(json.dumps({'status':'ERROR','message':str(exc)}));return 1

if __name__=='__main__': raise SystemExit(main())
