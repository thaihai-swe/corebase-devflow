"""Deterministic invocation records. Skill execution remains the host's responsibility."""
from __future__ import annotations
from pathlib import Path
from datetime import datetime,timezone
from .registry import SKILLS
from .state import ContractError,load,locked,save

def begin(root:Path,skill:str,target:str,actor:str='developer')->dict:
 if skill.removeprefix('devflow-') not in SKILLS or not skill.startswith('devflow-'):
  raise ContractError('Unknown skill')
 with locked(root):
  db=load(root)
  if target not in db.get('tasks',{}) and target not in db.get('artifacts',{}):
   raise ContractError('Unknown work item / artifact')
  records=db.setdefault('skill_invocations',[])
  invocation='INV-'+str(len(records)+1).zfill(5)
  item={'id':invocation,'target':target,'skill':skill,'status':'STARTED','actor':actor,'started_at':datetime.now(timezone.utc).isoformat()}
  records.append(item);save(root,db)
 return item

def finish(root:Path,invocation:str,status:str,artifacts:list[str]|None=None,notes:str='')->dict:
 if status not in {'DRAFT','READY','BLOCKED','FAILED'}:raise ContractError('Unsupported invocation outcome')
 with locked(root):
  db=load(root);items=[r for r in db.get('skill_invocations',[]) if r['id']==invocation]
  if not items:raise ContractError('Unknown invocation')
  r=items[0]
  if r['status']!='STARTED':raise ContractError('Invocation already closed')
  for a in artifacts or []:
   if a not in db.get('artifacts',{}):raise ContractError('Unregistered output artifact: '+a)
  r.update(status=status,artifacts=artifacts or [],notes=notes,finished_at=datetime.now(timezone.utc).isoformat())
  save(root,db)
 return r
