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


def route(*, risk_flags=(), signals=(), intent=None, project='.', work_id=None) -> dict:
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
    safeguards = {risk: RISKS[risk] for risk in risks}
    considerations = [SIGNALS[key] for key in signals]
    if scope == 'unconfirmed':
        considerations.append('Confirm scope before deciding applicability')
    if risks:
        considerations.append('Assured: review design, coverage and task boundaries; obtain independent review and owner authorization')
    elif broad or 'ambiguous' in signals:
        considerations.append('Assured: resolve scope, dependencies and risks before choosing applicable artifacts')
    elif work_id is None and intent in ('fix', 'refactor') and signals == ['localized']:
        considerations.append('Quick: confirm low risk and adequate tests before using targeted checks; avoid unnecessary scaffolding')
    else:
        considerations.append('Standard: reuse current artifacts and fill only applicable gaps')
    reasons = signals + risks or ['scope unconfirmed']
    result = {
        'schema': 'devflow-workflow-route', 'intent': intent, 'first_skill': first,
        'scope': scope, 'signals': signals, 'risk_flags': risks,
        'considerations': considerations, 'safeguards': safeguards,
        'starting_prompt': f'{first}: {label}. Scope: [describe the change]. Consider: {", ".join(reasons)}. '
                           'Inspect applicable sources and clarify open decisions. Do not implement, approve or invoke the next skill.',
        'authorization': 'NOT_EVALUATED', 'next_skill_auto_invoked': False,
    }
    if work_id is not None:
        from .status import continuation_prompt, resume
        if not work_id:
            raise ValueError('Expected a nonempty work ID')
        current = resume(project, work_id)
        item = current['items'][0]
        manual = item['recommended_next_manual_skill']
        if ('unknown-cause' in signals and current['status'] == 'OK'
                and manual and manual.startswith('devflow-')):
            manual = 'devflow-engineering-investigate'
            item.update(recommended_next_manual_skill=manual, action_task_id=None,
                        suggested_command=None, reason=SIGNALS['unknown-cause'])
        prompt, truncated = continuation_prompt(current, routing=True)
        result.update({key: item.get(key) for key in (
            'work_id', 'delivery_status', 'reason', 'blockers', 'recovery', 'task_issues',
            'recommended_next_manual_skill', 'action_task_id', 'suggested_command')})
        result.update(status='REVIEW_REQUIRED' if truncated else current['status'],
                      first_skill=manual if manual and manual.startswith('devflow-') else None,
                      starting_prompt=prompt, state_mutated=False)
    return result
