"""Cross-skill handoff receipts, role reuse planning, compaction summaries, and embedded fence helpers."""
from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
from pathlib import Path

from ..common import (
    bounded_json,
    bounded_read,
    document_status,
    markdown_has_content,
    resolve_feature_workspace,
    resolve_task_file,
    valid_identifier,
)
from ..limits import COMPACT_SUMMARY_MAX_CHARS, DEFAULT_CONTEXT_LIMITS, MAX_SOURCE_BYTES
from ..tasks.store import load_work
from ..validators.contracts import load_contract
from .sources import _source_reader, git_snapshot, safe_file
from .tasks_proj import task_context

DIGEST = re.compile(r'^sha256:[0-9a-f]{64}$')
SKILL = re.compile(r'^devflow-[a-z0-9-]+$')

ROLE_PATHS = {
    'work_requirements': 'requirements.md',
    'acceptance_criteria': 'requirements.md',
    'work_design': 'technical-design.md',
    'technical_design': 'technical-design.md',
    'test_specification': 'test-specification.md',
    'planned_tests': 'test-specification.md',
    'work_verification_reports': 'verification-report.md',
}
TASK_PLAN_SKILLS = {'devflow-development-implement', 'devflow-quality-verify'}
QUALITY_GATE_SKILLS = TASK_PLAN_SKILLS | {'devflow-quality-release'}


def _work_folder(project: Path | str, work_id: str) -> str:
    root = Path(project).resolve()
    return resolve_feature_workspace(root, work_id).relative_to(root).as_posix()


def _fingerprint(project: Path | str, path: str) -> str:
    source = safe_file(project, path)
    if source.stat().st_size > MAX_SOURCE_BYTES:
        raise ValueError('Handoff source is larger than bounded file size: ' + path)
    raw = bounded_read(source, MAX_SOURCE_BYTES + 1)
    if len(raw) > MAX_SOURCE_BYTES:
        raise ValueError('Handoff source grew beyond bounded file size: ' + path)
    return 'sha256:' + hashlib.sha256(raw).hexdigest()


def _receipt_path(project: Path | str, work_id: str, skill: str) -> Path:
    if not valid_identifier(work_id) or not SKILL.fullmatch(skill):
        raise ValueError('Invalid work/skill identifier')
    return Path(project).resolve() / '.corebase-devflow' / 'cache' / 'handoffs' / work_id / (skill + '.json')


