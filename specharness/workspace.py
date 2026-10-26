"""Conservative project-aware scaffolding. Existing documents are always adopter-owned."""
from __future__ import annotations
from pathlib import Path
import hashlib
from .engine import within,ContractError,load,locked,save

FOLDERS=('docs/00-project','docs/00-project/providers','docs/01-product','docs/02-requirements/feature-specifications','docs/02-requirements/milestone-requirements','docs/03-architecture/decisions','docs/04-design/component-designs','docs/05-delivery/development-steps','artifacts','docs/06-quality/test-specifications','docs/06-quality/verification-reports','docs/07-release-operations','docs/08-visualizations','docs/00-project/memory')
SEEDS={
 'docs/README.md':'# Engineering Documentation\n\nArtifacts here are developer-owned. Draft scaffolds are NOT_STARTED and are not approved requirements.\n',
 'docs/00-project/memory/README.md':'# Project Memory\n\nDurable, source-linked learnings and architectural findings belong here. Do not store session caches or inferred approvals.\n',
 'docs/01-product/product-definition.md':'# Product Definition\n\nStatus: NOT_STARTED\n\n## Problem and Users\n\n## Goals and Non-goals\n\n## Scope\n\n## Open Questions\n',
}

FOUNDATION_NAMES=('project-context.md','glossary.md','code-design.md','engineering-conventions.md','tool-providers.md')

def foundation_templates()->dict:
    """Read project-owned defaults from distribution or installed runtime."""
    base=Path(__file__).resolve().parent.parent
    root=base/'workspace-assets'/'project-foundation'
    result={}
    for name in FOUNDATION_NAMES:
        file=root/name
        if not file.is_file():
            raise ContractError('Missing project foundation template: '+str(file))
        result['docs/00-project/'+name]=file.read_text(encoding='utf-8')
    return result

def agent_instructions()->str:
    """Use the repository's complete AGENTS.md, also bundled with installed runtime."""
    base=Path(__file__).resolve().parent.parent
    for candidate in (base/'workspace-assets'/'AGENTS.md',base/'AGENTS.md'):
        if candidate.is_file():
            return candidate.read_text(encoding='utf-8')
    raise ContractError('DevFlow AGENTS.md scaffold is missing from distribution')

def seeds()->dict:
    return {**SEEDS, **foundation_templates(), 'AGENTS.md':agent_instructions()}

def classify(root:Path)->str:
 if (root/'.devflow/project.json').is_file():return 'managed'
 meaningful=[p for p in root.iterdir() if p.name not in {'.git','.DS_Store','__MACOSX'}] if root.is_dir() else []
 return 'brownfield' if meaningful else 'greenfield'

def plan(root:Path)->dict:
 root=root.resolve();kind=classify(root)
 files=[]
 for rel,content in seeds().items():
  p=within(root,rel)
  files.append({'path':rel,'action':'preserve' if p.exists() else 'create','template_status':'NOT_STARTED' if rel.endswith('product-definition.md') else ('STARTER' if rel.startswith('docs/00-project/') else 'reference'),'sha256':hashlib.sha256(content.encode()).hexdigest()})
 folders=[{'path':rel,'action':'preserve' if within(root,rel).exists() else 'create'} for rel in FOLDERS]
 return {'classification':kind,'status':'PLANNED','files':files,'folders':folders,'engine_action':'preserve' if kind=='managed' else 'initialize','conflicts':[]}

def apply(root:Path)->dict:
 root=root.resolve();root.mkdir(parents=True,exist_ok=True)
 with locked(root):
  p=plan(root)
  for rel in FOLDERS: within(root,rel).mkdir(parents=True,exist_ok=True)
  for rel,content in seeds().items():
   f=within(root,rel);f.parent.mkdir(parents=True,exist_ok=True)
   try:
    with f.open('x',encoding='utf-8') as out:out.write(content)
   except FileExistsError:pass
  # lock is already held: avoid recursively calling @mutation init.
  if not (root/'.devflow/project.json').exists():
   from .engine import SKILLS
   save(root,{'schema':2,'tasks':{},'sources':{},'evidence':{},'links':[], 'skills':['devflow-'+s for s in SKILLS]})
  db=load(root)
  db.setdefault('workspace',{'classification':p['classification'],'scaffold_schema':2,'documents':{k:{'status':'NOT_STARTED','ownership':'developer'} for k in seeds()}})
  save(root,db)
 return {**p,'status':'APPLIED','validation':validate(root)}

def validate(root:Path)->dict:
 issues=[]
 for rel in FOLDERS:
  if not within(root,rel).is_dir():issues.append('Missing directory: '+rel)
 for rel in seeds():
  if not within(root,rel).is_file():issues.append('Missing document: '+rel)
 try: db=load(root)
 except (OSError,ValueError,ContractError) as e:issues.append('Invalid engine metadata: '+str(e));db={}
 if db and not isinstance(db.get('workspace'),dict):issues.append('Missing workspace metadata')
 return {'status':'PASS' if not issues else 'BLOCKED','issues':issues}
