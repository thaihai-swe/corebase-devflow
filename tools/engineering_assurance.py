"""Read-only engineering assurance for manually invoked CoreBase DevFlow skills.

No skill execution, autonomous state transition, source editing, or semantic PASS.
Python 3.9+ standard library.
"""
import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

STARTERS = {
 'docs/product/product-definition.md':'devflow-product-define',
 'docs/requirements/software-requirements.md':'devflow-product-define',
 'docs/architecture/architecture-overview.md':'devflow-architecture-design',
 'docs/design/design-overview.md':'project documentation index',
 'docs/delivery/milestone-roadmap.md':'devflow-planning-roadmap',
}
STATES = {'NOT_STARTED','DRAFT','IN_REVIEW','ACCEPTED','BLOCKED','STALE','SUPERSEDED'}
ALLOWED = {
 'STALE':{'STALE','DRAFT','IN_REVIEW','BLOCKED','SUPERSEDED'},
 'NOT_STARTED':{'NOT_STARTED','DRAFT','BLOCKED'},
 'DRAFT':{'DRAFT','IN_REVIEW','BLOCKED','SUPERSEDED'},
 'IN_REVIEW':{'IN_REVIEW','DRAFT','ACCEPTED','BLOCKED','STALE','SUPERSEDED'},
 'ACCEPTED':{'ACCEPTED','IN_REVIEW','STALE','SUPERSEDED'},
 'BLOCKED':{'BLOCKED','DRAFT','IN_REVIEW','SUPERSEDED'},
 'SUPERSEDED':{'SUPERSEDED'},
}
ID_PATTERN = re.compile(r'\b(?:AC|REQ|FR|NFR|TASK|TEST)-[A-Za-z0-9-]+\b')
PATH_REF = re.compile(r'(?<![A-Za-z0-9/])(?:docs|artifacts)/[A-Za-z0-9_./{}-]+\.md\b')
SENSITIVE = re.compile(r'(?i)(?:api[_-]?key|token|secret|password)\s*[:=]\s*\S+')

def project_path(root, relative, required=False):
    root = Path(root).resolve()
    if not isinstance(relative,str) or not relative or '\\' in relative or '://' in relative:
        raise ValueError('Invalid project-relative path')
    candidate=Path(relative)
    if candidate.is_absolute() or any(part in ('..','.') for part in candidate.parts):
        raise ValueError('Path escapes project')
    cursor=root
    for part in candidate.parts:
        cursor=cursor/part
        if cursor.is_symlink():
            raise ValueError('Symlink path rejected')
    if not cursor.resolve().is_relative_to(root):
        raise ValueError('Path escapes project')
    if required and not cursor.is_file():
        raise ValueError('File missing: '+relative)
    return cursor

def parsed_status(content):
    found=re.search(r'^Status:\s*([A-Z_]+)\s*$',content,re.M)
    return found.group(1) if found else None

def finding(level,code,path,detail):
    return {'level':level,'code':code,'path':path,'detail':detail}

def lifecycle(root, requested=None, proposed=None, authority=None):
    results=[]; changes=[]
    names=[requested] if requested else list(STARTERS)
    for name in names:
        try: path=project_path(root,name,required=True)
        except ValueError as exc:
            results.append(finding('ERROR','MISSING_OR_UNSAFE',name,str(exc)));continue
        text=path.read_text(encoding='utf-8',errors='replace'); current=parsed_status(text)
        if current not in STATES:
            results.append(finding('ERROR','INVALID_STATUS',name,str(current)));continue
        if 'Owner: '+STARTERS.get(name,'') not in text and name in STARTERS:
            results.append(finding('WARNING','OWNER_MISMATCH',name,'Declared owner differs from canonical starter owner'))
        if current=='ACCEPTED' and ('NOT_APPROVED' in text or 'To be completed' in text):
            results.append(finding('ERROR','UNSUPPORTED_ACCEPTANCE',name,'Accepted starter contains unreviewed placeholder or NOT_APPROVED'))
        if proposed:
            if proposed not in STATES or proposed not in ALLOWED[current]:
                results.append(finding('ERROR','INVALID_TRANSITION',name,current+' -> '+str(proposed)))
            elif proposed=='ACCEPTED' and not authority:
                results.append(finding('ERROR','MISSING_AUTHORITY',name,'Acceptance requires independent recorded reviewer identity'))
            else: changes.append({'path':name,'from':current,'proposed':proposed,'applied':False})
    return results,changes