def create_handoff(kit: Path | str, project: Path | str, skill: str, work_id: str,
                   paths=None, source_plan: dict | None = None, persist: bool = True,
                   payload_stats: dict | None = None) -> dict:
    """Create a derived, non-authoritative handoff receipt with optional payload telemetry."""
    if not valid_identifier(work_id) or not SKILL.fullmatch(skill):
        raise ValueError('Invalid work/skill identifier')
    contract = load_contract(kit, skill)
    folder = _work_folder(project, work_id)
    allowed = []
    for out in contract['outputs']:
        default_path = out.get('default_path')
        if not default_path:
            continue
        resolved = default_path.replace('{work-id-and-name}', folder.split('/')[-1])
        allowed.append(resolved)
        if resolved.endswith('/implementation-tasks.yaml'):
            allowed.append(resolved[:-5] + '.json')
        elif resolved.endswith('/implementation-tasks.json'):
            allowed.append(resolved[:-5] + '.yaml')
    paths = list(paths) if paths else [p for p in allowed if safe_file(project, p, False).is_file()]
    if not paths or len(paths) > 16:
        raise ValueError('No output artifact found. Complete the skill artifact before handoff preparation')
    artifacts = []
    artifact_bytes = 0
    for path in paths:
        if path not in allowed:
            raise ValueError('Output path not declared by selected skill contract: ' + path)
        artifacts.append({'path': path, 'digest': _fingerprint(project, path)})
        artifact_bytes += safe_file(project, path).stat().st_size
    sources = []
    if source_plan is not None:
        if not isinstance(source_plan, dict) or source_plan.get('work_id') != work_id or source_plan.get('selected_skill') != skill:
            raise ValueError('Source plan must belong to the same work and producing skill')
        for item in source_plan.get('material_sources', []):
            if not isinstance(item, dict):
                raise ValueError('Invalid source plan item')
            path, role = item.get('path'), item.get('role')
            if path == 'user-request':
                continue
            if not isinstance(path, str) or not isinstance(role, str):
                raise ValueError('Source plan requires paths and roles')
            observed = item.get('revision_or_digest', item.get('digest', 'UNKNOWN'))
            current = _fingerprint(project, path)
            if observed != 'UNKNOWN' and observed != current:
                raise ValueError('Source changed since producing plan: ' + path)
            sources.append({'path': path, 'role': role, 'digest': observed,
                            'observed_state': item.get('status', 'UNKNOWN')})
        if len(sources) > 128:
            raise ValueError('Too many material sources')
    result = {
        'schema': 'devflow-auto-handoff-v1', 'work_id': work_id,
        'producing_skill': skill, 'artifact_refs': artifacts, 'source_refs': sources,
        'output_status': 'OBSERVED_FILES_ONLY', 'approval': 'NOT_INFERRED',
        'semantic_sufficiency': 'NOT_EVALUATED', 'execution_evidence': 'NOT_INFERRED',
        'next_skill_auto_invoked': False, 'storage': 'DERIVED_NON_AUTHORITATIVE',
    }
    stats = {
        'artifact_count': len(artifacts),
        'artifact_bytes': artifact_bytes,
        'source_count': len(sources),
    }
    if payload_stats:
        stats['assembled_bytes'] = int(payload_stats.get('assembled_bytes', 0))
        stats['selector_count'] = int(payload_stats.get('selector_count', 0))
    result['payload_stats'] = stats
    if persist:
        target = _receipt_path(project, work_id, skill)
        root = Path(project).resolve()
        cursor = root
        for part in target.relative_to(root).parts:
            cursor = cursor / part
            if cursor.is_symlink():
                raise ValueError('Symlink in receipt destination')
        target.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(result, sort_keys=True, separators=(',', ':')).encode()
        fd, temp = tempfile.mkstemp(dir=target.parent, prefix='.handoff-', suffix='.tmp')
        try:
            with os.fdopen(fd, 'wb') as file:
                file.write(payload)
                file.flush()
                os.fsync(file.fileno())
            os.replace(temp, target)
        finally:
            if os.path.exists(temp):
                os.unlink(temp)
    return result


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
    if data.get('schema') != 'devflow-auto-handoff-v1' or data.get('work_id') != work_id or data.get('producing_skill') != from_skill:
        raise ValueError('Handoff identity or schema mismatch')
    for field in ('artifact_refs', 'source_refs'):
        references = data.get(field, [] if field == 'source_refs' else None)
        if not isinstance(references, list) or any(not isinstance(item, dict) for item in references):
            raise ValueError('Invalid handoff ' + field)
    return data


def _hash_source(project: Path | str, path: str) -> tuple[str, str | None]:
    source = safe_file(project, path, must_exist=False)
    if not source.is_file():
        return 'MISSING', None
    if source.stat().st_size > MAX_SOURCE_BYTES:
        return 'UNSUPPORTED', None
    raw = bounded_read(source, MAX_SOURCE_BYTES + 1)
    if len(raw) > MAX_SOURCE_BYTES:
        return 'UNSUPPORTED', None
    return 'CURRENT', 'sha256:' + hashlib.sha256(raw).hexdigest()


def reuse_plan(kit: Path | str, project: Path | str, next_skill: str, work_id: str,
               request: dict, *, _snapshot=None) -> dict:
    if not isinstance(request, dict) or set(request) - {'handoff', 'bindings', 'detail_roles', 'objective'}:
        raise ValueError('reuse request supports handoff, bindings, detail_roles and objective')
    if not valid_identifier(work_id) or not isinstance(next_skill, str) or not SKILL.fullmatch(next_skill):
        raise ValueError('Invalid work ID or next skill')
    contract = load_contract(kit, next_skill)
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
            state, actual = _hash_source(project, item['path'])
            expected = item['expected_digest']
            prev_state = item.get('previous_state', 'UNKNOWN')
            if prev_state in ('SUPERSEDED', 'CONFLICTED'):
                verdict, reason = 'BLOCK', 'Previously conflicted or superseded evidence'
            elif state in ('MISSING', 'UNSUPPORTED'):
                verdict, reason = 'BLOCK', 'Source missing or exceeds bounded inspection limit'
            elif expected != 'UNKNOWN' and actual != expected:
                verdict, reason = 'REFRESH', 'Source digest changed; downstream conclusions require reassessment'
            elif role in detail_roles or any(k in choice for k in ('heading', 'reference', 'symbol')):
                verdict, reason = 'READ_SECTION', 'Next skill needs source details; digest alone is insufficient'
            elif expected == actual:
                verdict, reason = 'REUSE_REFERENCE', 'Same bytes observed; semantic applicability remains unverified'
            else:
                verdict, reason = 'READ_SECTION', 'No observed prior digest; inspect selected current source'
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
        'schema': 'devflow-cross-skill-reuse-v1', 'work_id': work_id,
        'previous_skill': previous.get('producing_skill', 'UNKNOWN'),
        'next_skill': next_skill,
        'status': 'STRUCTURALLY_READY' if not blockers else 'REVIEW_REQUIRED',
        'decisions': decisions, 'retrieval_selectors': selectors, 'blockers': blockers,
        'reuse_reference_count': sum(s.get('decision') == 'REUSE_REFERENCE' for d in decisions for s in d['sources']),
        'next_skill_auto_invoked': False, 'semantic_sufficiency': 'NOT_EVALUATED',
    }


