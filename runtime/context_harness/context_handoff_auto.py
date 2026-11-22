"""Derived, non-authoritative cross-skill handoff receipts (Python 3.9+).

Never infers approval, a live model's context, or an executed skill. A receipt is
created explicitly by the producing skill's host after producing the artifact.
"""
import hashlib
import json
import os
import re
import tempfile
from pathlib import Path
from context_sources import safe_file, MAX_SOURCE_BYTES, DEFAULT_LIMITS
from context_reuse import reuse_plan
from check_contracts import load_contract

WORK = re.compile(r'^[A-Za-z0-9][A-Za-z0-9_-]{0,79}$')
SKILL = re.compile(r'^devflow-[a-z0-9-]+$')
# Explicit, conservative semantic mappings; never match roles by fuzzy text.
ROLE_PATHS = {
    'work_requirements': 'requirements.md',
    'acceptance_criteria': 'requirements.md',
    'work_design': 'technical-design.md',
    'technical_design': 'technical-design.md',
    'relevant_design': 'technical-design.md',
    'test_specification': 'test-specification.md',
    'planned_tests': 'test-specification.md',
    'implementation_tasks': 'implementation-tasks.yaml',
    'existing_plan': 'implementation-tasks.yaml',
}


def _work_folder(project, work_id):
    parent = Path(project).resolve() / 'artifacts'
    if not parent.is_dir():
        raise ValueError('artifacts/ directory absent; supply a valid project')
    matches = [p for p in parent.iterdir() if p.is_dir() and
               (p.name == work_id or p.name.startswith(work_id + '-')) and not p.is_symlink()]
    if len(matches) != 1:
        raise ValueError('Expected exactly one existing work directory matching ' + work_id)
    return matches[0].relative_to(Path(project).resolve()).as_posix()


def _fingerprint(project, path):
    source = safe_file(project, path)
    if source.stat().st_size > MAX_SOURCE_BYTES:
        raise ValueError('Handoff source is larger than bounded file size: ' + path)
    from common import bounded_read
    raw = bounded_read(source, MAX_SOURCE_BYTES + 1)
    if len(raw) > MAX_SOURCE_BYTES:
        raise ValueError('Handoff source grew beyond bounded file size: ' + path)
    return 'sha256:' + hashlib.sha256(raw).hexdigest()


def _receipt_path(project, work_id, skill):
    if not WORK.fullmatch(work_id) or not SKILL.fullmatch(skill):
        raise ValueError('Invalid work/skill identifier')
    root = Path(project).resolve()
    return root / '.corebase-devflow' / 'cache' / 'handoffs' / work_id / (skill + '.json')


def create_handoff(kit, project, skill, work_id, paths=None, source_plan=None, persist=True):
    """Collect only observed file identities; sources are carried forward as references.

    Output paths are matched against the selected skill's contract; no approvals
    or success claims are inferred from file existence.
    """
    if not WORK.fullmatch(work_id) or not SKILL.fullmatch(skill):
        raise ValueError('Invalid work/skill identifier')
    contract = load_contract(kit, skill)
    folder = _work_folder(project, work_id)
    allowed = [out['default_path'].replace('{work-id-and-name}', folder.split('/')[-1])
               for out in contract['outputs'] if out.get('default_path')]
    paths = paths or [p for p in allowed if safe_file(project, p, False).is_file()]
    if not paths or len(paths) > 16:
        raise ValueError('No output artifact found. Complete the skill artifact before handoff preparation')
    artifacts = []
    for path in paths:
        if path not in allowed:
            raise ValueError('Output path not declared by selected skill contract: ' + path)
        artifacts.append({'path': path, 'digest': _fingerprint(project, path)})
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
            # Never label newly observed bytes as the revision used by the producing skill.
            observed = item.get('revision_or_digest', item.get('digest', 'UNKNOWN'))
            current = _fingerprint(project, path)
            if observed != 'UNKNOWN' and observed != current:
                raise ValueError('Source changed since producing plan: ' + path)
            sources.append({'path': path, 'role': role, 'digest': observed,
                            'observed_state': item.get('status', 'UNKNOWN')})
        if len(sources) > 128:
            raise ValueError('Too many material sources')
    result = {'schema': 'devflow-auto-handoff-v1', 'work_id': work_id,
              'producing_skill': skill, 'artifact_refs': artifacts, 'source_refs': sources,
              'output_status': 'OBSERVED_FILES_ONLY', 'approval': 'NOT_INFERRED',
              'semantic_sufficiency': 'NOT_EVALUATED', 'execution_evidence': 'NOT_INFERRED',
              'next_skill_auto_invoked': False, 'storage': 'DERIVED_NON_AUTHORITATIVE'}
    if persist:
        target = _receipt_path(project, work_id, skill)
        root = Path(project).resolve()
        relative = target.relative_to(root)
        cursor = root
        for part in relative.parts:
            cursor = cursor / part
            if cursor.is_symlink():
                raise ValueError('Symlink in receipt destination')
        target.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(result, sort_keys=True, separators=(',', ':')).encode()
        fd, temp = tempfile.mkstemp(dir=target.parent, prefix='.handoff-', suffix='.tmp')
        try:
            with os.fdopen(fd, 'wb') as file:
                file.write(payload); file.flush(); os.fsync(file.fileno())
            os.replace(temp, target)
        finally:
            if os.path.exists(temp): os.unlink(temp)
    return result


