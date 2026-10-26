from __future__ import annotations
"""Local diagnostic scan; never claims host adapter or security attestation."""
from pathlib import Path
from .engine import load,within,SKILLS
from .artifacts import TYPES
from .workspace import validate

def doctor(root:Path,kit:Path|None=None)->dict:
 issues=[];warnings=[]
 try:db=load(root)
 except Exception as e:return {'status':'BLOCKED','issues':[str(e)],'warnings':[]}
 for identifier,record in db.get('artifacts',{}).items():
  try:
   p=within(root,record['path'])
   if not p.is_file():warnings.append('Artifact has no file: '+identifier)
  except Exception as e:issues.append('Artifact invalid: '+identifier+': '+str(e))
 if kit:
  for skill in SKILLS:
   f=kit/'skills'/('devflow-'+skill)/'SKILL.md'
   if not f.is_file():issues.append('Missing skill: '+skill)
 workspace=validate(root) if db.get('workspace') else {'status':'NOT_CONFIGURED'}
 if workspace['status']=='BLOCKED':issues.extend(workspace['issues'])
 return {'status':'PASS' if not issues else 'BLOCKED','issues':issues,'warnings':warnings,'workspace':workspace,'skills_expected':len(SKILLS),'registered_artifacts':len(db.get('artifacts',{}))}
