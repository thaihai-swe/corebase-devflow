"""Read-only, explicit cross-skill source reuse planning (Python 3.9+).

A matching digest authorizes *referencing* unchanged bytes, never skipping an
applicable skill input, claiming semantic adequacy, or trusting prior approvals.
"""
import hashlib
import re
from pathlib import Path

from context_sources import safe_file, MAX_SOURCE_BYTES
from check_contracts import load_contract

DIGEST = re.compile(r'^sha256:[0-9a-f]{64}$')
SKILL = re.compile(r'^devflow-[a-z0-9-]+$')


def _hash_source(project, path):
    source = safe_file(project, path, must_exist=False)
    if not source.is_file():
        return 'MISSING', None
    if source.stat().st_size > MAX_SOURCE_BYTES:
        return 'UNSUPPORTED', None
    from common import bounded_read
    raw = bounded_read(source, MAX_SOURCE_BYTES + 1)
    if len(raw) > MAX_SOURCE_BYTES:
        return 'UNSUPPORTED', None
    digest = hashlib.sha256(raw).hexdigest()
    return 'CURRENT', 'sha256:' + digest


def _entries(handoff):
    """Accept existing portable handoffs or explicit source_refs, never infer role translations."""
    collected = []
    if not isinstance(handoff, dict):
        raise ValueError('handoff must be an object')
    raw = handoff.get('source_refs', handoff.get('sources', handoff.get('material_sources', [])))
    if 'context_assurance' in handoff and not raw:
        raw = [dict(s, role=d.get('role')) for d in handoff['context_assurance'].get('source_decisions', [])
               for s in d.get('sources', [])]
    if not isinstance(raw, list) or len(raw) > 128:
        raise ValueError('handoff sources must be a list of at most 128 entries')
    for item in raw:
        if not isinstance(item, dict):
            raise ValueError('Each handoff source must be an object')
        path = item.get('path', item.get('path_or_uri'))
        role = item.get('role', item.get('input_id'))
        expected = item.get('digest', item.get('revision_or_digest', item.get('sha256', 'UNKNOWN')))
        if isinstance(expected, str) and re.fullmatch(r'[0-9a-f]{64}', expected):
            expected = 'sha256:' + expected
        if not isinstance(path, str) or not isinstance(role, str):
            raise ValueError('Handoff entries require explicit path and next-skill role')
        if expected != 'UNKNOWN' and (not isinstance(expected, str) or not DIGEST.fullmatch(expected)):
            raise ValueError('Invalid handoff SHA-256 digest')
        collected.append({'path': path, 'role': role, 'expected_digest': expected,
                          'previous_state': item.get('observed_state', item.get('source_state', item.get('status', 'UNKNOWN')))})
    return collected