def _read_receipt(project, work_id, from_skill):
    target = _receipt_path(project, work_id, from_skill)
    root = Path(project).resolve()
    for parent in (target, *target.parents):
        if parent == root: break
        if parent.is_symlink(): raise ValueError('Symlink in receipt path')
    if not target.is_file() or target.stat().st_size > 65536:
        raise ValueError('No readable derived handoff for selected producing skill')
    data = json.loads(target.read_text(encoding='utf-8'))
    if data.get('schema') != 'devflow-auto-handoff-v1' or data.get('work_id') != work_id or data.get('producing_skill') != from_skill:
        raise ValueError('Handoff identity or schema mismatch')
    return data


def auto_reuse(kit, project, work_id, next_skill, from_skill, not_applicable=(), source_bindings=(),
               host_context=None, objective=None):
    """Bind known artifact roles explicitly; unknown conditionals remain BLOCKED.

    Host context is only advisory: the runtime cannot inspect live model memory.
    """
    receipt = _read_receipt(project, work_id, from_skill) if from_skill is not None else {"artifact_refs": [], "source_refs": []}
    contract = load_contract(kit, next_skill)
    declared = {entry['id']: entry for entry in contract['inputs']}
    folder = _work_folder(project, work_id)
    bindings = {}
    for role in not_applicable:
        if role not in declared or declared[role]['necessity'] == 'required':
            raise ValueError('Cannot exclude required/undeclared role: ' + role)
        bindings[role] = {'applicable': False, 'reason': 'Explicit declaration by invoking host/user'}
    refs = []
    # Carry forward explicit matching roles only; never infer role equivalence.
    for item in receipt.get('source_refs', []):
        if item.get('role') in declared and item.get('role') not in bindings:
            refs.append(item)
    observed = {a['path']: a['digest'] for a in receipt['artifact_refs']}
    for role, filename in ROLE_PATHS.items():
        if role not in declared or role in bindings:
            continue
        # In fresh mode, discover required artifact roles only. The host must
        # explicitly bind/exclude conditional roles; existence is not applicability.
        if from_skill is None and declared[role]['necessity'] != 'required':
            continue
        path = folder + '/' + filename
        # Only reuse if observed in the previous handoff, or if the current path
        # is required but unobserved (in which case it must be freshly read).
        if path in observed:
            if not any(r['role'] == role and r['path'] == path for r in refs):
                refs.append({'role': role, 'path': path, 'digest': observed[path]})
        elif safe_file(project, path, False).is_file():
            bindings[role] = {'paths': [path], 'applicable': True}
    for item in source_bindings:
        if '=' not in item:
            raise ValueError('Expected --source role=relative/path')
        role, path = item.split('=', 1)
        if role not in declared or bindings.get(role, {}).get('applicable') is False:
            raise ValueError('Undeclared or excluded source role: ' + role)
        safe_file(project, path, False)
        choice = bindings.setdefault(role, {'paths': [], 'applicable': True})
        if path not in choice['paths']:
            choice['paths'].append(path)
    outcome = reuse_plan(kit, project, next_skill, work_id,
                         {'handoff': {'work_id': work_id, 'producing_skill': from_skill, 'source_refs': refs},
                          'bindings': bindings, 'objective': objective})
    # Never treat the host's statement as proof of actual context retention.
    outcome['conversation_reuse'] = {'mode': 'REPOSITORY_REFERENCES_DEFAULT',
        'host_assertion': 'NOT_PROVIDED' if host_context is None else 'UNVERIFIED_HOST_ASSERTION',
        'verified_model_context': False, 'may_suppress_required_retrieval': False}
    outcome['prompt_cache'] = {'owner': 'HOST_PROVIDER', 'cache_hit': 'UNKNOWN',
        'guidance': 'Keep reusable rules stable and early; put changing work and excerpts late. Host determines actual prompt structure.'}
    outcome['auto_handoff_source'] = from_skill
    outcome['context_origin'] = 'FRESH_CONTRACT_RESOLUTION' if from_skill is None else 'DERIVED_HANDOFF'
    return outcome


