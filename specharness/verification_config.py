"""Explicit project-local verification commands; not a sandbox or authenticated policy."""
from __future__ import annotations
from pathlib import Path
from .engine import ContractError,load,save,locked

def confirm(root:Path,name:str,argv:list[str],actor:str)->dict:
 if not name or not actor.strip() or not argv or any(not isinstance(x,str) or not x for x in argv):
  raise ContractError('Check name, actor, and argv required')
 with locked(root):
  db=load(root)
  db.setdefault('confirmed_checks',{})[name]={'argv':list(argv),'confirmed_by':actor,'trust':'local_self_declared'}
  save(root,db)
 return {'name':name,'status':'CONFIRMED_LOCAL','warning':'Self-declared actor; not host-authenticated or sandboxed'}

def inspect(root:Path)->dict:
 return {'checks':load(root).get('confirmed_checks',{}),'warning':'Only explicitly configured commands should run; local checks are not sandboxed'}

def required(root:Path,name:str,argv:list[str]):
 db=load(root)
 # Legacy projects with no managed-workspace marker retain existing behavior.
 if 'workspace' not in db:return
 check=db.get('confirmed_checks',{}).get(name)
 if not check or check['argv']!=list(argv):
  raise ContractError('Managed workspace requires exact project-confirmed command for check: '+name)