def reuse_plan(kit, project, next_skill, work_id, request):
    """Produce a decision for every next-skill role, with no source content or writes."""
    if not isinstance(request, dict) or set(request) - {'handoff', 'bindings', 'detail_roles', 'objective'}:
        raise ValueError('reuse request supports handoff, bindings, detail_roles and objective')
    if not isinstance(work_id, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}', work_id):
        raise ValueError('Invalid work ID')
    if not isinstance(next_skill, str) or not SKILL.fullmatch(next_skill):
        raise ValueError('Invalid next skill')
    contract = load_contract(kit, next_skill)
    declared = {entry['id']: entry for entry in contract['inputs']}
    bindings = request.get('bindings', {})
    if not isinstance(bindings, dict) or set(bindings) - set(declared):
        raise ValueError('Bindings must address declared next-skill input roles')
    detail_roles = request.get('detail_roles', [])
    if not isinstance(detail_roles, list) or len(detail_roles) > 64 or any(not isinstance(x, str) or x not in declared for x in detail_roles):
        raise ValueError('detail_roles must be declared role IDs')
    previous = request.get('handoff', {})
    if not isinstance(previous, dict):
        raise ValueError('Invalid previous handoff')
    if previous.get('work_id', work_id) != work_id:
        raise ValueError('Previous handoff belongs to a different work ID')
    entries = _entries(previous)
    for entry in entries:
        safe_file(project, entry['path'], must_exist=False)
        if entry['role'] not in declared:
            raise ValueError('Handoff entry has undeclared next-skill role: ' + entry['role'])
    by_role = {}
    for item in entries:
        by_role.setdefault(item['role'], []).append(item)
    decisions, blockers, selectors = [], [], []
    for role, definition in declared.items():
        necessity = definition['necessity']
        choice = bindings.get(role, {})
        if not isinstance(choice, dict) or set(choice) - {'paths', 'applicable', 'reason', 'heading', 'reference', 'symbol'}:
            raise ValueError('Invalid binding for ' + role)
        applicable = choice.get('applicable')
        if applicable is not None and type(applicable) is not bool:
            raise ValueError('Invalid applicability for ' + role)
        if necessity == 'required' and applicable is False:
            raise ValueError('Cannot disable required input ' + role)
        paths = choice.get('paths', [])
        if not isinstance(paths, list) or len(paths) > 32 or any(not isinstance(p, str) for p in paths):
            raise ValueError('Invalid paths for ' + role)
        if sum(field in choice for field in ('heading', 'reference', 'symbol')) > 1:
            raise ValueError('Only one detail selector per input role')
        for field in ('heading', 'reference', 'symbol'):
            if field in choice and (not isinstance(choice[field], str) or not choice[field].strip()):
                raise ValueError('Invalid detail selector')
        if necessity == 'conditional' and applicable is None:
            blockers.append(role + ': conditional applicability unresolved')
            decisions.append({'role': role, 'decision': 'BLOCK', 'reason': 'Conditional applicability unresolved', 'sources': []})
            continue
        if applicable is False:
            decisions.append({'role': role, 'decision': 'EXCLUDE', 'reason': choice.get('reason') or 'Declared not applicable', 'sources': []})
            continue
        candidates = by_role.get(role, [])
        # Explicit paths can supply current sources, but without an observed prior digest they are not reused.
        for path in paths:
            if not any(item['path'] == path for item in candidates):
                candidates.append({'path': path, 'role': role, 'expected_digest': 'UNKNOWN', 'previous_state': 'UNKNOWN'})
        if not candidates:
            if definition.get('source') == 'user' and necessity == 'required' and isinstance(request.get('objective'), str) and request['objective'].strip():
                decisions.append({'role': role, 'decision': 'READ_SECTION', 'reason': 'Explicit current user objective; not previous model context', 'sources': [{'path':'user-request','state':'CURRENT_USER_REQUEST'}]})
                continue
            if necessity == 'required' or applicable is True:
                blockers.append(role + ': required/applicable input not bound')
                decisions.append({'role': role, 'decision': 'BLOCK', 'reason': 'Missing required/applicable source', 'sources': []})
            else:
                decisions.append({'role': role, 'decision': 'EXCLUDE', 'reason': 'Optional input not selected', 'sources': []})
            continue
        observed = []
        for item in candidates:
            state, actual = _hash_source(project, item['path'])
            expected = item['expected_digest']
            previous_state = item.get('previous_state', 'UNKNOWN')
            if previous_state in ('SUPERSEDED', 'CONFLICTED'):
                verdict = 'BLOCK'
                reason = 'Previously conflicted or superseded evidence'
            elif state == 'MISSING' or state == 'UNSUPPORTED':
                verdict = 'BLOCK'
                reason = 'Source missing or exceeds bounded inspection limit'
            elif expected != 'UNKNOWN' and actual != expected:
                verdict = 'REFRESH'
                reason = 'Source digest changed; downstream conclusions require reassessment'
            elif role in detail_roles or any(field in choice for field in ('heading','reference','symbol')):
                verdict = 'READ_SECTION'
                reason = 'Next skill needs source details; digest alone is insufficient'
            elif expected == actual:
                verdict = 'REUSE_REFERENCE'
                reason = 'Same bytes observed; semantic applicability remains unverified'
            else:
                verdict = 'READ_SECTION'
                reason = 'No observed prior digest; inspect selected current source'
            observed.append({'path': item['path'], 'expected_digest': expected, 'actual_digest': actual,
                             'source_state': state, 'decision': verdict, 'reason': reason})
            if verdict in ('REFRESH', 'READ_SECTION'):
                selector = {'path': item['path'], 'reason': role + ': ' + reason, 'role': role}
                selector.update({k:choice[k] for k in ('heading','reference','symbol') if k in choice})
                selectors.append(selector)
        # Conservative priority: blocked > changed > details > reference.
        verdict = next((s for s in ('BLOCK', 'REFRESH', 'READ_SECTION', 'REUSE_REFERENCE') if any(x['decision'] == s for x in observed)), 'BLOCK')
        if verdict in ('BLOCK','REFRESH'):
            blockers.append(role + ': ' + ('unavailable/conflicted input' if verdict == 'BLOCK' else 'changed source requires reassessment'))
        decisions.append({'role': role, 'necessity': necessity, 'decision': verdict,
                          'reason': 'All inputs must be evaluated by the next skill; references are not approvals', 'sources': observed})
    ready = not blockers
    return {'schema': 'devflow-cross-skill-reuse-v1', 'work_id': work_id,
            'previous_skill': previous.get('producing_skill', previous.get('selected_skill', 'UNKNOWN')),
            'next_skill': next_skill, 'status': 'STRUCTURALLY_READY' if ready else 'REVIEW_REQUIRED',
            'decisions': decisions, 'retrieval_selectors': selectors, 'blockers': blockers,
            'reuse_reference_count': sum(s.get('decision') == 'REUSE_REFERENCE' for d in decisions for s in d['sources']),
            'next_skill_auto_invoked': False, 'semantic_sufficiency': 'NOT_EVALUATED',
            'prompt_cache_state': 'HOST_MANAGED_UNKNOWN',
            'note': 'Reuse is source-reference planning, not prompt-cache reuse, approval or evidence of semantic correctness.'}
