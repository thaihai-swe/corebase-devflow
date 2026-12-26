"""Cross-skill contract resolution, digest verification, and automatic verify-input binding."""
from __future__ import annotations

import re
from pathlib import Path

from ..workflow.workspace import resolve_task_file, resolve_work
from ..common import (
    bounded_json,
    document_status,
    load_project_paths,
    markdown_has_content,
    valid_identifier,
)
from ..limits import MAX_SOURCE_BYTES
from ..tasks.store import load_work
from ..validators.contracts import load_contract
from .sources import _source_reader, bounded_digest, safe_file

DIGEST = re.compile(r'^sha256:[0-9a-f]{64}$')
SKILL = re.compile(r'^devflow-[a-z0-9-]+$')

ROLE_PATHS = {
    'work_requirements': 'requirements.md',
    'acceptance_criteria': 'requirements.md',
    'work_design': 'technical-design.md',
    'technical_design': 'technical-design.md',
    'relevant_design': 'technical-design.md',
    'test_specification': 'test-specification.md',
    'planned_tests': 'test-specification.md',
    'work_verification_reports': 'verification-report.md',
}
TASK_PLAN_SKILLS = {'devflow-development-implement', 'devflow-quality-verify'}
QUALITY_GATE_SKILLS = TASK_PLAN_SKILLS | {'devflow-quality-release'}


def _work_folder(project: Path | str, work_id: str) -> str:
    root = Path(project).resolve()
    return resolve_work(root, work_id).relative_to(root).as_posix()


def _receipt_path(project: Path | str, work_id: str, skill: str) -> Path:
    if not valid_identifier(work_id) or not SKILL.fullmatch(skill):
        raise ValueError('Invalid work/skill identifier')
    return Path(project).resolve() / '.corebase-devflow' / 'cache' / 'handoffs' / work_id / (skill + '.json')


def _read_receipt(project: Path | str, work_id: str, from_skill: str) -> dict:
    target = _receipt_path(project, work_id, from_skill)
    root = Path(project).resolve()
    for parent in (target, *target.parents):
        if parent == root:
            break
        if parent.is_symlink():
            raise ValueError('Symlink in receipt path')
    if not target.is_file() or target.stat().st_size > 65_536:
        raise ValueError('No readable derived handoff for selected producing skill')
    data = bounded_json(target, 65_536)
    if data.get('schema') not in ('devflow-auto-handoff', 'devflow-auto-handoff-v1') or data.get('work_id') != work_id or data.get('producing_skill') != from_skill:
        raise ValueError('Handoff identity or schema mismatch')
    for field in ('artifact_refs', 'source_refs'):
        references = data.get(field, [] if field == 'source_refs' else None)
        if not isinstance(references, list) or any(not isinstance(item, dict) for item in references):
            raise ValueError('Invalid handoff ' + field)
    return data


def _hash_source(project: Path | str, path: str, read=None) -> tuple[str, str | None]:
    source = safe_file(project, path, must_exist=False)
    if not source.is_file():
        return 'MISSING', None
    # Reuse the identity-checked assembly snapshot for Markdown inputs.
    if read and source.suffix.lower() == '.md' and source.stat().st_size <= MAX_SOURCE_BYTES:
        try:
            return 'CURRENT', read(path)[1]
        except UnicodeDecodeError:
            pass  # Undecodable references still support digest-only planning.
    digest = bounded_digest(source)
    return ('CURRENT', digest) if digest else ('UNSUPPORTED', None)


def _source_decision(prev_state, state, expected, actual, needs_detail):
    """Conflicts and source drift outrank requests to reuse the same reference."""
    if prev_state in ('SUPERSEDED', 'CONFLICTED'):
        return 'BLOCK', 'Previously conflicted or superseded evidence'
    if state in ('MISSING', 'UNSUPPORTED'):
        return 'BLOCK', 'Source missing or exceeds bounded inspection limit'
    if expected != 'UNKNOWN' and actual != expected:
        return 'REFRESH', 'Source digest changed; downstream conclusions require reassessment'
    if needs_detail:
        return 'READ_SECTION', 'Next skill needs source details; digest alone is insufficient'
    if expected == actual:
        return 'REUSE_REFERENCE', 'Same bytes observed; semantic applicability remains unverified'
    return 'READ_SECTION', 'No observed prior digest; inspect selected current source'