def prompt_layout(kit, project, skill, work_id):
    """Return a provider-neutral prompt ordering *plan*, not a provider cache API.

    Instructions live in host-managed prefixes when possible; never preload a
    previous skill's procedure or copy task-specific data into the stable part.
    """
    if not WORK.fullmatch(work_id) or not SKILL.fullmatch(skill):
        raise ValueError('Invalid work/skill identifier')
    contract = load_contract(kit, skill)
    stable = []
    # Shared policies are stable across skill changes. Reference metadata only;
    # consumers retrieve relevant sections rather than loading whole files.
    installed = (Path(kit) / 'manifest.json').is_file()
    manifest = json.loads(safe_file(kit, 'manifest.json').read_text(encoding='utf-8')) if installed else None
    policies = []
    for name in ('workflow-and-handoffs.md', 'context-selection.md'):
        relative = 'shared/' + name
        file = safe_file(kit, relative)
        if file.stat().st_size > MAX_SOURCE_BYTES:
            raise ValueError('Shared policy exceeds bounded size: ' + name)
        raw = file.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        path = '.corebase-devflow/' + relative if installed else relative
        if installed and manifest['shared']['files'].get(path) != digest:
            raise ValueError('Managed shared policy changed: ' + path)
        policies.append({'kind': 'shared_policy', 'path': path,
                         'digest': 'sha256:' + digest, 'bytes': len(raw),
                         'load': 'RELEVANT_SECTIONS_ONLY'})
    project_rules = Path(project).resolve() / 'AGENTS.md'
    if project_rules.is_file() and not project_rules.is_symlink():
        stable.append({'kind': 'project_rules', 'path': 'AGENTS.md',
                       'digest': _fingerprint(project, 'AGENTS.md'), 'load': 'IF_APPLICABLE'})
    # Installed skills live under registered host roots, not inside the
    # installed .corebase-devflow runtime. Prefer a manifest-registered host;
    # validate the observed file against the managed digest before suggesting it.
    locations = []
    install_manifest = Path(kit).resolve() / 'manifest.json'
    if install_manifest.is_file():
        if install_manifest.stat().st_size > 262144:
            raise ValueError('Manifest exceeds bounded size')
        manifest = json.loads(install_manifest.read_text(encoding='utf-8'))
        for host, host_data in sorted(manifest.get('hosts', {}).items()):
            host_locations = []
            for suffix, kind in [('references/contract.json','selected_skill_contract'), ('SKILL.md','selected_skill_entry')]:
                relative = host + '/skills/' + skill + '/' + suffix
                candidate = safe_file(project, relative, False)
                if candidate.is_file():
                    fingerprint = _fingerprint(project, relative)
                    if host_data.get('files', {}).get(relative) != fingerprint.split(':',1)[1]:
                        raise ValueError('Managed skill file changed: ' + relative)
                    host_locations.append((kind, relative, fingerprint))
            if host_locations and len(host_locations) != 2:
                raise ValueError('Incomplete managed selected-skill instructions: ' + host)
            if host_locations:
                locations = host_locations
                break
    else:
        for suffix, kind in [('references/contract.json','selected_skill_contract'), ('SKILL.md','selected_skill_entry')]:
            relative = 'skills/' + skill + '/' + suffix
            file = Path(kit).resolve() / relative
            if file.is_file():
                data = file.read_bytes()
                locations.append((kind, relative, 'sha256:' + hashlib.sha256(data).hexdigest()))
    if len(locations) != 2:
        raise ValueError('Complete validated selected-skill instructions required')
    stable.extend({'kind': kind, 'path': path, 'digest': digest,
                   'load': 'CURRENT_SKILL_ONLY'} for kind,path,digest in locations)
    return {'schema': 'devflow-prompt-layout-v1', 'work_id': work_id,
            'selected_skill': skill, 'provider': 'HOST_MANAGED',
            'ordered_layers': [
                {'layer': 'host_and_tool_instructions', 'ownership': 'HOST', 'stability': 'HOST_DEFINED'},
                {'layer': 'project_rules_and_current_skill', 'ownership': 'DEVFLOW_HOST_INTEGRATION',
                 'stability': 'UNTIL_FILE_OR_SKILL_CHANGE', 'references': stable,
                 'shared_policy_references': policies,
                 'prefix_segments': [
                     {'scope': 'PROJECT', 'references': [r for r in stable if r['kind'] == 'project_rules']},
                     {'scope': 'CURRENT_SKILL', 'references': [r for r in stable if r['kind'] != 'project_rules']}]},
                {'layer': 'current_work_and_selected_sources', 'ownership': 'TASK',
                 'stability': 'DYNAMIC', 'references': [{'work_id': work_id, 'skill': skill}]}],
            'context_budget': {'unit': 'bytes', 'retrieval_defaults': dict(DEFAULT_LIMITS),
                               'skill_entry_target': 2048, 'mandatory_context_may_be_dropped': False,
                               'host_tokens': 'NOT_MEASURED'},
            'reuse_previous_skill_instructions': False, 'cache_hit': 'NOT_OBSERVABLE',
            'cache_control': 'NO_PROVIDER_API_IN_DEVFLOW',
            'recommendation': 'Use stable ordering when the host permits it; observe actual cache tokens through host telemetry.'}