def auto_reuse(kit: Path | str, project: Path | str, work_id: str, next_skill: str,
               from_skill: str | None, not_applicable=(), source_bindings=(),
               host_context=None, objective: str | None = None, task_id: str | None = None,
               *, _snapshot=None) -> dict:
    """Resolve current contract inputs, auto-binding canonical work & task verification paths."""
    folder = _work_folder(project, work_id)
    contract = load_contract(kit, next_skill)
    declared = {entry['id']: entry for entry in contract['inputs']}
    bindings = {}
    for role in not_applicable:
        if role not in declared or declared[role]['necessity'] == 'required':
            raise ValueError('Cannot exclude required/undeclared role: ' + role)
        bindings[role] = {'applicable': False, 'reason': 'Explicit declaration by invoking host/user'}
    canonical = {role: folder + '/' + filename for role, filename in ROLE_PATHS.items()
                 if role in declared and declared[role]['necessity'] == 'required'}
    base = Path(project).resolve()
    work_dir = base / folder
    task_file = resolve_task_file(work_dir)
    task_rel = task_file.relative_to(base).as_posix()
    file_conditions = {}
    if next_skill in TASK_PLAN_SKILLS:
        file_conditions['implementation_tasks'] = task_rel
    if next_skill == 'devflow-development-tasks' and task_file.is_file():
        file_conditions['existing_plan'] = task_rel
    if next_skill in QUALITY_GATE_SKILLS:
        file_conditions['quality_gates'] = 'docs/project/quality-gates.json'
    if next_skill == 'devflow-engineering-specify' and 'governing_requirements' in declared and 'governing_requirements' not in bindings:
        srs_rel = 'docs/requirements/software-requirements.md'
        srs_path = safe_file(base, srs_rel, False)
        if srs_path.is_file():
            try:
                srs_text = srs_path.read_text(encoding='utf-8')
                if document_status(srs_text) != 'NOT_STARTED' and markdown_has_content(srs_text):
                    canonical['governing_requirements'] = srs_rel
            except (OSError, UnicodeDecodeError):
                pass
    for role, path in file_conditions.items():
        if role in declared and safe_file(base, path, False).is_file():
            if role in bindings:
                raise ValueError('Cannot exclude applicable canonical input: ' + role)
            canonical[role] = path
    for role, path in canonical.items():
        if safe_file(base, path, False).is_file():
            bindings[role] = {'paths': [path], 'applicable': True}
    # Auto-populate verify inputs from canonical task execution when --task-id is provided (5.4).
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
                          'bindings': bindings, 'objective': objective}, _snapshot=_snapshot)
    outcome['conversation_reuse'] = {
        'mode': 'REPOSITORY_REFERENCES_DEFAULT',
        'host_assertion': 'NOT_PROVIDED' if host_context is None else 'UNVERIFIED_HOST_ASSERTION',
        'verified_model_context': False, 'may_suppress_required_retrieval': False,
    }
    outcome['auto_handoff_source'] = from_skill
    outcome['context_origin'] = 'FRESH_CONTRACT_RESOLUTION' if from_skill is None else 'DERIVED_HANDOFF'
    return outcome


