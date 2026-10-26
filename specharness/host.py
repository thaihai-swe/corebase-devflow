"""Non-destructive host install planning; explicit host support matrix."""
from pathlib import Path
from .skill_installer import install
from .engine import ContractError
HOSTS={'codex':'.agents/skills','claude':'.claude/skills','cursor':'.cursor/skills'}
def plan(root:Path,host:str)->dict:
    if host not in HOSTS:raise ContractError('Unsupported host')
    return {'host':host,'destination':HOSTS[host],'status':'ADAPTER_PLAN_ONLY',
            'validated':False,'notes':'Host directory compatibility and invocation must be tested in a real host.'}
