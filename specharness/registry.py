from pathlib import Path
from .engine import SKILLS,ContractError

def list_skills(repo_root:Path)->list[dict]:
    result=[]
    for name in SKILLS:
        p=repo_root/'skills'/('specharness-'+name)/'SKILL.md'
        if not p.is_file():raise ContractError('Missing skill entrypoint: '+str(p))
        result.append({'name':'specharness-'+name,'file':str(p.relative_to(repo_root))})
    return result

def install_skills(repo_root:Path, project_root:Path, destination:str='.agents/skills')->dict:
    # Pure skill file copy: host-specific activation remains adapter responsibility.
    from .engine import within
    import shutil
    target=within(project_root,destination)
    target.mkdir(parents=True,exist_ok=True)
    result=[]
    for info in list_skills(repo_root):
        name=info['name'];dest=target/name
        if dest.exists():raise ContractError('Destination exists, refusing overwrite: '+str(dest))
        shutil.copytree(repo_root/'skills'/name,dest)
        result.append(str(dest.relative_to(project_root)))
    return {'installed':result,'note':'Host skill discovery must be validated separately'}