def compact_summary(project: Path | str, work_id: str) -> dict:
    """Emit a <=300-token compaction-safe plain-text checkpoint for a work item (9.7)."""
    base = Path(project).resolve()
    work = resolve_feature_workspace(base, work_id)
    snap = git_snapshot(base)
    stages = []
    for name in ('requirements.md', 'technical-design.md', 'test-specification.md', 'verification-report.md'):
        p = work / name
        if p.is_file():
            st = document_status(p.read_text(encoding='utf-8', errors='replace')) or 'PRESENT'
            stages.append(f'{name}={st}')
    data, _, _ = load_work(base, work_id)
    task_bits, blockers = [], []
    if data:
        for t in data['tasks']:
            task_bits.append(f'{t["id"]}:{t["execution"]["status"]}/{t["verification"]["status"]}')
            blockers.extend(t['execution'].get('blockers', []))
        if data['plan']['approval'] != 'APPROVED':
            blockers.append(f'plan={data["plan"]["approval"]}')
    lines = [
        f'WORK={work_id} | PATH={work.relative_to(base).as_posix()} | GIT={snap["revision"][:12] if snap["revision"] != "UNKNOWN" else "UNKNOWN"}({snap["working_tree"]})',
        'STAGES=' + (', '.join(stages) if stages else 'NONE'),
        'TASKS=' + (', '.join(task_bits) if task_bits else 'NONE'),
        'BLOCKERS=' + ('; '.join(dict.fromkeys(blockers)) if blockers else 'NONE'),
    ]
    text = '\n'.join(lines)[:COMPACT_SUMMARY_MAX_CHARS]
    return {
        'schema': 'devflow-compact-summary-v1', 'status': 'RETRIEVED',
        'work_id': work_id, 'summary': text, 'char_count': len(text),
        'approval': 'NOT_EVALUATED', 'next_skill_auto_invoked': False,
    }


def resume_record(project: Path | str, record: dict, kit: Path | str | None = None) -> dict:
    if not isinstance(record, dict):
        raise ValueError('Record must be an object')
    raw_sources = record.get('material_sources', record.get('sources', record.get('artifact_refs', [])))
    entries = []
    for source in raw_sources:
        digest = source.get('revision_or_digest', source.get('digest', source.get('sha256', 'UNKNOWN')))
        if isinstance(digest, str) and re.fullmatch(r'[a-f0-9]{64}', digest):
            digest = 'sha256:' + digest
        entries.append(dict(source, path=source.get('path_or_uri', source.get('path', source.get('source'))), digest=digest))
    read = _source_reader(project)
    results, reused = [], []
    for item in entries:
        path, prev_digest = item.get('path'), item.get('digest', 'UNKNOWN')
        if not isinstance(path, str):
            raise ValueError('Invalid resume source reference')
        state, actual = 'UNKNOWN', 'UNKNOWN'
        try:
            _, actual = read(path)
            if isinstance(prev_digest, str) and DIGEST.fullmatch(prev_digest):
                state = 'CURRENT_AS_CHECKED' if prev_digest == actual else 'CHANGED'
        except (ValueError, OSError):
            state = 'MISSING' if not safe_file(project, path, False).is_file() else 'UNKNOWN'
        if state == 'CURRENT_AS_CHECKED':
            reused.append(path)
        results.append({'path': path, 'role': item.get('role'), 'observed_state': state,
                        'previous_digest': prev_digest, 'revision_or_digest': actual})
    snap = git_snapshot(project)
    recheck = any(r['observed_state'] != 'CURRENT_AS_CHECKED' for r in results) or not results or snap['working_tree'] != 'CLEAN'
    return {
        'schema': 'devflow-context-resume-v1', 'work_id': record.get('work_id', 'UNKNOWN'),
        'selected_skill': record.get('selected_skill', record.get('producing_skill', 'UNKNOWN')),
        'source_rechecks': results, 'reusable_source_refs': reused, 'source_snapshot': snap,
        'recheck_required': recheck,
        'status': 'REVIEW_REQUIRED' if recheck else 'LOCALLY_FRESH_AS_CHECKED',
    }


def embed_context_record(project: Path | str, work_id: str, artifact_rel: str, record: dict) -> dict:
    """CLI fence generator: insert or replace validated ```devflow-context-json``` in a Markdown artifact (2.3)."""
    from ..validators.context_records import CONTEXT_BLOCK, check_context_record
    base = Path(project).resolve()
    target = safe_file(base, artifact_rel, must_exist=True)
    if target.suffix.lower() != '.md':
        raise ValueError('Context record fence requires a Markdown artifact')
    findings = check_context_record(record, base, work_id, artifact_rel)
    errors = [msg for sev, msg in findings if sev == 'MUST_BLOCK']
    if errors:
        raise ValueError('Invalid context record: ' + '; '.join(errors))
    fence = '```devflow-context-json\n' + json.dumps(record, indent=2, ensure_ascii=False) + '\n```'
    text = target.read_text(encoding='utf-8')
    if CONTEXT_BLOCK.search(text):
        updated = CONTEXT_BLOCK.sub(lambda _: fence, text, count=1)
    else:
        updated = text.rstrip('\n') + '\n\n' + fence + '\n'
    target.write_text(updated, encoding='utf-8')
    return {'status': 'UPDATED', 'path': artifact_rel, 'work_id': work_id}


