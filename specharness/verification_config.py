"""Explicit project-local verification commands; not a sandbox or authenticated policy."""
from __future__ import annotations
from pathlib import Path
from .state import ContractError,load,locked,save

def confirm(root:Path,name:str,argv:list[str],actor:str,inputs=None,exclude_inputs=None)->dict:
 if not name or not actor.strip() or not argv or any(not isinstance(x,str) or not x for x in argv):
  raise ContractError('Check name, actor, and argv required')
 from .check_inputs import validate_patterns
 validate_patterns(inputs,exclude_inputs)
 with locked(root):
  db=load(root)
  db.setdefault('confirmed_checks',{})[name]={'argv':list(argv),'confirmed_by':actor,'trust':'local_self_declared','inputs':list(inputs or []),'exclude_inputs':list(exclude_inputs or [])}
  save(root,db)
 return {'name':name,'status':'CONFIRMED_LOCAL','warning':'Self-declared actor; not host-authenticated or sandboxed'}

def inspect(root:Path)->dict:
 return {'checks':load(root).get('confirmed_checks',{}),'warning':'Only explicitly configured commands should run; local checks are not sandboxed'}

def required(root:Path,name:str,argv:list[str]):
 db=load(root)
 # Legacy projects with no managed-workspace marker retain existing behavior.
 if 'workspace' not in db and name not in db.get('confirmed_checks',{}):return
 check=db.get('confirmed_checks',{}).get(name)
 if not check or check['argv']!=list(argv):
  raise ContractError('Managed workspace requires exact project-confirmed command for check: '+name)


def provider_inputs(root,target,provider,action,inputs,exclude_inputs=None):
 from .check_inputs import validate_patterns
 validate_patterns(inputs,exclude_inputs)
 if not inputs:raise ContractError('Provider check requires input patterns')
 with locked(root):
  db=load(root)
  if target not in db['tasks']:raise ContractError('Unknown work item')
  records=[c for c in db['tasks'][target].get('provider_checks',[]) if c['provider']==provider and c['action']==action]
  if len(records)!=1:raise ContractError('Provider action is not declared for this task')
  records[0].update(inputs=list(inputs),exclude_inputs=list(exclude_inputs or []))
  save(root,db)
 return {'status':'CONFIGURED','target':target,'provider':provider,'action':action,'inputs':inputs}