def reuse_plan(kit: Path | str, project: Path | str, next_skill: str, work_id: str,
               request: dict, *, _contract=None, _read=None) -> dict:
    if not isinstance(request, dict) or set(request) - {'handoff', 'bindings', 'detail_roles', 'objective'}:
        raise ValueError('reuse request supports handoff, bindings, detail_roles and objective')
    if not valid_identifier(work_id) or not isinstance(next_skill, str) or not SKILL.fullmatch(next_skill):
        raise ValueError('Invalid work ID or next skill')
    contract = _contract if _contract is not None else load_contract(kit, next_skill)
    declared = {entry['id']: entry for entry in contract['inputs']}
    bindings = request.get('bindings', {})
    if not isinstance(bindings, dict) or set(bindings) - set(declared):
        raise ValueError('Bindings must address declared next-skill input roles')
    detail_roles = request.get('detail_roles', [])
    if not isinstance(detail_roles, list) or len(detail_roles) > 64 or any(not isinstance(x, str) or x not in declared for x in detail_roles):
        raise ValueError('detail_roles must be declared role IDs')
    previous = request.get('handoff', {})
    if not isinstance(previous, dict) or previous.get('work_id', work_id) != work_id:
        raise ValueError('Invalid or mismatched previous handoff')
    raw_entries = previous.get('source_refs', previous.get('sources', []))
    entries = []
    for item in raw_entries:
        path = item.get('path', item.get('path_or_uri'))
        role = item.get('role', item.get('input_id'))
        expected = item.get('digest', item.get('revision_or_digest', item.get('sha256', 'UNKNOWN')))
        if isinstance(expected, str) and re.fullmatch(r'[0-9a-f]{64}', expected):
            expected = 'sha256:' + expected
        if not isinstance(path, str) or not isinstance(role, str) or role not in declared:
            raise ValueError('Invalid handoff source entry')
        if expected != 'UNKNOWN' and (not isinstance(expected, str) or not DIGEST.fullmatch(expected)):
            raise ValueError('Invalid handoff SHA-256 digest')
        safe_file(project, path, must_exist=False)
        entries.append({'path': path, 'role': role, 'expected_digest': expected,
                        'previous_state': item.get('observed_state', item.get('source_state', item.get('status', 'UNKNOWN')))})
    by_role = {}
    for item in entries:
        by_role.setdefault(item['role'], []).append(item)
    decisions, blockers, selectors = [], [], []
    observations = {}
    references = 0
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
        if necessity == 'conditional' and applicable is None:
            blockers.append(role + ': conditional applicability unresolved')
            decisions.append({'role': role, 'necessity': necessity, 'decision': 'BLOCK',
                              'reason': 'Conditional applicability unresolved', 'sources': []})
            continue
        if applicable is False:
            decisions.append({'role': role, 'necessity': necessity, 'decision': 'EXCLUDE',
                              'reason': choice.get('reason') or 'Declared not applicable', 'sources': []})
            continue
        candidates = list(by_role.get(role, []))
        for path in paths:
            if not any(item['path'] == path for item in candidates):
                candidates.append({'path': path, 'role': role, 'expected_digest': 'UNKNOWN', 'previous_state': 'UNKNOWN'})
        if paths:
            priority = {path: index for index, path in enumerate(paths)}
            candidates.sort(key=lambda item: priority.get(item['path'], len(paths)))
        if not candidates:
            if definition.get('source') == 'user' and necessity == 'required' and isinstance(request.get('objective'), str) and request['objective'].strip():
                decisions.append({'role': role, 'necessity': necessity, 'decision': 'READ_SECTION',
                                  'reason': 'Explicit current user objective',
                                  'sources': [{'path': 'user-request', 'state': 'CURRENT_USER_REQUEST'}]})
                continue
            if necessity == 'required' or applicable is True:
                blockers.append(role + ': required/applicable input not bound')
                decisions.append({'role': role, 'necessity': necessity, 'decision': 'BLOCK',
                                  'reason': 'Missing required/applicable source', 'sources': []})
            else:
                decisions.append({'role': role, 'necessity': necessity, 'decision': 'EXCLUDE',
                                  'reason': 'Optional input not selected', 'sources': []})
            continue
        observed = []
        for item in candidates:
            references += 1
            path = item['path']
            if path not in observations:
                observations[path] = _hash_source(project, path, _read)
            state, actual = observations[path]
            expected = item['expected_digest']
            prev_state = item.get('previous_state', 'UNKNOWN')
            needs_detail = role in detail_roles or any(k in choice for k in ('heading', 'reference', 'symbol'))
            verdict, reason = _source_decision(prev_state, state, expected, actual, needs_detail)
            observed.append({'path': item['path'], 'expected_digest': expected, 'actual_digest': actual,
                             'source_state': state, 'decision': verdict, 'reason': reason})
            if verdict in ('REFRESH', 'READ_SECTION'):
                selector = {'path': item['path'], 'reason': role + ': ' + reason, 'role': role}
                selector.update({k: choice[k] for k in ('heading', 'reference', 'symbol') if k in choice})
                selectors.append(selector)
        verdict = next((s for s in ('BLOCK', 'REFRESH', 'READ_SECTION', 'REUSE_REFERENCE')
                        if any(x['decision'] == s for x in observed)), 'BLOCK')
        if verdict in ('BLOCK', 'REFRESH'):
            blockers.append(role + ': ' + ('unavailable/conflicted input' if verdict == 'BLOCK' else 'changed source requires reassessment'))
        decisions.append({'role': role, 'necessity': necessity, 'decision': verdict, 'sources': observed})
    return {
        'schema': 'devflow-cross-skill-reuse', 'work_id': work_id,
        'previous_skill': previous.get('producing_skill', 'UNKNOWN'),
        'next_skill': next_skill,
        'status': 'STRUCTURALLY_READY' if not blockers else 'REVIEW_REQUIRED',
        'decisions': decisions, 'retrieval_selectors': selectors, 'blockers': blockers,
        'planning_observations': {'unique_paths': len(observations), 'repeated_paths': references - len(observations)},
        'reuse_reference_count': sum(s.get('decision') == 'REUSE_REFERENCE' for d in decisions for s in d['sources']),
        'next_skill_auto_invoked': False, 'semantic_sufficiency': 'NOT_EVALUATED',
    }


