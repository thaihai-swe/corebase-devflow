"""Deterministic context delta with stable source fingerprints and explicit removals."""
from __future__ import annotations
from pathlib import Path
from .context_engine import assemble
from .engine import locked,load,save,ContractError

def compile_delta(root:Path,task:str,skill:str,budget_chars:int=20000,persist:bool=True,session_id:str='default',acknowledged:bool=True)->dict:
    context=assemble(root,task,skill,budget_chars)
    if context['status']!='READY':return {**context,'delta_status':'BLOCKED','changed':[],'removed':[]}
    if not session_id or len(session_id)>128 or '/' in session_id:raise ContractError('Invalid session ID')
    key=session_id+'::'+task+'::'+skill
    with locked(root):
        db=load(root)
        previous=db.setdefault('sessions',{}).get(key,{})
        current={s['path']:s['sha256'] for s in context['sources']}
        changed=[s for s in context['sources'] if previous.get(s['path'])!=s['sha256']]
        removed=sorted(set(previous)-set(current))
        if persist and acknowledged:
            db['sessions'][key]=current
            save(root,db)
    return {**context,'delta_status':'CHANGED' if changed or removed else 'UNCHANGED',
            'changed':changed,'removed':removed,'previous_source_count':len(previous),'session_id':session_id,'acknowledged':acknowledged,'persisted':bool(persist and acknowledged)}
