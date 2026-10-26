from pathlib import Path
from .engine import load,save,locked,ContractError,digest,within

def remember(root:Path, key:str, source_path:str, finding:str, actor:str)->dict:
    if not key or not finding or not actor:raise ContractError('Knowledge key, finding and author required')
    path=within(root,source_path)
    if not path.is_file():raise ContractError('Knowledge requires existing cited source')
    with locked(root):
        db=load(root)
        db.setdefault('knowledge',{})[key]={'finding':finding,'source':source_path,'source_sha256':digest(path.read_bytes()),'actor':actor,'status':'CURRENT'}
        save(root,db)
        return db['knowledge'][key]

def recall(root:Path,key:str)->dict:
    db=load(root);record=db.get('knowledge',{}).get(key)
    if record is None:raise ContractError('Unknown knowledge key')
    path=within(root,record['source']);fresh=path.is_file() and digest(path.read_bytes())==record['source_sha256']
    return {**record,'status':'CURRENT' if fresh else 'STALE'}
