from __future__ import annotations
from pathlib import Path
from .registry import SKILLS
from .state import ContractError, digest, load, within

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
    # Registered artifacts are authoritative context candidates; milestone ancestry
    # is intentionally optional for standalone feature work.
    registered=db.get('artifacts',{})
    required_registered={}
    for rid,record in registered.items():
        if rid==task or record.get('parent')==task:
            if record.get('status') in {'APPROVED','IN_REVIEW','DRAFT'}:
                required_registered[record['path']]=record
    explain=[]
    source_registry=dict(db.get('sources',{}))
    for rel,record in required_registered.items():
        if rel not in source_registry:
            source_registry[rel]={'trust':'authoritative_project','sha256':record.get('sha256'),'required_for':[task]}
    # Project foundation is available even when no product/milestone artifacts exist.
    # It is optional orientation, never an approved product specification.
    foundation_by_skill={
        'product-init': ('project-context.md','glossary.md','engineering-conventions.md'),
        'product-discover': ('project-context.md','glossary.md'),
        'product-define': ('project-context.md','glossary.md'),
        'architecture-design': ('project-context.md','glossary.md','code-design.md','engineering-conventions.md'),
        'architecture-decision': ('code-design.md','engineering-conventions.md'),
        'planning-roadmap': ('project-context.md','glossary.md'),
        'planning-milestone': ('project-context.md','glossary.md'),
        'engineering-specify': ('project-context.md','glossary.md','code-design.md'),
        'engineering-design': ('code-design.md','engineering-conventions.md','glossary.md'),
        'engineering-tests': ('engineering-conventions.md','glossary.md'),
        'development-tasks': ('code-design.md','engineering-conventions.md'),
        'development-implement': ('code-design.md','engineering-conventions.md','glossary.md'),
        'quality-verify': ('code-design.md','engineering-conventions.md'),
        'quality-release': ('project-context.md','engineering-conventions.md'),
        'system-knowledge': ('glossary.md','project-context.md'),
        'system-maintain': ('project-context.md','engineering-conventions.md'),
    }
    for name in foundation_by_skill[skill.removeprefix('devflow-')]:
        rel='docs/00-project/'+name
        if rel not in source_registry and within(root,rel).is_file():
            source_registry[rel]={'trust':'project_owned_starter','sha256':None,'required_for':[], 'tags':list(tags)}
    for rel,meta in source_registry.items():
        targets=set(meta.get('required_for',[]));required=task in targets or '*' in targets
        # Optional source ranking is only heuristic, never an authority decision.
        score=sum(2 for tag in tags if tag in rel.lower())+sum(1 for tag in tags if tag in meta.get('tags',[]))
        p=within(root,rel)
        if not p.is_file():
            if required:missing.append(rel)
            explain.append({'path':rel,'decision':'MISSING','reason':'required source unavailable' if required else 'optional source unavailable'})
            continue
        content=p.read_bytes()
        if required and digest(content)!=meta.get('sha256'):stale.append(rel)
        entry={'path':rel,'trust':meta['trust'],'required':required,'sha256':digest(content),'size_chars':len(content),'text':content.decode('utf-8','replace'),'score':score}
        (mandatory if required else optional).append(entry)
    mandatory.sort(key=lambda e:e['path']);optional.sort(key=lambda e:(-e['score'],e['path']))
    used=[];skipped=[];consumed=0
    for e in mandatory+optional:
        if consumed+e['size_chars']>budget_chars:
            if e['required']:missing.append(e['path']+' (budget)')
            else:skipped.append(e['path'])
            explain.append({'path':e['path'],'decision':'OMITTED','reason':'budget exceeded'})
            continue
        used.append(e);consumed+=e['size_chars']
        explain.append({'path':e['path'],'decision':'INCLUDED','reason':'required' if e['required'] else 'relevance-ranked optional','score':e['score']})
    return {'task':task,'skill':skill,'status':'CONTEXT_INCOMPLETE' if missing or stale else 'READY','budget_chars':budget_chars,'used_chars':consumed,'sources':used,'missing_required':missing,'stale_required':stale,'omitted_optional':skipped,'selection_explanations':explain,'policy':'required sources never silently truncated; external content remains untrusted'}
