"""Conservative project-aware scaffolding. Existing documents are always adopter-owned."""
from __future__ import annotations
from pathlib import Path
import json,os,tempfile,hashlib
from .engine import within,ContractError,init,load,locked,save

FOLDERS=('docs/01-product','docs/02-requirements/feature-specifications','docs/02-requirements/milestone-requirements','docs/03-architecture/decisions','docs/04-design/component-designs','docs/05-delivery/development-steps','docs/05-delivery/backlog','docs/06-quality/test-specifications','docs/06-quality/verification-reports','docs/07-release-operations','docs/08-visualizations')
SEEDS={
 'docs/README.md':'# Engineering Documentation\n\nArtifacts here are developer-owned. Draft scaffolds are NOT_STARTED and are not approved requirements.\n',
 'docs/DOCUMENTATION_MANIFEST.md':'# Documentation Manifest\n\nCanonical areas: 01-product, 02-requirements, 03-architecture, 04-design, 05-delivery, 06-quality, 07-release-operations, 08-visualizations.\n\nScaffold documents are NOT_STARTED; assign ownership and approval only during real engineering work.\n',
 'docs/01-product/product-definition.md':'# Product Definition\n\nStatus: NOT_STARTED\n\n## Problem and Users\n\n## Goals and Non-goals\n\n## Scope\n\n## Open Questions\n',
 'AGENTS.md':'# AI Engineering Instructions\n\nFollow the project-approved source documents and CoreBase DevFlow skills. Do not invent approvals, verification results, or product decisions. Milestones are optional; relevant security and evidence checks are not.\n',
}

def classify(root:Path)->str:
 if (root/'.specharness/project.json').is_file():return 'managed'
 meaningful=[p for p in root.iterdir() if p.name not in {'.git','.DS_Store','__MACOSX'}] if root.is_dir() else []
 return 'brownfield' if meaningful else 'greenfield'

def plan(root:Path)->dict:
 root=root.resolve();kind=classify(root)
 files=[]
 for rel,content in SEEDS.items():
  p=within(root,rel)
  files.append({'path':rel,'action':'preserve' if p.exists() else 'create','template_status':'NOT_STARTED' if rel.endswith('product-definition.md') else 'reference','sha256':hashlib.sha256(content.encode()).hexdigest()})
 folders=[{'path':rel,'action':'preserve' if within(root,rel).exists() else 'create'} for rel in FOLDERS]
 return {'classification':kind,'status':'PLANNED','files':files,'folders':folders,'engine_action':'preserve' if kind=='managed' else 'initialize','conflicts':[]}

def apply(root:Path)->dict:
 root=root.resolve();root.mkdir(parents=True,exist_ok=True)
 with locked(root):
  p=plan(root)
  for rel in FOLDERS: within(root,rel).mkdir(parents=True,exist_ok=True)
  for rel,content in SEEDS.items():
   f=within(root,rel);f.parent.mkdir(parents=True,exist_ok=True)
   try:
    with f.open('x',encoding='utf-8') as out:out.write(content)
   except FileExistsError:pass
  # lock is already held: avoid recursively calling @mutation init.
  if not (root/'.specharness/project.json').exists():
   from .engine import SKILLS
   save(root,{'schema':2,'tasks':{},'sources':{},'evidence':{},'links':[], 'skills':['devflow-'+s for s in SKILLS]})
  db=load(root)
  db.setdefault('workspace',{'classification':p['classification'],'scaffold_schema':1,'documents':{k:{'status':'NOT_STARTED','ownership':'developer'} for k in SEEDS}})
  save(root,db)
 return {**p,'status':'APPLIED','validation':validate(root)}

def validate(root:Path)->dict:
 issues=[]
 for rel in FOLDERS:
  if not within(root,rel).is_dir():issues.append('Missing directory: '+rel)
 for rel in SEEDS:
  if not within(root,rel).is_file():issues.append('Missing document: '+rel)
 try: db=load(root)
 except (OSError,ValueError,ContractError) as e:issues.append('Invalid engine metadata: '+str(e));db={}
 if db and not isinstance(db.get('workspace'),dict):issues.append('Missing workspace metadata')
 return {'status':'PASS' if not issues else 'BLOCKED','issues':issues}
