from pathlib import Path
from .state import ContractError

SKILLS = ('product-init', 'product-discover', 'product-define', 'architecture-design', 'planning-roadmap', 'planning-milestone', 'engineering-specify', 'engineering-design', 'engineering-tests', 'development-tasks', 'development-implement', 'quality-verify', 'quality-release', 'architecture-decision', 'system-knowledge', 'system-maintain')

def list_skills(repo_root:Path)->list[dict]:
    result=[]
    for name in SKILLS:
        p=repo_root/'skills'/('devflow-'+name)/'SKILL.md'
        if not p.is_file():raise ContractError('Missing skill entrypoint: '+str(p))
        result.append({'name':'devflow-'+name,'file':str(p.relative_to(repo_root))})
    return result
