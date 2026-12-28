"""Suggest manual entry points and advisory activities from declared engineering facts."""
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


def _routing_facts(intent, signals, risk_flags, work_id):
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
    profile = 'standard'
    if risks:
        profile = 'assured'
        considerations.append('Assured: review design, coverage and task boundaries; obtain independent review and owner authorization')
    elif broad or 'ambiguous' in signals:
        profile = 'assured'
        considerations.append('Assured: resolve scope, dependencies and risks before choosing applicable artifacts')
    elif work_id is None and intent in ('fix', 'refactor') and signals == ['localized']:
        profile = 'quick'
        considerations.append('Quick: confirm low risk and adequate tests before using targeted checks; avoid unnecessary scaffolding')
    else:
        considerations.append('Standard: reuse current artifacts and fill only applicable gaps')
    reasons = signals + risks or ['scope unconfirmed']
    result = {
        'schema': 'devflow-workflow-route', 'intent': intent, 'first_skill': first,
        'profile': profile, 'scope': scope, 'signals': signals, 'risk_flags': risks,
        'considerations': considerations, 'safeguards': safeguards,
        'starting_prompt': f'{first}: {label}. Scope: [describe the change]. Consider: {", ".join(reasons)}. '
                           'Inspect applicable sources and clarify open decisions. Do not implement, approve or invoke the next skill.',
        'authorization': 'NOT_EVALUATED', 'next_skill_auto_invoked': False,
    }
    return result


def route(*, risk_flags=(), signals=(), intent=None, project='.', work_id=None) -> dict:
    result = _routing_facts(intent, signals, risk_flags, work_id)
    if work_id is not None:
        from .status import continuation_prompt, resume
        if not work_id:
            raise ValueError('Expected a nonempty work ID')
        current = resume(project, work_id)
        item = current['items'][0]
        manual = item['recommended_next_manual_skill']
        if ('unknown-cause' in result['signals'] and current['status'] == 'OK'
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


_PURPOSE = {
    'requirements.md': 'Confirm observable outcomes and exclusions.',
    'technical-design.md': 'Resolve applicable interface, migration and recovery decisions.',
    'test-specification.md': 'Identify independent checks and negative controls.',
    'implementation-tasks.json': 'Confirm task boundaries and dependencies where a ledger applies.',
}


def plan(project, work_id, intent, signals, risks):
    """Propose activities without reserving work or inferring execution authority."""
    from .applicability import OWNERS
    from .overview import attention
    from .status import workspace_status

    if work_id == '' or (work_id is None and not intent):
        raise ValueError('Supply a work ID or a new work intent')
    # Route supplies declared risks only. Existing work always uses its own readiness.
    routing = _routing_facts(intent, signals, risks, work_id)
    item = workspace_status(project, work_id, dependencies=True)['items'][0] if work_id is not None else None
    states = item['applicability'] if item else {}
    flags = list(attention(item)) if item else []
    omitted = [key for key, state in states.items() if state == 'OMITTED']
    if omitted and routing['profile'] == 'assured':
        flags.append('reassess_omissions')
    needs_review = item and (item['continuation_status'] == 'REVIEW_REQUIRED'
                             or 'missing_inputs' in flags or 'reassess_omissions' in flags)
    manual = item['recommended_next_manual_skill'] if item else routing['first_skill']
    if item and (not manual or not manual.startswith('devflow-') or item['continuation_status'] != 'OK'):
        manual = None
    elif 'unknown-cause' in routing['signals']:
        manual = 'devflow-engineering-investigate'
    elif 'reassess_omissions' in flags:
        manual = None
    activities = []
    result = {
        'schema': 'devflow-workflow-plan', 'status': 'REVIEW_REQUIRED' if needs_review else 'ADVISORY',
        'work_id': work_id, 'profile': 'existing' if item else routing['profile'],
        'intent': intent, 'scope': routing['scope'], 'signals': routing['signals'],
        'safeguards': routing['safeguards'], 'considerations': routing['considerations'],
        'attention': flags, 'omitted': omitted,
        'delivery_status': item['delivery_status'] if item else 'NOT_STARTED',
        'recommended_next_manual_skill': manual, 'activities': activities,
        'task_dependencies': item.get('dependencies', {}) if item else {},
        'authorization': 'NOT_EVALUATED', 'state_mutated': False, 'next_skill_auto_invoked': False,
    }

    def add(key, reason, skill=None, state='PROPOSED'):
        after = [activities[-1]['id']] if activities else []
        activities.append({'id': key, 'after': after, 'reason': reason, 'skill': skill, 'state': state})

    if item and item['continuation_status'] == 'REVIEW_REQUIRED':
        add('reconcile', 'Inspect workflow resume and resolve existing blockers before continuing.', state='REVIEW_REQUIRED')
        if {'inconsistent', 'interrupted_write', 'unsafe_or_incomplete_scan'}.intersection(flags):
            return result
    if manual in ('devflow-engineering-investigate', 'devflow-product-discover'):
        add('discovery', 'Establish the cause or project facts before proposing changes.', manual)
    if routing['profile'] == 'assured':
        add('risk_review', 'Confirm risks, safeguards and decision owners; reconsider any prior omissions.',
            state='REVIEW_REQUIRED' if omitted else 'PROPOSED')
    for artifact, owner in OWNERS.items():
        if artifact in result['omitted'] or (result['profile'] == 'quick' and artifact != 'requirements.md'):
            continue
        add(artifact, _PURPOSE[artifact], owner, states.get(artifact, 'ASSESS_APPLICABILITY'))

    delivery = result['delivery_status']
    if delivery not in ('VERIFIED', 'AWAITING_HUMAN_REVIEW'):
        if result['profile'] == 'quick':
            add('regression_check', 'Reproduce the defect or pin the behavior to preserve before editing.')
        if delivery not in ('STALE', 'AWAITING_VERIFICATION', 'VERIFICATION_BLOCKED'):
            add('owner_review', 'Confirm scope, acceptance criteria, tests and separate execution authorization.')
            add('implementation', 'Limit writes to authorized paths and retain actual check evidence.',
                'devflow-development-implement')
        add('independent_verification', 'Check the reviewed revision against criteria and negative controls.',
            'devflow-quality-verify')
    add('human_acceptance', 'An authorized owner decides acceptance. Release is separate.')
    return result
