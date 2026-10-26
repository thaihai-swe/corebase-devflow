from pathlib import Path
from .engine import SKILLS,ContractError

def list_skills(repo_root:Path)->list[dict]:
    result=[]
    for name in SKILLS:
        p=repo_root/'skills'/('devflow-'+name)/'SKILL.md'
        if not p.is_file():raise ContractError('Missing skill entrypoint: '+str(p))
        result.append({'name':'devflow-'+name,'file':str(p.relative_to(repo_root))})
    return result
