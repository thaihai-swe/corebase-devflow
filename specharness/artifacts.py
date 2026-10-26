"""Canonical artifact registration and safe, developer-owned artifact writes."""
from __future__ import annotations
from pathlib import Path
import re
from .engine import within,ContractError,load,save,locked,digest

TYPES={
 'product_definition':('docs/01-product/product-definition.md','devflow-product-define'),
 'software_requirements':('docs/02-requirements/software-requirements.md','devflow-product-define'),
 'system_architecture':('docs/03-architecture/architecture-overview.md','devflow-architecture-design'),
 'roadmap':('docs/05-delivery/roadmap.md','devflow-planning-roadmap'),
 'feature_specification':('artifacts/{id}/feature-specification.md','devflow-engineering-specify'),
 'technical_design':('artifacts/{id}/technical-design.md','devflow-engineering-design'),
 'test_specification':('artifacts/{id}/test-specification.md','devflow-engineering-tests'),
 'implementation_tasks':('artifacts/{id}/implementation-tasks.md','devflow-development-tasks'),
 'implementation_record':('artifacts/{id}/implementation-record.md','devflow-development-implement'),
 'test_evidence_index':('artifacts/{id}/evidence/README.md','devflow-quality-verify'),
 'project_memory':('docs/00-project/memory/{id}.md','devflow-system-knowledge'),
 'verification_report':('artifacts/{id}/verification-report.md','devflow-quality-verify'),
 'development_step':('docs/05-delivery/development-steps/{id}.md','devflow-planning-milestone'),
 'architecture_decision':('docs/03-architecture/decisions/{id}.md','devflow-architecture-decision'),
}
STATUSES={'NOT_STARTED','DRAFT','IN_REVIEW','APPROVED','STALE','SUPERSEDED'}

def resolve(kind:str,identifier:str='')->dict:
 if kind not in TYPES:raise ContractError('Unknown artifact type')
 pattern,owner=TYPES[kind]
 if '{id}' in pattern:
  if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{1,79}',identifier):raise ContractError('Invalid artifact identifier')
  pattern=pattern.replace('{id}',identifier)
 return {'type':kind,'id':identifier or kind,'path':pattern,'owner':owner}

def register(root:Path,kind:str,identifier:str='',parent:str='',status:str='NOT_STARTED',path:str='')->dict:
 if status not in STATUSES:raise ContractError('Unknown artifact status')
 record=resolve(kind,identifier)
 if path:
  within(root,path)
  record['path']=path
 if kind=='development_step':
  if not parent or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{1,79}',parent):
   raise ContractError('Development step requires a safe milestone name via --parent')
  record['path']=f'docs/05-delivery/development-steps/{parent}/{identifier}.md'
 with locked(root):
  db=load(root);records=db.setdefault('artifacts',{})
  if record['id'] in records:raise ContractError('Artifact ID already registered')
  if any(r['path']==record['path'] for r in records.values()):raise ContractError('Canonical path already owned')
  record.update(status=status,parent=parent or None,sha256=digest(within(root,record['path']).read_bytes()) if within(root,record['path']).is_file() else None)
  records[record['id']]=record;save(root,db)
 return record

def inspect(root:Path,identifier:str)->dict:
 db=load(root);r=db.get('artifacts',{}).get(identifier)
 if r is None:raise ContractError('Unknown artifact')
 f=within(root,r['path']);sha=digest(f.read_bytes()) if f.is_file() else None
 return {**r,'current_sha256':sha,'fresh':r.get('sha256')==sha and sha is not None}

def update_status(root:Path,identifier:str,status:str)->dict:
 if status not in STATUSES:raise ContractError('Unknown artifact status')
 with locked(root):
  db=load(root);r=db.get('artifacts',{}).get(identifier)
  if r is None:raise ContractError('Unknown artifact')
  f=within(root,r['path'])
  if status in {'APPROVED','IN_REVIEW'} and not f.is_file():raise ContractError('Document not created')
  if status=='APPROVED':raise ContractError('Cannot self-approve via artifact registry; use authorized review workflow')
  r['status']=status;r['sha256']=digest(f.read_bytes()) if f.is_file() else None
  save(root,db)
 return r
