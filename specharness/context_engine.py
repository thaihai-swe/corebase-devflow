from __future__ import annotations
from pathlib import Path
from .engine import load,within,digest,ContractError,SKILLS
import re

SKILL_CONTEXT={
'product-init':('project','config'),'product-discover':('source','architecture','project'),
'product-define':('product','discovery','requirements'),'architecture-design':('architecture','product','decision'),
'planning-roadmap':('product','requirements','architecture'),'planning-milestone':('roadmap','requirements','architecture'),
'engineering-specify':('requirements','milestone','architecture'),'engineering-design':('requirements','architecture','decision','source'),
'engineering-tests':('requirements','design','source'),'development-tasks':('design','tests','requirements'),
'development-implement':('design','tasks','tests','source'),'quality-verify':('requirements','tests','evidence','source'),
'quality-release':('milestone','verification','operations'),'architecture-decision':('architecture','requirements'),
'system-knowledge':('project','decision'),'system-maintain':('config','skills')}

def assemble(root:Path,task:str,skill:str,budget_chars:int=20000)->dict:
    db=load(root)
    if task not in db['tasks']:raise ContractError('Unknown work item')
    if not skill.startswith('devflow-') or skill.removeprefix('devflow-') not in SKILLS:raise ContractError('Unknown skill')
    if budget_chars<1:raise ContractError('Positive budget required')
    tags=set(SKILL_CONTEXT[skill.removeprefix('devflow-')]); mandatory=[]; optional=[]; missing=[]; stale=[]
    for rel,meta in db.get('sources',{}).items():
        targets=set(meta.get('required_for',[]));required=task in targets or '*' in targets
        # Optional source ranking is only heuristic, never an authority decision.
        score=sum(2 for tag in tags if tag in rel.lower())+sum(1 for tag in tags if tag in meta.get('tags',[]))
        p=within(root,rel)
        if not p.is_file():
            if required:missing.append(rel)
            continue
        content=p.read_bytes()
        if required and digest(content)!=meta['sha256']:stale.append(rel)
        entry={'path':rel,'trust':meta['trust'],'required':required,'sha256':digest(content),'size_chars':len(content),'text':content.decode('utf-8','replace'),'score':score}
        (mandatory if required else optional).append(entry)
    mandatory.sort(key=lambda e:e['path']);optional.sort(key=lambda e:(-e['score'],e['path']))
    used=[];skipped=[];consumed=0
    for e in mandatory+optional:
        if consumed+e['size_chars']>budget_chars:
            if e['required']:missing.append(e['path']+' (budget)')
            else:skipped.append(e['path'])
            continue
        used.append(e);consumed+=e['size_chars']
    return {'task':task,'skill':skill,'status':'CONTEXT_INCOMPLETE' if missing or stale else 'READY','budget_chars':budget_chars,'used_chars':consumed,'sources':used,'missing_required':missing,'stale_required':stale,'omitted_optional':skipped,'policy':'required sources never silently truncated; external content remains untrusted'}
