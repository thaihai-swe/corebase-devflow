"""Small read-only developer workflow helpers; no execution or approval."""
from pathlib import Path
from validate_artifacts import check
from common import resolve_feature_workspace
from context_sources import read_source
from living_specs import preview

PROFILES = {
    'quick': ['devflow-engineering-specify', 'devflow-development-implement', 'devflow-quality-verify'],
    'standard': ['devflow-engineering-specify', 'devflow-engineering-design', 'devflow-engineering-tests', 'devflow-development-tasks', 'devflow-development-implement', 'devflow-quality-verify'],
    'high-risk': ['devflow-engineering-specify', 'devflow-engineering-design', 'devflow-engineering-tests', 'devflow-development-tasks', 'devflow-development-implement', 'devflow-quality-verify'],
    'full': ['devflow-product-init', 'devflow-product-discover', 'devflow-product-define', 'devflow-architecture-design', 'devflow-planning-roadmap', 'devflow-engineering-specify', 'devflow-engineering-design', 'devflow-engineering-tests', 'devflow-development-tasks', 'devflow-development-implement', 'devflow-quality-verify', 'devflow-quality-release'],
}


def route(profile, risk_flags=()):
    if profile not in PROFILES: raise ValueError('Unknown workflow profile')
    risks = sorted(set(risk_flags))
    selected = 'high-risk' if risks and profile != 'full' else profile
    return {'schema': 'devflow-workflow-route-v1', 'requested': profile, 'recommended': selected,
            'skills': PROFILES[selected], 'risk_flags': risks,
            'guardrails': ['Every skill requires explicit invocation', 'Resolve required and conditional inputs',
                           'Quick omissions require existing decision sources and explicit applicability',
                           'High-risk work requires independent security/engineering review and owner authorization',
                           'Record actual evidence and unresolved blockers; no automatic approvals'],
            'risk_assessment': 'DECLARED_FLAGS_ONLY', 'next_skill_auto_invoked': False}


def delta_review(project, work_id, expected_target=None):
    root = Path(project).resolve()
    work = resolve_feature_workspace(root, work_id)
    text, _ = read_source(root, (work / 'requirements.md').relative_to(root).as_posix())
    return preview(root, work_id, text, expected_target)


def convergence(project, work_id):
    from engineering_assurance import consistency
    root = Path(project).resolve()
    findings = check(root, work_id)
    try:
        additional, _ = consistency(root, work_id)
    except (ValueError, OSError, TypeError) as exc:
        additional = [{'level':'ERROR','code':'CONSISTENCY_UNAVAILABLE','path':'artifacts/','detail':str(exc)}]
    try:
        delta = delta_review(root, work_id)
    except (ValueError, OSError, TypeError) as exc:
        delta = {'status':'REVIEW_REQUIRED','reason':str(exc)}
    # Convergence must not claim review completion merely because files exist.
    return {'schema': 'devflow-convergence-v1', 'work_id': work_id,
            'status': 'REVIEW_REQUIRED' if any(f['level'] in ('ERROR','WARNING') for f in findings+additional) or delta['status'] not in ('NOT_DECLARED', 'PREVIEW_ONLY', 'MATCHES_PREVIEW_AS_CHECKED') else 'STRUCTURALLY_CHECKED',
            'artifact_findings': findings, 'consistency_findings': additional,
            'requirement_delta_status': delta['status'], 'requirement_delta_reason': delta.get('reason'), 'verification': {'specification':'NOT_EVALUATED','engineering':'NOT_EVALUATED','execution_evidence':'NOT_EVALUATED'},
            'approval':'NOT_EVALUATED','state_mutated':False,'tests_executed':False}
