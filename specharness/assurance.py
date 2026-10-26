"""Auditable engineering checks, scoped approvals and release-readiness reporting.

These are local governance controls, not an OS security boundary.
"""
from __future__ import annotations
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, re
from .engine import load, save, locked, within, digest, ContractError, gate

APPROVAL_ROLES={'owner','reviewer','security','release_manager'}

def approve(root:Path,target:str,stage:str,actor:str,role:str,rationale:str)->dict:
    if role not in APPROVAL_ROLES or not actor.strip() or not rationale.strip():
        raise ContractError('Approval requires known role, actor, and rationale')
    if stage not in {'spec','design','security','release'}:raise ContractError('Unsupported approval stage')
    with locked(root):
        db=load(root)
        if target not in db['tasks']:raise ContractError('Unknown work item')
        approval={'actor':actor,'role':role,'rationale':rationale,'stage':stage,
                  'recorded_at':datetime.now(timezone.utc).isoformat(),
                  'source_snapshot':{rel:meta['sha256'] for rel,meta in db['sources'].items() if target in meta['required_for'] or '*' in meta['required_for']}}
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
    return {'status':'PASS' if not problems else 'BLOCKED','tasks':task_results,'issues':problems}

def migration_scan(root:Path)->dict:
    """Non-mutating inventory for migration. Never claims automatic compatibility."""
    patterns=['.agents/skills','.agent/skills','skills','corebase-specharness','kit','.specharness']
    items=[]
    for rel in patterns:
        p=within(root,rel)
        if p.exists():items.append({'path':rel,'type':'directory' if p.is_dir() else 'file'})
    return {'status':'REVIEW_REQUIRED','detected':items,'note':'Inventory only. Back up and validate original installer semantics before migration.'}