def prompt_layout(kit: Path | str, project: Path | str, skill: str, work_id: str) -> dict:
    """Maintainer-only diagnostic prompt-layer manifest (moved out of adopter CLI per 10.5)."""
    if not valid_identifier(work_id) or not SKILL.fullmatch(skill):
        raise ValueError('Invalid work/skill identifier')
    load_contract(kit, skill)
    installed = (Path(kit) / 'manifest.json').is_file()
    manifest = json.loads(safe_file(kit, 'manifest.json').read_text(encoding='utf-8')) if installed else None
    policies = []
    for name, load_hint in (('core-protocol.md', 'CORE_OPERATING_PROTOCOL'),
                            ('workflow-and-handoffs.md', 'RELEVANT_SECTIONS_ONLY'),
                            ('context-selection.md', 'RELEVANT_SECTIONS_ONLY')):
        relative = 'shared/' + name
        file = safe_file(kit, relative)
        raw = file.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        path = '.corebase-devflow/' + relative if installed else relative
        if installed and manifest['shared']['files'].get(path) != digest:
            raise ValueError('Managed shared policy changed: ' + path)
        policies.append({'kind': 'shared_policy', 'path': path, 'digest': 'sha256:' + digest,
                         'bytes': len(raw), 'load': load_hint})
    stable = []
    project_rules = Path(project).resolve() / 'AGENTS.md'
    if project_rules.is_file() and not project_rules.is_symlink():
        stable.append({'kind': 'project_rules', 'path': 'AGENTS.md',
                       'digest': _fingerprint(project, 'AGENTS.md'), 'load': 'IF_APPLICABLE'})
    locations = []
    if installed:
        for host, host_data in sorted(manifest.get('hosts', {}).items()):
            host_locs = []
            for suffix, kind in [('references/contract.json', 'selected_skill_contract'), ('SKILL.md', 'selected_skill_entry')]:
                rel = host + '/skills/' + skill + '/' + suffix
                cand = safe_file(project, rel, False)
                if cand.is_file():
                    fp = _fingerprint(project, rel)
                    if host_data.get('files', {}).get(rel) != fp.split(':', 1)[1]:
                        raise ValueError('Managed skill file changed: ' + rel)
                    host_locs.append((kind, rel, fp))
            if host_locs and len(host_locs) == 2:
                locations = host_locs
                break
    else:
        for suffix, kind in [('references/contract.json', 'selected_skill_contract'), ('SKILL.md', 'selected_skill_entry')]:
            rel = 'skills/' + skill + '/' + suffix
            f = Path(kit).resolve() / rel
            if f.is_file():
                locations.append((kind, rel, 'sha256:' + hashlib.sha256(f.read_bytes()).hexdigest()))
    if len(locations) != 2:
        raise ValueError('Complete validated selected-skill instructions required')
    stable.extend({'kind': k, 'path': p, 'digest': d, 'load': 'CURRENT_SKILL_ONLY'} for k, p, d in locations)
    return {
        'schema': 'devflow-prompt-layout-v1', 'work_id': work_id, 'selected_skill': skill,
        'provider': 'HOST_MANAGED',
        'ordered_layers': [
            {'layer': 'host_and_tool_instructions', 'ownership': 'HOST', 'stability': 'HOST_DEFINED'},
            {'layer': 'project_rules_and_current_skill', 'ownership': 'DEVFLOW_HOST_INTEGRATION',
             'stability': 'UNTIL_FILE_OR_SKILL_CHANGE', 'references': stable,
             'shared_policy_references': policies,
             'prefix_segments': [
                 {'scope': 'PROJECT', 'references': [r for r in stable if r['kind'] == 'project_rules']},
                 {'scope': 'CURRENT_SKILL', 'references': [r for r in stable if r['kind'] != 'project_rules']},
             ]},
            {'layer': 'current_work_and_selected_sources', 'ownership': 'TASK',
             'stability': 'DYNAMIC', 'references': [{'work_id': work_id, 'skill': skill}]},
        ],
        'context_budget': {'unit': 'bytes', 'retrieval_defaults': dict(DEFAULT_CONTEXT_LIMITS),
                           'skill_entry_target': 2048, 'mandatory_context_may_be_dropped': False,
                           'host_tokens': 'NOT_MEASURED'},
        'reuse_previous_skill_instructions': False, 'cache_hit': 'NOT_OBSERVABLE',
    }