def resolve_feature_workspace(root, feature_id, milestone_id=None):
    """Resolve a standalone work item; optionally verify explicit milestone membership."""
    root = Path(root).resolve()
    def valid_id(value):
        return isinstance(value, str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,100}', value)
    if not valid_id(feature_id) or (milestone_id is not None and not valid_id(milestone_id)):
        raise ValueError('Unsafe work or milestone ID')
    parent = root / 'artifacts'
    if parent.is_symlink() or not parent.is_dir():
        raise ValueError('Artifacts directory not found or unsafe; explicitly reconcile legacy milestone workspaces before validation')
    matches = [p for p in sorted(parent.iterdir())
               if p.name not in ('milestones', 'releases') and
               (p.name == feature_id or p.name.startswith(feature_id + '-'))]
    if not matches:
        raise ValueError('Work workspace not found for ' + feature_id + '; legacy content is not migrated automatically')
    if len(matches) != 1:
        raise ValueError('Ambiguous work workspace for ' + feature_id)
    selected = matches[0]
    if selected.is_symlink() or not selected.is_dir() or not selected.resolve().is_relative_to(root):
        raise ValueError('Unsafe work workspace')
    if milestone_id is not None:
        grouping = parent / 'milestones'
        if grouping.is_symlink() or not grouping.is_dir():
            raise ValueError('Selected milestone not found or unsafe')
        groups = [p for p in sorted(grouping.iterdir())
                  if p.name == milestone_id or p.name.startswith(milestone_id + '-')]
        if len(groups) != 1 or groups[0].is_symlink() or not groups[0].is_dir():
            raise ValueError('Selected milestone missing, ambiguous or unsafe')
        plan = groups[0] / 'milestone-plan.md'
        if plan.is_symlink() or not plan.is_file():
            raise ValueError('Selected milestone plan missing or unsafe')
        text = plan.read_text(encoding='utf-8')
        if not re.search(r'(?<![A-Za-z0-9_-])' + re.escape(feature_id) + r'(?![A-Za-z0-9_-])', text):
            raise ValueError('Milestone plan does not reference work ID ' + feature_id)
        if selected.relative_to(root).as_posix() not in text:
            raise ValueError('Milestone plan does not reference canonical work path')
    return selected


def consistency(root,work_id,milestone_id=None):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,100}',work_id):
        raise ValueError('Unsafe feature ID')
    feature_workspace=resolve_feature_workspace(root,work_id,milestone_id)
    prefix=feature_workspace.relative_to(Path(root).resolve()).as_posix()
    stages=['requirements.md','technical-design.md','test-specification.md','implementation-tasks.md','implementation-record.md','verification-report.md']
    present={}; findings=[]
    for name in stages:
        relative=prefix+'/'+name
        try: p=project_path(root,relative)
        except ValueError as exc:findings.append(finding('ERROR','UNSAFE_PATH',relative,str(exc)));continue
        if p.is_file():
            content=p.read_text(encoding='utf-8',errors='replace')
            present[name]={'ids':sorted(set(ID_PATTERN.findall(content))),'digest':hashlib.sha256(p.read_bytes()).hexdigest()}
            if '{{' in content or 'To be completed' in content:
                findings.append(finding('WARNING','PLACEHOLDER',relative,'Unresolved placeholder present'))
            for ref in sorted(set(PATH_REF.findall(content))):
                if '{' in ref: continue
                try: target=project_path(root,ref)
                except ValueError:findings.append(finding('ERROR','UNSAFE_REFERENCE',relative,ref));continue
                if not target.is_file(): findings.append(finding('WARNING','UNRESOLVED_REFERENCE',relative,ref))
    if not present:
        findings.append(finding('ERROR','WORK_NOT_FOUND',prefix,'No work artifacts present'))
    else:
        feature=set(present.get('requirements.md',{}).get('ids',[]))
        design=set(present.get('technical-design.md',{}).get('ids',[]))
        tests=set(present.get('test-specification.md',{}).get('ids',[]))
        for ac in sorted(x for x in feature if x.startswith('AC-')):
            if 'technical-design.md' in present and ac not in design:
                findings.append(finding('WARNING','DESIGN_AC_GAP','technical-design.md',ac))
            if 'test-specification.md' in present and ac not in tests:
                findings.append(finding('WARNING','TEST_AC_GAP','test-specification.md',ac))
    return findings,present

