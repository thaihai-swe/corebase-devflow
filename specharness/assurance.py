"""Auditable engineering checks, scoped approvals and release-readiness reporting.

These are local governance controls, not an OS security boundary.
"""
from __future__ import annotations
from pathlib import Path
from datetime import datetime, timezone
from .engine import gate
from .state import ContractError, digest, load, locked, save, within

APPROVAL_ROLES={'owner','reviewer','security','release_manager'}

def approve(root:Path,target:str,stage:str,actor:str,role:str,rationale:str,artifacts=None)->dict:
    if role not in APPROVAL_ROLES or not actor.strip() or not rationale.strip():
        raise ContractError('Approval requires known role, actor, and rationale')
    if stage not in {'spec','design','security','release'}:raise ContractError('Unsupported approval stage')
    with locked(root):
        db=load(root)
        if target not in db['tasks']:raise ContractError('Unknown work item')
        from .check_inputs import required_sources
        from .policy import strict, REVIEW_TYPES, artifacts_for
        sources=required_sources(root,db,target)
        if any(sha is None or db['sources'][rel]['sha256']!=sha for rel,sha in sources.items()):
            raise ContractError('Cannot review missing or stale sources')
        selected=list(artifacts or [])
        if strict(db['tasks'][target]) and stage in REVIEW_TYPES:
            expected=artifacts_for(db,target,REVIEW_TYPES[stage])
            if len(expected)!=1:raise ContractError('Review requires one '+REVIEW_TYPES[stage]+' artifact')
            if expected[0]['id'] not in selected:raise ContractError('Review must name its required artifact')
        snapshots={}
        for identifier in selected:
            record=db.get('artifacts',{}).get(identifier)
            if not record or record not in artifacts_for(db,target):raise ContractError('Review artifact belongs to another work item')
            if stage in REVIEW_TYPES and record['type']!=REVIEW_TYPES[stage]:raise ContractError('Artifact does not belong to this review stage')
            path=within(root,record['path'])
            if not path.is_file() or digest(path.read_bytes())!=record.get('sha256'):raise ContractError('Review artifact is missing or stale')
            if record.get('status') not in {'DRAFT','IN_REVIEW','APPROVED'}:raise ContractError('Artifact is not reviewable')
            snapshots[identifier]=record['sha256']
        approval={'actor':actor,'role':role,'rationale':rationale,'stage':stage,
                  'recorded_at':datetime.now(timezone.utc).isoformat(),
                  'source_snapshot':sources,'artifact_snapshot':snapshots}
        for identifier in snapshots:db['artifacts'][identifier]['status']='APPROVED'
        db.setdefault('approvals',{}).setdefault(target,{})[stage]=approval
        save(root,db)
    return {'target':target,'stage':stage,'status':'RECORDED','assurance':'self-declared actor; not authenticated'}

def audit(root:Path)->dict:
    db=load(root); problems=[]; task_results={}
    for target,task in sorted(db['tasks'].items()):
        decision=gate(root,target);task_results[target]=decision['status']
        if decision['status']!='PASS':problems.append({'target':target,'problems':decision['problems']})
        for stage,ap in db.get('approvals',{}).get(target,{}).items():
            for rel,sha in ap.get('source_snapshot',{}).items():
                p=within(root,rel)
                if not p.is_file() or digest(p.read_bytes())!=sha:
                    problems.append({'target':target,'problems':['Stale '+stage+' approval: '+rel]})
    from .coverage import report
    return {'status':'PASS' if not problems else 'BLOCKED','tasks':task_results,'issues':problems,
            'coverage':{target:report(root,target) for target in sorted(db['tasks'])}}

def migration_scan(root:Path)->dict:
    """Non-mutating inventory for migration. Never claims automatic compatibility."""
    patterns=['.agents/skills','.agent/skills','skills','corebase-devflow','kit','.devflow']
    items=[]
    for rel in patterns:
        p=within(root,rel)
        if p.exists():items.append({'path':rel,'type':'directory' if p.is_dir() else 'file'})
    return {'status':'REVIEW_REQUIRED','detected':items,'note':'Inventory only. Back up and validate original installer semantics before migration.'}
