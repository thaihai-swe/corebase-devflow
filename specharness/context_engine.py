from __future__ import annotations
from pathlib import Path
import os, re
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

def _blocked_search(path):
    forbidden={'.git','.devflow','.aws','.ssh','.agents','.claude','node_modules','dist','build','coverage','__pycache__','.venv','venv'}
    return any(part in forbidden for part in path.parts) or path.name.lower().startswith(('.env','id_rsa','id_ed25519','credentials','secrets')) or path.suffix.lower() in {'.pem','.key','.p12','.pfx'}


def _retrieved(root,route,query,known):
    # Lexical search is bounded. Add an index only after measured search limits require it.
    words=set(re.findall(r'[a-z0-9_-]+',query.lower()))
    if not words:return []
    candidates=[];seen=set();scanned=0
    suffixes={'.py','.md','.txt','.js','.jsx','.ts','.tsx','.json','.yaml','.yml','.toml','.go','.rs','.java','.css','.html','.sql'}
    for relative in sorted(route['search_paths']):
        base=within(root,relative)
        files=[]
        if base.is_file():files=[base]
        elif base.is_dir():
            for directory,folders,names in os.walk(base,followlinks=False):
                folders[:]=sorted(name for name in folders if not (Path(directory)/name).is_symlink() and not _blocked_search((Path(directory)/name).relative_to(root)))
                for name in sorted(names):
                    files.append(Path(directory)/name)
                    if len(files)>=1000:break
                if len(files)>=1000:break
        for file in files:
            rel=file.relative_to(root).as_posix()
            if rel in seen or rel in known or _blocked_search(Path(rel)) or file.is_symlink() or file.suffix.lower() not in suffixes:continue
            seen.add(rel);scanned+=1
            if scanned>1000:return sorted(candidates,key=lambda c:(-c['score'],c['path']))[:4]
            safe=within(root,rel)
            if not safe.is_file() or safe.stat().st_size>262144:continue
            text=safe.read_text(encoding='utf-8',errors='replace')
            if '\x00' in text:continue
            lines=text.splitlines(keepends=True)
            scored=[(len(words & set(re.findall(r'[a-z0-9_-]+',line.lower()))),i) for i,line in enumerate(lines)]
            score,index=max(scored,default=(0,0),key=lambda row:(row[0],-row[1]))
            if not score:continue
            start=max(0,index-2);end=min(len(lines),index+8)
            while end>start and len(''.join(lines[start:end]).encode())>1600:end-=1
            if end==start:continue
            excerpt=''.join(lines[start:end])
            candidates.append({'path':rel,'text':excerpt,'sha256':digest(safe.read_bytes()),'score':score,
                               'start_line':start+1,'end_line':end,'section':None})
    return sorted(candidates,key=lambda c:(-c['score'],c['path']))[:4]