def doctor(root):
    findings=[]
    manifest=project_path(root,'.corebase-devflow/manifest.json')
    if not manifest.is_file(): findings.append(finding('ERROR','MISSING_RUNTIME','.corebase-devflow','No central manifest'))
    else:
        try:
            data=json.loads(manifest.read_text());owned=data['shared']['files'];hosts=data['hosts']
            if not hosts:findings.append(finding('WARNING','NO_HOSTS','.corebase-devflow/manifest.json','No registered skill hosts'))
            for relative,expected in owned.items():
                try:p=project_path(root,relative,True)
                except ValueError as exc:findings.append(finding('ERROR','MISSING_MANAGED',relative,str(exc)));continue
                if hashlib.sha256(p.read_bytes()).hexdigest()!=expected:findings.append(finding('ERROR','MODIFIED_MANAGED',relative,'Managed digest differs'))
            for host,record in hosts.items():
                for relative,expected in record['files'].items():
                    try:p=project_path(root,relative,True)
                    except ValueError as exc:findings.append(finding('ERROR','MISSING_SKILL',relative,str(exc)));continue
                    if hashlib.sha256(p.read_bytes()).hexdigest()!=expected:findings.append(finding('ERROR','MODIFIED_SKILL',relative,'Managed digest differs'))
        except (ValueError,KeyError,TypeError) as exc: findings.append(finding('ERROR','BAD_MANIFEST','.corebase-devflow/manifest.json',str(exc)))
    for rel in STARTERS:
        try:p=project_path(root,rel)
        except ValueError as exc:findings.append(finding('ERROR','BAD_STARTER_PATH',rel,str(exc)));continue
        if not p.is_file():findings.append(finding('WARNING','MISSING_STARTER',rel,'Starter not initialized'))
        elif parsed_status(p.read_text(encoding='utf-8',errors='replace'))=='NOT_STARTED':
            findings.append(finding('INFO','NOT_STARTED',rel,'No engineering work claimed'))
    return findings

def context_score(root,selection,baseline=None):
    def load(name):
        path=project_path(root,name,True);data=json.loads(path.read_text())
        if not isinstance(data,dict) or not isinstance(data.get('selected'),list) or not isinstance(data.get('required'),list):
            raise ValueError('Selection needs selected and required arrays')
        selected=data['selected']; required=data['required']
        if len(selected)>1000 or len(required)>1000 or not all(isinstance(p,str) for p in selected+required):
            raise ValueError('Invalid or oversized selection')
        content={}
        for p in selected:
            f=project_path(root,p,True)
            if f.stat().st_size>2_000_000:raise ValueError('Source exceeds measurement limit')
            content[p]=f.read_bytes()
        missing=sorted(set(required)-set(selected))
        duplicates=len(content)-len({hashlib.sha256(b).hexdigest() for b in content.values()})
        return {'selected_sources':len(content),'selected_bytes':sum(map(len,content.values())), 'duplicate_content_count':duplicates,'required_sources':len(set(required)),'missing_required':missing,'host_input_tokens':data.get('host_input_tokens','NOT_MEASURED'),'token_origin':data.get('token_origin','NOT_MEASURED')}
    a=load(selection)
    if a['host_input_tokens']!='NOT_MEASURED' and (type(a['host_input_tokens']) is not int or a['token_origin']!='host-telemetry'):
        raise ValueError('Token readings must be host telemetry')
    b=load(baseline) if baseline else None
    comparison=None
    if b:
        valid=not a['missing_required'] and not b['missing_required'] and set(json.loads(project_path(root,selection,True).read_text())['required'])==set(json.loads(project_path(root,baseline,True).read_text())['required'])
        comparison={'comparable_required_sources':valid,'selected_byte_delta':a['selected_bytes']-b['selected_bytes'],'actual_token_delta':(a['host_input_tokens']-b['host_input_tokens'] if type(a['host_input_tokens']) is int and type(b['host_input_tokens']) is int else 'NOT_MEASURED'),'quality_comparison':'NOT_MEASURED'}
    return a,comparison

