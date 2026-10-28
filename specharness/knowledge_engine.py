from pathlib import Path
from .state import ContractError,digest,load,locked,save,within

def remember(root:Path, key:str, source_path:str, finding:str, actor:str,tags=None,work_items=None)->dict:
    if not key or not finding or not actor:raise ContractError('Knowledge key, finding and author required')
    if any(not isinstance(value,str) or not value.strip() for value in list(tags or [])+list(work_items or [])):
        raise ContractError('Knowledge tags and work items must be nonempty strings')
    path=within(root,source_path)
    if not path.is_file():raise ContractError('Knowledge requires existing cited source')
    with locked(root):
        db=load(root)
        if any(target not in db['tasks'] for target in work_items or []):raise ContractError('Unknown knowledge work item')
        db.setdefault('knowledge',{})[key]={'finding':finding,'source':source_path,'source_sha256':digest(path.read_bytes()),'actor':actor,'status':'CURRENT','tags':sorted(set(tags or [])),'work_items':sorted(set(work_items or []))}
        save(root,db)
        return db['knowledge'][key]

def recall(root:Path,key:str)->dict:
    db=load(root);record=db.get('knowledge',{}).get(key)
    if record is None:raise ContractError('Unknown knowledge key')
    path=within(root,record['source']);fresh=path.is_file() and digest(path.read_bytes())==record['source_sha256']
    return {**record,'status':'CURRENT' if fresh else 'STALE'}