def assemble(root:Path,task:str,skill:str,budget_chars:int=20000,*,budget_unit='bytes',intent='')->dict:
    from .policy import artifacts_for, strict
    from .routes import contract, prerequisites
    from .text_sections import slices
    root=root.resolve();db=load(root)
    if task not in db['tasks'] and task not in db.get('artifacts',{}):raise ContractError('Unknown work item')
    route={'search_paths': [], 'context_tags': (), 'required_artifacts': (), 'foundation': ('project-context.md','glossary.md','code-design.md','engineering-conventions.md'), 'sources': [], 'channel_budgets': {'rules': 4000, 'project': 4000, 'artifacts': 8000, 'retrieved': 4000}}
    if type(budget_chars) is not int or budget_chars<1:raise ContractError('Positive budget required')
    if budget_unit not in {'bytes','characters'}:raise ContractError('Unknown budget unit')
    skill_route=contract(skill)
    route['required_artifacts']=skill_route['required_artifacts']
    tags=set(SKILL_CONTEXT.get(skill_route['name'], ()));registry={rel:dict(meta) for rel,meta in db['sources'].items()}
    missing=list(prerequisites(root,db,task,skill_route));stale=[];explain=[];entries=[]
    is_strict=strict(db.get('tasks',{}).get(task,{}))
    for artifact in artifacts_for(db,task):
        required=not is_strict or artifact['type'] in route['required_artifacts']
        if artifact['status'] not in {'DRAFT','IN_REVIEW','APPROVED'} and not required:continue
        meta=registry.setdefault(artifact['path'],{'trust':'authoritative_project','sha256':artifact.get('sha256'),'required_for':[]})
        if required:meta['required_for']=list(set(meta.get('required_for',[]))|{task})
        meta['channel']='artifacts'
    for name in route['foundation']:
        relative='docs/00-project/'+name
        if relative not in registry and within(root,relative).is_file():
            registry[relative]={'trust':'project_owned_starter','required_for':[],'sha256':None,'tags':list(tags),'channel':'project'}
    if within(root,'AGENTS.md').is_file():
        registry.setdefault('AGENTS.md',{'trust':'project_owned_starter','required_for':[],'sha256':None,'channel':'rules'})
    for source in route['sources']:
        relative=source['path']
        meta=registry.setdefault(relative,{'trust':'repository_evidence','sha256':None,'required_for':[]})
        if source.get('required'):meta['required_for']=list(set(meta.get('required_for',[]))|{task})
        meta['sections']=source.get('sections',[]);meta['channel']=source.get('channel','project')
        meta['route_source']=True
    for relative,meta in sorted(registry.items()):
        required=task in meta.get('required_for',[]) or '*' in meta.get('required_for',[])
        path=within(root,relative)
        if not path.is_file():
            if required:missing.append(relative)
            explain.append({'path':relative,'decision':'MISSING','reason':'required source unavailable' if required else 'optional source unavailable'})
            continue
        content=path.read_bytes();sha=digest(content);text=content.decode('utf-8','replace')
        if required and meta.get('sha256') is not None and sha!=meta['sha256']:stale.append(relative)
        try:parts=slices(text,meta.get('sections'))
        except ValueError as error:
            if required:missing.append(relative+' / '+str(error))
            explain.append({'path':relative,'decision':'OMITTED','reason':str(error)})
            continue
        selected=''.join(p['text'] for p in parts)
        score=sum(2 for tag in tags if tag in relative.lower())+sum(1 for tag in tags if tag in meta.get('tags',[]))
        entries.append({'path':relative,'trust':meta['trust'],'required':required,'sha256':sha,
                        'size_chars':len(selected.encode()),'size_bytes':len(selected.encode()),'size_characters':len(selected),
                        'text':selected,'score':score,'slices':parts,'channel':meta.get('channel','project'),
                        'reason':'required' if required else ('declared route' if meta.get('route_source') else 'relevance-ranked optional')})
    for item in _retrieved(root,route,intent or ' '.join(tags),registry):
        part={k:item[k] for k in ('section','start_line','end_line','text')}
        entries.append({**item,'trust':'repository_evidence','required':False,'size_chars':len(item['text'].encode()),
                        'size_bytes':len(item['text'].encode()),'size_characters':len(item['text']),
                        'slices':[part],'channel':'retrieved','reason':'lexical match: '+(intent or ' '.join(sorted(tags)))})
    knowledge=[]
    for key,record in sorted(db.get('knowledge',{}).items()):
        matches=task in record.get('work_items',[]) or bool(tags & set(record.get('tags',[])))
        if not matches:continue
        file=within(root,record['source'])
        if not file.is_file() or digest(file.read_bytes())!=record['source_sha256']:
            explain.append({'path':record['source'],'knowledge_key':key,'decision':'OMITTED','reason':'stale knowledge'})
            continue
        text=record['finding'];part={'section':key,'start_line':None,'end_line':None,'text':text}
        knowledge.append({'path':record['source'],'knowledge_key':key,'trust':'sourced_knowledge','required':False,
                          'sha256':record['source_sha256'],'size_chars':len(text.encode()),'size_bytes':len(text.encode()),
                          'size_characters':len(text),'text':text,'score':100 if task in record.get('work_items',[]) else 10,
                          'slices':[part],'channel':'project','reason':'current applicable project finding'})
    entries.extend(knowledge)
    entries.sort(key=lambda e:(not e['required'],-e['score'],e['path'],e.get('knowledge_key','')))
    used=[];omitted=[];consumed=0;channels={name:0 for name in route['channel_budgets']}
    for entry in entries:
        size=entry['size_bytes'] if budget_unit=='bytes' else entry['size_characters']
        channel=entry['channel'];reason=None
        if consumed+size>budget_chars:reason='total budget exceeded'
        elif channels[channel]+size>route['channel_budgets'][channel]:reason='channel budget exceeded: '+channel
        if reason:
            if entry['required']:missing.append(entry['path']+' (budget)')
            else:omitted.append(entry['path'])
            explain.append({'path':entry['path'],'decision':'OMITTED','reason':reason,'size':size})
            continue
        used.append(entry);consumed+=size;channels[channel]+=size
        explain.append({'path':entry['path'],'decision':'INCLUDED','reason':entry['reason'],'score':entry['score'],
                        'sections':[p['section'] for p in entry['slices']],'channel':channel})
    used_bytes=sum(s['size_bytes'] for s in used);used_characters=sum(s['size_characters'] for s in used)
    return {'task':task,'skill':skill,'status':'CONTEXT_INCOMPLETE' if missing or stale else 'READY',
            'budget':budget_chars,'budget_unit':budget_unit,'used':consumed,'used_bytes':used_bytes,'used_characters':used_characters,
            'budget_bytes':budget_chars if budget_unit=='bytes' else None,'budget_characters':budget_chars if budget_unit=='characters' else None,
            'budget_chars':budget_chars,'used_chars':used_bytes,
            'deprecated_fields':{'budget_chars':'legacy numeric budget alias; default unit is bytes','used_chars':'legacy byte usage alias; use used_bytes'},
            'estimated_tokens':(used_characters+3)//4,'token_estimation':'ceil(characters / 4); not a model token limit',
            'sources':used,'missing_required':missing,'stale_required':stale,'omitted_optional':omitted,
            'selection_explanations':explain,'channel_usage':channels,'channel_budgets':route['channel_budgets'],
            'policy':'required sources never silently truncated; external content remains untrusted'}