def evaluate(root,casefile):
    obj=json.loads(project_path(root,casefile,True).read_text())
    if not isinstance(obj,dict) or not isinstance(obj.get('checks'),list):raise ValueError('Evaluation file needs checks list')
    findings=[]
    for entry in obj['checks']:
        if not isinstance(entry,dict) or not all(k in entry for k in ('path','contains','must_not_contain')):raise ValueError('Invalid check')
        p=project_path(root,entry['path'],True);t=p.read_text(encoding='utf-8',errors='replace')
        for marker in entry['contains']:
            if marker not in t: findings.append(finding('ERROR','MISSING_EXPECTATION',entry['path'],marker))
        for marker in entry['must_not_contain']:
            if marker in t: findings.append(finding('ERROR','FORBIDDEN_CONTENT',entry['path'],marker))
    return findings

def feedback(root, record):
    """Validate an opt-in retrospective against local evidence; do not persist it."""
    obj=json.loads(project_path(root,record,True).read_text(encoding='utf-8'))
    required={'skill','work_id','observed_issue','source_refs','suggested_improvement','review_state'}
    if not isinstance(obj,dict) or set(obj)!=required:
        raise ValueError('Feedback must have exactly skill, work_id, observed_issue, source_refs, suggested_improvement, review_state')
    if not re.fullmatch(r'devflow-[a-z-]+',str(obj['skill'])) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,100}',str(obj['work_id'])):
        raise ValueError('Invalid skill or work ID')
    if obj['review_state'] not in ('PROPOSED','IN_REVIEW','ACCEPTED','REJECTED'):
        raise ValueError('Invalid review state')
    for key in ('observed_issue','suggested_improvement'):
        if not isinstance(obj[key],str) or not obj[key].strip() or len(obj[key])>4000:
            raise ValueError('Missing or oversized feedback field: '+key)
    if not isinstance(obj['source_refs'],list) or not obj['source_refs'] or len(obj['source_refs'])>25:
        raise ValueError('Feedback needs bounded source references')
    findings=[]
    for ref in obj['source_refs']:
        try: project_path(root,ref,True)
        except ValueError as exc: findings.append(finding('ERROR','UNVERIFIED_FEEDBACK_SOURCE',str(ref),str(exc)))
    return findings

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project',default='.')
    sub=parser.add_subparsers(dest='operation',required=True)
    x=sub.add_parser('lifecycle');x.add_argument('--file');x.add_argument('--propose');x.add_argument('--authority')
    x=sub.add_parser('consistency');x.add_argument('--work-id',required=True);x.add_argument('--milestone-id')
    sub.add_parser('doctor')
    x=sub.add_parser('metrics');x.add_argument('--selection',required=True);x.add_argument('--baseline')
    x=sub.add_parser('evaluate');x.add_argument('--case-file',required=True)
    x=sub.add_parser('feedback');x.add_argument('--record',required=True)
    args=parser.parse_args(argv);root=Path(args.project).resolve()
    try:
        if args.operation=='lifecycle':findings,extras=lifecycle(root,args.file,args.propose,args.authority);extras={'proposals':extras}
        elif args.operation=='consistency':findings,items=consistency(root,args.work_id,args.milestone_id);extras={'artifacts':items}
        elif args.operation=='doctor':findings=doctor(root);extras={}
        elif args.operation=='metrics':data,comparison=context_score(root,args.selection,args.baseline);findings=[];extras={'selection':data,'comparison':comparison}
        elif args.operation=='evaluate':findings=evaluate(root,args.case_file);extras={'evaluation_type':'deterministic_only','model_behavior':'NOT_RUN'}
        else:findings=feedback(root,args.record);extras={'feedback_mutated':False}
        status='FAIL' if any(f['level']=='ERROR' for f in findings) else ('WARN' if any(f['level']=='WARNING' for f in findings) else 'PASS')
        print(json.dumps({'status':status,'operation':args.operation,'findings':findings,**extras},indent=2))
        return 1 if status=='FAIL' else 0
    except (ValueError,OSError,UnicodeError,TypeError,KeyError) as exc:
        print(json.dumps({'status':'FAIL','error':str(exc)}));return 2
if __name__=='__main__':sys.exit(main())