def auto_reuse(kit: Path | str, project: Path | str, work_id: str, next_skill: str,
               from_skill: str | None, not_applicable=(), source_bindings=(),
               host_context=None, objective: str | None = None, task_id: str | None = None, *, _read=None) -> dict:
    """Resolve current contract inputs, auto-binding canonical work & task verification paths."""
    folder = _work_folder(project, work_id)
    if _read is None:
        _read = _source_reader(project)
    contract = load_contract(kit, next_skill)
    declared = {entry['id']: entry for entry in contract['inputs']}
    bindings = {}
    for role in not_applicable:
        if role not in declared or declared[role]['necessity'] == 'required':
            raise ValueError('Cannot exclude required/undeclared role: ' + role)
        bindings[role] = {'applicable': False, 'reason': 'Explicit declaration by invoking host/user'}
    base = Path(project).resolve()
    canonical = {}
    for role, filename in ROLE_PATHS.items():
        if role not in declared:
            continue
        candidate = folder + '/' + filename
        if declared[role]['necessity'] == 'required':
            canonical[role] = candidate
        elif role not in bindings and safe_file(base, candidate, False).is_file():
            canonical[role] = candidate
    work_dir = base / folder
    task_file = resolve_task_file(work_dir)
    task_rel = task_file.relative_to(base).as_posix()
    file_conditions = {}
    if next_skill in TASK_PLAN_SKILLS:
        file_conditions['implementation_tasks'] = task_rel
    if next_skill == 'devflow-development-tasks' and task_file.is_file():
        file_conditions['existing_plan'] = task_rel
    if next_skill in QUALITY_GATE_SKILLS:
        file_conditions['quality_gates'] = '.corebase-devflow/config/quality-gates.json'
    if (next_skill == 'devflow-engineering-specify' and 'governing_requirements' in declared
            and 'governing_requirements' not in bindings
            and not any(item.startswith('governing_requirements=') for item in source_bindings)):
        docs_root = load_project_paths(base)['docs_root']
        from ..workflow.living_specs import requirement_paths
        governing = []
        paths = requirement_paths(base, docs_root)
        # Capability scope requires an explicit binding, not a broad read.
        if any('/requirements/features/' in path for path in paths):
            paths = []
        for rel in paths:
            text, _ = _read(rel)
            if document_status(text) != 'NOT_STARTED' and markdown_has_content(text):
                governing.append(rel)
        if len(governing) == 1:
            bindings['governing_requirements'] = {'paths': governing, 'applicable': True}
    for role, path in file_conditions.items():
        if role in declared and safe_file(base, path, False).is_file():
            if role in bindings:
                raise ValueError('Cannot exclude applicable canonical input: ' + role)
            canonical[role] = path
    for role, path in canonical.items():
        if safe_file(base, path, False).is_file():
            bindings[role] = {'paths': [path], 'applicable': True}
    if next_skill == 'devflow-quality-verify' and task_id and task_file.is_file():
        data, _, work = load_work(base, work_id)
        if data is not None:
            task = next((t for t in data['tasks'] if t['id'] == task_id), None)
            if task is not None:
                if 'implemented_change' in declared and 'implemented_change' not in bindings:
                    changed = [p for p in task['execution'].get('changed_files', []) if safe_file(base, p, False).is_file()]
                    if changed:
                        bindings['implemented_change'] = {'paths': changed, 'applicable': True}
                if 'actual_execution_evidence' in declared and 'actual_execution_evidence' not in bindings:
                    ev_paths = []
                    for c in task['execution'].get('checks', []):
                        if c.get('evidence'):
                            rel = (work / c['evidence']).relative_to(base).as_posix()
                            if safe_file(base, rel, False).is_file() and rel not in ev_paths:
                                ev_paths.append(rel)
                    if ev_paths:
                        bindings['actual_execution_evidence'] = {'paths': ev_paths, 'applicable': True}
    for item in source_bindings:
        if '=' not in item:
            raise ValueError('Expected --source role=relative/path')
        role, path = item.split('=', 1)
        if role not in declared or bindings.get(role, {}).get('applicable') is False:
            raise ValueError('Undeclared or excluded source role: ' + role)
        safe_file(base, path, False)
        choice = bindings.setdefault(role, {'paths': [], 'applicable': True})
        if path not in choice['paths']:
            choice['paths'].append(path)
    if next_skill == 'devflow-development-implement' and 'planned_tests' in declared and 'planned_tests' not in bindings:
        req_path = safe_file(base, folder + '/requirements.md', False)
        if req_path.is_file():
            try:
                from ..validators.artifacts import APPLICABILITY_BLOCK, stage_omissions
                req_text, _ = _read(folder + '/requirements.md')
                if APPLICABILITY_BLOCK.search(req_text) and 'test-specification.md' in stage_omissions(base, req_text):
                    bindings['planned_tests'] = {
                        'applicable': False,
                        'reason': 'test-specification.md explicitly omitted in requirements.md stage applicability',
                    }
            except (OSError, ValueError):
                pass
    for role, path in canonical.items():
        bindings.setdefault(role, {'paths': [path], 'applicable': True})
    receipt = _read_receipt(base, work_id, from_skill) if from_skill is not None else {'artifact_refs': [], 'source_refs': []}
    observed = {item['path']: item['digest'] for item in receipt['artifact_refs']}
    selected = {(role, path) for role, binding in bindings.items() for path in binding.get('paths', [])}
    prior_sources = [item for item in receipt.get('source_refs', []) if (item.get('role'), item.get('path')) in selected]
    prior_keys = {(item['role'], item['path']) for item in prior_sources}
    refs = prior_sources + [
        {'role': role, 'path': path, 'digest': observed[path]}
        for role, path in sorted(selected - prior_keys) if path in observed
    ]
    outcome = reuse_plan(kit, base, next_skill, work_id,
                         {'handoff': {'work_id': work_id, 'producing_skill': from_skill, 'source_refs': refs},
                          'bindings': bindings, 'objective': objective}, _contract=contract, _read=_read)
    outcome['conversation_reuse'] = {
        'mode': 'REPOSITORY_REFERENCES_DEFAULT',
        'host_assertion': 'NOT_PROVIDED' if host_context is None else 'UNVERIFIED_HOST_ASSERTION',
        'verified_model_context': False, 'may_suppress_required_retrieval': False,
    }
    outcome['auto_handoff_source'] = from_skill
    outcome['context_origin'] = 'FRESH_CONTRACT_RESOLUTION' if from_skill is None else 'DERIVED_HANDOFF'
    return outcome
