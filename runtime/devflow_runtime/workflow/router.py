"""Suggest one manual entry point from declared engineering facts."""
from __future__ import annotations

INTENTS = {
    'feature': ('Add a feature', (), ()),
    'fix': ('Fix a known defect', (), ()),
    'investigate': ('Investigate an unknown cause', ('unknown-cause',), ()),
    'refactor': ('Refactor existing behavior', (), ()),
    'api': ('Change a public API', (), ('public-interface',)),
    'migration': ('Migrate data', (), ('migration',)),
    'new-product': ('Start a new product', ('architecture',), ()),
}
RISKS = {
    'security': 'Review threats and test security controls',
    'sensitive-data': 'Check access, retention and disclosure of sensitive data',
    'migration': 'Verify data compatibility and rollback',
    'public-interface': 'Verify backward compatibility with consumers',
    'production': 'Check rollout monitoring and rollback readiness',
    'billing': 'Test transaction integrity, retries and idempotency',
    'authorization': 'Test allowed and denied access across permission boundaries',
}
SIGNALS = {
    'localized': 'Confirm the affected boundary',
    'cross-module': 'Trace affected modules and integration tests',
    'ambiguous': 'Clarify expected behavior with the owner',
    'unknown-cause': 'Reproduce the symptom and isolate its cause',
    'architecture': 'Review architecture constraints and unresolved decisions',
    'multi-milestone': 'Identify milestone dependencies and delivery boundaries',
    'limited-tests': 'Identify coverage gaps and plan regression checks',
    'external-dependency': 'Check external contracts and failure modes',
}


def route(*, risk_flags=(), signals=(), intent=None) -> dict:
    if intent is not None and intent not in INTENTS:
        raise ValueError('Unknown work intent')
    label, implied_signals, implied_risks = INTENTS.get(intent, ('Clarify the change', (), ()))
    signals = sorted(set(signals).union(implied_signals))
    risks = sorted(set(risk_flags).union(implied_risks))
    if set(signals) - SIGNALS.keys() or set(risks) - RISKS.keys():
        raise ValueError('Unknown scope signal or risk')

    broad = bool(set(signals) & {'cross-module', 'architecture', 'multi-milestone'})
    scope = 'broad' if broad else 'localized' if 'localized' in signals else 'unconfirmed'
    first = 'devflow-engineering-specify'
    if 'unknown-cause' in signals:
        first = 'devflow-engineering-investigate'
    elif intent == 'new-product':
        first = 'devflow-product-discover'
    activities = [SIGNALS[key] for key in signals]
    if scope == 'unconfirmed':
        activities.append('Confirm scope before deciding applicability')
    safeguards = {risk: RISKS[risk] for risk in risks}
    conditional = []
    if risks:
        activities.extend(['Review design, test coverage and task boundaries',
                           'Obtain independent security or engineering review and owner authorization'])
        conditional = [
            {'skill': 'devflow-architecture-decision',
             'when': 'An unresolved decision changes trust boundaries, data ownership, or public contracts'},
            {'skill': 'devflow-quality-release', 'when': 'An intended release or production rollout needs assessment'},
        ]
    reasons = signals + risks or ['scope unconfirmed']
    return {
        'schema': 'devflow-workflow-route-v3', 'intent': intent, 'first_skill': first,
        'signals': signals, 'scope': scope, 'risk_flags': risks, 'reasons': reasons,
        'assurance': 'elevated' if risks else 'standard',
        'activities': activities, 'safeguards': safeguards, 'conditional_safeguards': conditional,
        'omission_review': ['technical-design.md', 'test-specification.md', 'implementation-tasks.json']
                           if signals == ['localized'] and not risks else [],
        'starting_prompt': f'{first}: {label}. Scope: [describe the change]. Consider: {", ".join(reasons)}. '
                           'Inspect applicable sources and clarify open decisions. Do not implement, approve or invoke the next skill.',
        'guardrails': ['Every skill requires explicit invocation',
                       'Resolve required inputs and justify omissions with current sources',
                       'Preserve existing task, evidence and approval gates'],
        'risk_assessment': 'DECLARED_FLAGS_ONLY', 'authorization': 'NOT_EVALUATED',
        'next_skill_auto_invoked': False,
    }
