"""Project-local review prerequisites, no identity authentication claims."""
from pathlib import Path
from .state import ContractError,load,locked,save

def require_reviews(root:Path,target:str,stages:list[str]):
    if any(s not in {'spec','design','security','release'} for s in stages):raise ContractError('Unknown review stage')
    with locked(root):
        db=load(root)
        if target not in db['tasks']:raise ContractError('Unknown work item')
        if db['tasks'][target].get('acceptance_policy')=='strict_v1':stages=list(set(stages)|{'spec','design'})
        db['tasks'][target]['required_approvals']=sorted(set(stages))
        save(root,db)
    return {'target':target,'required_approvals':sorted(set(stages))}
