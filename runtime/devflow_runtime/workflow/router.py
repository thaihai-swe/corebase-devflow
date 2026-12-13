"""Cost-aware workflow profile routing (10.7)."""
from __future__ import annotations

PROFILES = {
    'debug': {
        'skills': ['devflow-engineering-investigate', 'devflow-engineering-specify',
                   'devflow-development-implement', 'devflow-quality-verify'],
        'estimated_artifact_count': 3,
        'recommended_scope': 'Unknown bug, regression, or incident requiring reproduction and root-cause isolation before fixing',
    },
    'quick': {
        'skills': ['devflow-engineering-specify', 'devflow-development-implement', 'devflow-quality-verify'],
        'estimated_artifact_count': 2,
        'recommended_scope': 'Localized change with confirmed scope, clear cause, no security/data/public-contract risk',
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
        'skills': ['devflow-product-discover', 'devflow-product-define',
                   'devflow-architecture-design', 'devflow-planning-roadmap', 'devflow-engineering-specify',
                   'devflow-engineering-design', 'devflow-engineering-tests', 'devflow-development-tasks',
                   'devflow-development-implement', 'devflow-quality-verify', 'devflow-quality-release'],
        'estimated_artifact_count': 10,
        'recommended_scope': 'Greenfield product or major multi-milestone platform initiative',
    },
}


def route(profile: str, risk_flags=(), signals=()) -> dict:
    if profile not in (*PROFILES, 'auto', 'lightweight', 'comprehensive'):
        raise ValueError('Unknown workflow profile')
    requested = profile
    signals = sorted(set(signals))
    profile = {'lightweight': 'quick', 'comprehensive': 'full'}.get(profile, profile)
    if profile == 'auto':
        profile = 'quick' if signals == ['localized'] else 'standard'
    if 'unknown-cause' in signals:
        profile = 'debug' if profile not in ('full', 'high-risk') else profile
    if 'architecture' in signals or 'multi-milestone' in signals:
        profile = 'full'
    if profile == 'quick' and set(signals) - {'localized'}:
        profile = 'standard'
    risks = sorted(set(risk_flags))
    selected = 'high-risk' if risks and profile in ('quick', 'standard') else profile
    meta = PROFILES[selected]
    high_risk = bool(risks) or requested == 'high-risk'
    skills = list(meta['skills'])
    artifact_count = meta['estimated_artifact_count']
    if 'unknown-cause' in signals and selected != 'debug':
        skills.insert(0, 'devflow-engineering-investigate')
        artifact_count += 1
    if high_risk and profile == 'debug':
        skills = skills[:1] + PROFILES['high-risk']['skills']
        artifact_count = PROFILES['high-risk']['estimated_artifact_count'] + 1
    safeguards = []
    if high_risk:
        safeguards = [
            {'skill': 'devflow-architecture-decision',
             'when': 'An unresolved decision changes trust boundaries, data ownership, or public contracts'},
        ]
        if 'devflow-quality-release' not in skills:
            safeguards.append({'skill': 'devflow-quality-release',
                               'when': 'The work is part of an intended release or production rollout'})
    return {
        'schema': 'devflow-workflow-route-v2',
        'requested': requested, 'signals': signals,
        'depth': ('comprehensive' if high_risk or selected == 'full' else
                  'lightweight' if selected == 'quick' else 'standard'),
        'recommended': selected,
        'skills': skills,
        'expected_manual_invocations': len(skills),
        'estimated_artifact_count': artifact_count,
        'conditional_safeguards': safeguards,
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
