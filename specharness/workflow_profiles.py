"""Three non-exclusive development paths with risk-aware defaults."""
from .engine import ContractError
WORKFLOWS={
 'feature_first':('engineering-specify','engineering-design','engineering-tests','development-tasks','development-implement','quality-verify'),
 'milestone_driven':('product-define','architecture-design','planning-roadmap','planning-milestone','engineering-specify','engineering-design','engineering-tests','development-tasks','development-implement','quality-verify'),
 'codebase_change':('product-discover','engineering-specify','engineering-design','engineering-tests','development-tasks','development-implement','quality-verify'),
}
PROFILES={'lightweight','standard','comprehensive'}
def plan(workflow:str='feature_first',profile:str='standard',feature:str='FEAT-001')->dict:
 if workflow not in WORKFLOWS:raise ContractError('Unknown workflow')
 if profile not in PROFILES:raise ContractError('Unknown profile')
 sequence=list(WORKFLOWS[workflow]); optional=[]
 if profile=='lightweight':optional=['engineering-design','development-tasks']
 if profile=='comprehensive' and workflow=='feature_first':optional=['product-discover','architecture-design']
 return {'workflow':workflow,'profile':profile,'work_item':feature,'milestone_required':False if workflow!='milestone_driven' else True,'sequence':['devflow-'+x for x in sequence], 'risk_adaptive_optional_stages':['devflow-'+x for x in optional], 'verification_required':True,'note':'Planning only; approval and evidence gates remain independently enforced.'}
