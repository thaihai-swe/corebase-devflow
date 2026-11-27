"""Cost-aware workflow profile routing (10.7)."""
from __future__ import annotations

PROFILES = {
    'quick': {
        'skills': ['devflow-engineering-specify', 'devflow-development-implement', 'devflow-quality-verify'],
        'estimated_artifact_count': 2,
        'recommended_scope': 'Localized change (<3 files), clear cause, no security/data/public-contract risk',
    },
    'standard': {
        'skills': ['devflow-engineering-specify', 'devflow-engineering-design', 'devflow-engineering-tests',
                   'devflow-development-tasks', 'devflow-development-implement', 'devflow-quality-verify'],
        'estimated_artifact_count': 5,
        'recommended_scope': 'Cross-module feature or behavior change requiring design, test plan, and structured tasks',
    },
    'high-risk': {
        'skills': ['devflow-engineering-specify', 'devflow-engineering-design', 'devflow-engineering-tests',
                   'devflow-development-tasks', 'devflow-development-implement', 'devflow-quality-verify'],
        'estimated_artifact_count': 5,
        'recommended_scope': 'Security, auth, sensitive data, migrations, public contracts, or production operations',
    },
    'full': {
        'skills': ['devflow-product-init', 'devflow-product-discover', 'devflow-product-define',
                   'devflow-architecture-design', 'devflow-planning-roadmap', 'devflow-engineering-specify',
                   'devflow-engineering-design', 'devflow-engineering-tests', 'devflow-development-tasks',
                   'devflow-development-implement', 'devflow-quality-verify', 'devflow-quality-release'],
        'estimated_artifact_count': 10,
        'recommended_scope': 'Greenfield product or major multi-milestone platform initiative',
    },
}


def route(profile: str, risk_flags=()) -> dict:
    if profile not in PROFILES:
        raise ValueError('Unknown workflow profile')
    risks = sorted(set(risk_flags))
    selected = 'high-risk' if risks and profile != 'full' else profile
    meta = PROFILES[selected]
    return {
        'schema': 'devflow-workflow-route-v2',
        'requested': profile,
        'recommended': selected,
        'skills': list(meta['skills']),
        'expected_manual_invocations': len(meta['skills']),
        'estimated_artifact_count': meta['estimated_artifact_count'],
        'recommended_scope': meta['recommended_scope'],
        'risk_flags': risks,
        'guardrails': [
            'Every skill requires explicit invocation',
            'Resolve required and conditional inputs',
            'Quick omissions require existing decision sources and explicit applicability',
            'High-risk work requires independent security/engineering review and owner authorization',
            'Record actual evidence and unresolved blockers; no automatic approvals',
        ],
        'risk_assessment': 'DECLARED_FLAGS_ONLY',
        'next_skill_auto_invoked': False,
    }


_INTENT_RULES = (
    ('devflow-system-maintain', 'quick', ('devflow', 'manifest drift', 'doctor', 'skill contract', 'kit bug', 'installer')),
    ('devflow-product-init', 'quick', ('onboard', 'initialize', 'init repo', 'project profile', 'inventory repo')),
    ('devflow-architecture-decision', 'high-risk', ('adr', 'tradeoff', 'choose between', 'vs ', 'architecture decision', 'migrate database')),
    ('devflow-architecture-design', 'full', ('system architecture', 'microservices', 'trust zone', 'component boundary', 'architecture overview')),
    ('devflow-product-discover', 'quick', ('discover', 'investigate', 'explore codebase', 'understand how', 'spike', 'prototype')),
    ('devflow-product-define', 'full', ('prd', 'product definition', 'software requirements', 'srs', 'product scope')),
    ('devflow-planning-roadmap', 'full', ('roadmap', 'quarter plan', 'sequence milestones')),
    ('devflow-planning-milestone', 'standard', ('milestone', 'm1', 'm2', 'allocate work')),
    ('devflow-quality-release', 'high-risk', ('release readiness', 'ship', 'go/no-go', 'deploy readiness', 'close milestone')),
    ('devflow-quality-verify', 'quick', ('verify', 'review implementation', 'audit pr', 'check acceptance', 'independent review')),
    ('devflow-development-implement', 'quick', ('implement task', 'code task', 'execute task', 't001', 't002')),
    ('devflow-development-tasks', 'standard', ('break down', 'decompose', 'task plan', 'tickets', 'tracer bullet')),
    ('devflow-engineering-tests', 'standard', ('test spec', 'test plan', 'test cases', 'test scenarios', 'regression test')),
    ('devflow-engineering-design', 'standard', ('technical design', 'api design', 'interface design', 'schema design', 'design doc')),
    ('devflow-system-knowledge', 'quick', ('glossary', 'convention', 'memory note', 'document standard', 'knowledge')),
    ('devflow-engineering-specify', 'quick', ('bug', 'fix', 'typo', 'off-by-one', 'regression', 'hotfix')),
)

_RISK_KEYWORDS = {
    'security': ('auth', 'oauth', 'rbac', 'jwt', 'token', 'permission', 'security', 'encrypt', 'secret', 'password'),
    'sensitive-data': ('pii', 'gdpr', 'billing', 'payment', 'credit card', 'sensitive'),
    'migration': ('migration', 'schema change', 'drop table', 'backfill', 'data migration'),
    'public-interface': ('public api', 'breaking change', 'webhook', 'sdk', 'cli contract'),
    'production': ('production', 'prod', 'rollback', 'outage', 'incident'),
}


def suggest(goal: str) -> dict:
    """Deterministic natural-language router mapping a user goal to the recommended manual skill and route."""
    if not isinstance(goal, str) or not goal.strip():
        raise ValueError('workflow suggest requires a non-empty --goal string')
    low = goal.lower()
    detected_risks = sorted(
        risk for risk, words in _RISK_KEYWORDS.items() if any(w in low for w in words)
    )
    skill, base_profile, matched_kw = 'devflow-engineering-specify', 'standard', 'default-feature'
    for cand_skill, cand_profile, keywords in _INTENT_RULES:
        hit = next((kw for kw in keywords if kw in low), None)
        if hit is not None:
            skill, base_profile, matched_kw = cand_skill, cand_profile, hit
            break
    routed = route(base_profile, detected_risks)
    return {
        'schema': 'devflow-workflow-suggest-v1',
        'status': 'ADVISORY',
        'goal': goal.strip(),
        'recommended_skill': skill,
        'matched_signal': matched_kw,
        'recommended_profile': routed['recommended'],
        'detected_risk_flags': detected_risks,
        'route_skills': routed['skills'],
        'invocation_examples': {
            'codex': f'${skill}',
            'claude': f'/{skill}',
        },
        'next_skill_auto_invoked': False,
        'approval': 'NOT_EVALUATED',
    }
