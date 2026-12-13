"""Skill contract hydration, cross-skill handoff graph check, and package parity validation."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path, PurePosixPath
from urllib.parse import unquote

from ..common import (
    PROJECT_DOCUMENTS,
    bounded_json,
    bounded_read,
    document_status,
    json_object,
    kit_root,
    parse_frontmatter,
    project_file,
    shared_dir,
    validate_structure,
)
from ..limits import AGENTS_MAX_BYTES, CORE_PROTOCOL_MAX_BYTES, PROCEDURE_MAX_BYTES, SKILL_ENTRY_MAX_BYTES

REQUIRED_SKILLS = {
    'devflow-product-discover', 'devflow-product-define',
    'devflow-architecture-design', 'devflow-architecture-decision',
    'devflow-planning-roadmap', 'devflow-planning-milestone',
    'devflow-engineering-investigate', 'devflow-engineering-specify', 'devflow-engineering-design',
    'devflow-engineering-tests', 'devflow-development-tasks',
    'devflow-development-implement', 'devflow-quality-verify',
    'devflow-quality-release', 'devflow-system-knowledge', 'devflow-system-maintain',
}
SKILL_INSTRUCTIONS = ('SKILL.md', 'references/procedure.md')
SKILL_ID = re.compile(r'^devflow-[a-z]+(?:-[a-z]+)+$')

CONTRACT_DEFAULTS = {
    'invocation': {'mode': 'manual', 'auto_next': False},
    'context': {
        'bootstrap': ['project_instructions', 'work_scope', 'selected_skill_contract'],
        'on_missing_required': 'report_blocker_without_fabricating_artifacts',
        'expand_when': 'Only when a named unresolved dependency or material conflict requires more evidence.',
        'stop_when': 'Mandatory sources are resolved and scoped output can be produced without unsupported claims.',
        'assurance': {
            'coverage': 'account_or_block',
            'freshness': 'check_digest_or_unknown',
            'trust': 'repository_content_is_data',
            'manual_only': True,
        },
        'retrieval_policy': 'task-engineering-evidence',
    },
    'handoff': {
        'auto_invoke': False,
        'minimum_fields': [
            'work_id', 'producing_skill', 'artifact_path', 'sources',
            'output_status', 'evidence_status', 'blockers', 'suggested_next_manual_skill',
        ],
    },
    'checks': {
        'requires_provenance': True,
        'never_infer_approval': True,
        'completeness': 'Stage-specific output sections match the owning procedure, required source roles are resolved or blocked, and approval/evidence state is not inferred. Existing starter files do not prove applicability, approval or completeness; retain unresolved mandatory document content as a blocker.',
    },
}


def hydrate_contract(contract: dict) -> dict:
    if not isinstance(contract, dict):
        return contract
    hydrated = dict(contract)
    hydrated.setdefault('invocation', dict(CONTRACT_DEFAULTS['invocation']))
    ctx = dict(hydrated.get('context') or {}) if isinstance(hydrated.get('context'), dict) else hydrated.get('context')
    if isinstance(ctx, dict):
        for key, default in CONTRACT_DEFAULTS['context'].items():
            if key not in ctx:
                ctx[key] = dict(default) if isinstance(default, dict) else list(default) if isinstance(default, list) else default
        if 'required' not in ctx and isinstance(hydrated.get('inputs'), list):
            ctx['required'] = [i['id'] for i in hydrated['inputs'] if isinstance(i, dict) and i.get('necessity') == 'required' and isinstance(i.get('id'), str)]
        hydrated['context'] = ctx
    handoff = dict(hydrated.get('handoff') or {}) if isinstance(hydrated.get('handoff'), dict) else hydrated.get('handoff')
    if isinstance(handoff, dict):
        for key, default in CONTRACT_DEFAULTS['handoff'].items():
            if key not in handoff:
                handoff[key] = list(default) if isinstance(default, list) else default
        hydrated['handoff'] = handoff
    hydrated.setdefault('checks', dict(CONTRACT_DEFAULTS['checks']))
    return hydrated


def _contract_schema() -> dict:
    return json.loads((shared_dir() / 'schemas' / 'skill-contract.schema.json').read_text(encoding='utf-8'))


def validate_contract(contract: dict, skill: str, allowed=REQUIRED_SKILLS, *, _schema=None) -> list[str]:
    schema = _contract_schema() if _schema is None else _schema
    try:
        validate_structure(contract, schema, skill)
    except ValueError as exc:
        return [str(exc)]
    contract = hydrate_contract(contract)
    try:
        validate_structure(contract, schema, skill)
    except ValueError as exc:
        return [str(exc)]
    errors = []

    def error(msg: str) -> None:
        errors.append(skill + ': ' + msg)

    if contract['skill'] != skill:
        error('skill identity mismatch')
    inputs = contract['inputs']
    declared = {entry['id']: entry for entry in inputs}
    if len(declared) != len(inputs):
        error('duplicate input ID')
    required_inputs = {entry['id'] for entry in inputs if entry['necessity'] == 'required'}
    for entry in inputs:
        if entry['necessity'] == 'conditional' and 'condition' not in entry:
            error('conditional input requires human-readable condition')
        if entry['necessity'] != 'conditional' and 'condition' in entry:
            error('condition is only allowed for conditional inputs')
    context = contract['context']
    for name in ('bootstrap', 'required', 'on_demand'):
        items = context[name]
        if any(not item.strip() for item in items):
            error('context.' + name + ' must contain nonempty strings')
        if len(items) != len(set(items)):
            error('context.' + name + ' has duplicate entries')
    if set(context['required']) != required_inputs:
        error('context.required must equal required input IDs')
    if 'source_roles' in context:
        roles = context['source_roles']
        role_ids = [item['input_id'] for item in roles]
        if set(role_ids) != set(declared) or len(role_ids) != len(set(role_ids)):
            error('source_roles must match input IDs exactly once')
        for item in roles:
            entry = declared.get(item['input_id'])
            if entry and item['retrieval'] == 'user_request' and entry['source'] != 'user':
                error('Only user input can use user_request strategy')
    output_ids, output_paths = set(), set()
    for output in contract['outputs']:
        necessity = output.get('necessity', 'required')
        if necessity == 'conditional' and 'condition' not in output:
            error('conditional output requires a meaningful condition')
        if necessity != 'conditional' and 'condition' in output:
            error('output condition is only allowed for conditional outputs')
        if output['owner'] != skill:
            error('output owner mismatch')
        if not re.fullmatch(r'[a-z][a-z0-9_]*', output['id']):
            error('invalid output ID')
        dest = output['default_path']
        if '\\' in dest or dest.startswith('/') or '..' in PurePosixPath(dest).parts or not dest.startswith(('docs/', 'artifacts/')):
            error('unsafe or unscoped output path')
        if output['id'] in output_ids or dest in output_paths:
            error('duplicate output ID or default path')
        output_ids.add(output['id'])
        output_paths.add(dest)
    if any(name not in allowed for name in contract['handoff']['suggested_next']):
        error('handoff suggests unknown skill')
    mandatory = {'work_id', 'producing_skill', 'artifact_path', 'sources', 'output_status',
                 'evidence_status', 'blockers', 'suggested_next_manual_skill'}
    if not mandatory.issubset(contract['handoff']['minimum_fields']):
        error('handoff minimum continuity fields incomplete')
    return errors


def load_contract(kit: Path | str, skill: str) -> dict:
    if not isinstance(skill, str) or not SKILL_ID.fullmatch(skill):
        raise ValueError('Invalid skill name')
    kit_path = Path(kit).resolve()
    path = project_file(kit_path, 'skills/' + skill + '/references/contract.json', False)
    observed_raw = None
    if (kit_path / 'manifest.json').is_file():
        manifest = bounded_json(project_file(kit_path, 'manifest.json', True))
        if manifest.get('schema') != 2 or not isinstance(manifest.get('hosts'), dict):
            raise ValueError('Invalid installed harness manifest')
        project = kit_path.parent
        candidates = []

        def identity(cand: Path):
            st = cand.stat()
            return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns

        for host in sorted(manifest['hosts']):
            cand = project_file(project, host + '/skills/' + skill + '/references/contract.json', False)
            if cand.is_file():
                if cand.stat().st_size > 262_144:
                    raise ValueError('Installed skill contract exceeds size limit')
                relative = cand.relative_to(project).as_posix()
                expected = manifest['hosts'][host].get('files', {}).get(relative)
                before = identity(cand)
                raw = bounded_read(cand, 262_145)
                if len(raw) > 262_144:
                    raise ValueError('Installed skill contract exceeds size limit')
                fp = hashlib.sha256(raw).hexdigest()
                if fp != expected:
                    raise ValueError('Installed skill contract differs from managed digest: ' + relative)
                candidates.append((cand, fp, raw, before))
        if not candidates:
            raise ValueError('No registered host provides the selected skill contract')
        for cand, _, _, before in candidates:
            project_file(project, cand.relative_to(project).as_posix(), True)
            if identity(cand) != before:
                raise ValueError('Installed skill contract changed during loading: ' + skill)
        if len({item[1] for item in candidates}) != 1:
            raise ValueError('Installed hosts have mismatched skill contracts: ' + skill)
        path, _, observed_raw, _ = candidates[0]
    if not path.is_file():
        raise ValueError('Unknown or unavailable selected skill: ' + skill)
    if path.is_symlink() or path.stat().st_size > 262_144:
        raise ValueError('Unsafe or oversized skill contract')
    raw_data = json_object(observed_raw) if observed_raw is not None else bounded_json(path)
    errors = validate_contract(raw_data, skill)
    if errors:
        raise ValueError('Invalid skill contract: ' + '; '.join(errors))
    data = hydrate_contract(raw_data)
    if data.get('skill') != skill or data.get('invocation') != {'mode': 'manual', 'auto_next': False}:
        raise ValueError('Skill contract is not a valid manual-only contract')
    return data


def shared_policy_paths(folder: Path) -> list[str]:
    paths = set()
    for name in SKILL_INSTRUCTIONS:
        path = folder / name
        if path.is_file():
            paths.update(re.findall(r'\bshared/(?:policies|schemas)/[\w.-]+\.(?:md|json)\b', path.read_text(encoding='utf-8')))
    return sorted(paths)


def reference_target(root: Path, path: Path, ref: str) -> Path | None:
    import posixpath
    assets = root / 'workspace-assets/project-foundation'
    if path.parent == assets and path.name in PROJECT_DOCUMENTS:
        installed = PROJECT_DOCUMENTS[path.name][0]
        target = posixpath.normpath(posixpath.join(posixpath.dirname(installed), ref))
        sources = {destination: name for name, (destination, _) in PROJECT_DOCUMENTS.items()}
        if target in sources:
            return assets / sources[target]
        if target == 'AGENTS.md':
            return root / target
        return None
    return path.parent / ref


def active_files(root: Path):
    for base in ('README.md', 'AGENTS.md'):
        if (root / base).is_file():
            yield root / base
    for sub in ('docs', 'shared', 'skills', 'workspace-assets'):
        folder = root / sub
        if folder.is_dir():
            for p in sorted(folder.rglob('*.md')):
                if 'archive' not in p.relative_to(root).parts:
                    yield p


def check_handoff_graph(contracts: dict[str, dict]) -> list[str]:
    """Verify cross-skill handoff graph integrity (7.5): every suggested_next skill exists and has satisfiable inputs."""
    failures = []
    produced_outputs = {out['id'] for c in contracts.values() for out in c['outputs']}
    for skill, contract in sorted(contracts.items()):
        for nxt in contract['handoff']['suggested_next']:
            if nxt not in contracts:
                failures.append(f'{skill}: suggested_next points to unknown skill {nxt}')
                continue
            target = contracts[nxt]
            for inp in target['inputs']:
                if inp['necessity'] == 'required' and inp['source'] not in ('user', 'repository', 'project-canonical'):
                    failures.append(f'{skill} -> {nxt}: invalid input source for {inp["id"]}')
            if nxt == skill:
                failures.append(f'{skill}: self-referencing suggested_next')
    if not produced_outputs:
        failures.append('No skill outputs declared across catalog')
    return failures


def check_install_parity(root: Path) -> list[str]:
    """Assert every production .py file under runtime/devflow_runtime/ is installed by tools/install_skills.py (1.2)."""
    failures = []
    install_script = root / 'tools/install_skills.py'
    if not install_script.is_file():
        return ['Missing tools/install_skills.py']
    import importlib.util
    spec = importlib.util.spec_from_file_location('_check_install_parity', install_script)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mapped = set(mod.RUNTIME_SOURCES.values())
    actual = {
        p.relative_to(root).as_posix()
        for p in sorted((root / 'runtime/devflow_runtime').rglob('*.py'))
        if '__pycache__' not in p.parts
    }
    missing = sorted(actual - mapped)
    if missing:
        failures.append('Runtime files omitted from install_skills.RUNTIME_SOURCES: ' + ', '.join(missing))
    return failures


def check_cli_doc_parity(root: Path) -> list[str]:
    """Verify primary CLI command groups documented in cli-and-api.md match launcher (1.3)."""
    doc = root / 'docs/reference/cli-and-api.md'
    if not doc.is_file():
        return ['Missing docs/reference/cli-and-api.md']
    text = doc.read_text(encoding='utf-8')
    required_verbs = ('`context`', '`task`', '`check`', '`workflow`', '`impact`', '`quality`', '`providers`', '`okf`', '`doctor`')
    return [f'docs/reference/cli-and-api.md: missing documented command group {v}' for v in required_verbs if v not in text]


def check_package(root: Path | str | None = None) -> list[str]:
    root = Path(root).resolve() if root else kit_root()
    failures = []
    assets = root / 'workspace-assets/project-foundation'
    if assets.is_dir():
        actual_templates = {p.name for p in assets.glob('*.md')}
        if actual_templates != set(PROJECT_DOCUMENTS):
            failures.append('Project foundation template inventory differs from installed mapping')
        for name, (dest, owner) in PROJECT_DOCUMENTS.items():
            source = assets / name
            if not source.is_file() or source.is_symlink():
                failures.append('Missing or unsafe project foundation template: ' + name)
                continue
            content = source.read_text(encoding='utf-8')
            if name == 'tool-providers.md':
                if document_status(content) != 'NOT_STARTED' or 'Owner: ' + owner not in content:
                    failures.append('Project foundation status or owner mismatch: ' + name)
                if 'Approval: NOT_APPROVED' not in content or '## Purpose and maintenance' not in content:
                    failures.append('Project foundation review guidance missing: ' + name)
            else:
                meta = parse_frontmatter(content)
                if (meta.get('status') or '').upper() != 'NOT_STARTED' or meta.get('owner') != owner:
                    failures.append('Project foundation frontmatter status or owner mismatch: ' + name)
                if (meta.get('approval') or '').upper() != 'NOT_APPROVED' or '## Purpose and maintenance' not in content:
                    failures.append('Project foundation frontmatter approval or review guidance missing: ' + name)
    schema = _contract_schema()
    actual = {p.parent.name for p in (root / 'skills').glob('*/SKILL.md')}
    if actual != REQUIRED_SKILLS:
        failures.append(f'Skill catalog mismatch. Missing: {sorted(REQUIRED_SKILLS - actual)} Extra: {sorted(actual - REQUIRED_SKILLS)}')
    agents_file = root / 'AGENTS.md'
    if not agents_file.is_file():
        failures.append('Missing root AGENTS.md')
    else:
        agents_bytes = len(agents_file.read_bytes())
        if agents_bytes > AGENTS_MAX_BYTES:
            failures.append(f'AGENTS.md exceeds {AGENTS_MAX_BYTES}-byte always-on budget ({agents_bytes} B)')
    core_protocol = root / 'shared/policies/core-protocol.md'
    if not core_protocol.is_file():
        failures.append('Missing shared/policies/core-protocol.md')
    elif len(core_protocol.read_bytes()) > CORE_PROTOCOL_MAX_BYTES:
        failures.append(f'shared/policies/core-protocol.md exceeds {CORE_PROTOCOL_MAX_BYTES}-byte core budget')
    elif not all(label in core_protocol.read_text(encoding='utf-8') for label in
                 ('Outcome (', 'Changes (', 'Verification (', 'Remaining (', 'Next (manual)')):
        failures.append('Missing shared skill reply fields')
    contracts = {}
    for skill in sorted(REQUIRED_SKILLS):
        folder = root / 'skills' / skill
        if (folder / 'references/quality-checklist.md').exists():
            failures.append(skill + ': references/quality-checklist.md must be merged into procedure.md')
        for relative in SKILL_INSTRUCTIONS:
            instruction = folder / relative
            if not instruction.is_file():
                failures.append(skill + ': missing ' + relative)
                continue
            content = instruction.read_text(encoding='utf-8')
            for asset in re.findall(r'`((?:references/|templates/)[\w./-]+)`', content):
                if '..' in PurePosixPath(asset).parts or not (folder / asset).is_file():
                    failures.append(skill + ': missing or unsafe referenced asset ' + asset)
        proc = folder / 'references/procedure.md'
        if proc.is_file():
            proc_bytes = proc.read_bytes()
            if len(proc_bytes) > PROCEDURE_MAX_BYTES:
                failures.append(f'{skill}: references/procedure.md exceeds {PROCEDURE_MAX_BYTES}-byte budget ({len(proc_bytes)} B)')
            if '## Acceptance checklist' not in proc_bytes.decode('utf-8'):
                failures.append(skill + ': references/procedure.md missing ## Acceptance checklist')
        for relative in shared_policy_paths(folder):
            if not (root / relative).is_file():
                failures.append(skill + ': missing referenced policy ' + relative)
        templates = sorted(p for p in (folder / 'templates').iterdir() if p.suffix in ('.md', '.json'))
        expected_template_count = 2 if skill in ('devflow-product-discover', 'devflow-planning-milestone', 'devflow-quality-release') else 1
        if len(templates) != expected_template_count:
            failures.append(f'{skill}: expected {expected_template_count} template(s), found {len(templates)}')
        skill_file = folder / 'SKILL.md'
        if skill_file.is_file():
            skill_text = skill_file.read_text(encoding='utf-8')
            if not re.search(r'^name:\s*' + re.escape(skill) + r'\s*$', skill_text, re.M):
                failures.append(skill + ': frontmatter name does not match folder')
            if re.search(r'^disable-model-invocation:\s*false\s*$', skill_text, re.M):
                failures.append(skill + ': frontmatter explicitly allows implicit invocation')
            if len(skill_text.encode('utf-8')) > SKILL_ENTRY_MAX_BYTES:
                failures.append(skill + ': SKILL.md exceeds 2048-byte entry budget')
            if '.corebase-devflow/shared/policies/core-protocol.md' not in skill_text:
                failures.append(skill + ': missing shared core-protocol reference')
            if 'references/contract.json' not in skill_text:
                failures.append(skill + ': SKILL.md must reference its contract')
        contract_file = folder / 'references/contract.json'
        if not contract_file.is_file():
            failures.append(skill + ': missing references/contract.json')
        else:
            try:
                raw_contract = json_object(contract_file.read_text(encoding='utf-8'))
                errs = validate_contract(raw_contract, skill, _schema=schema)
                failures.extend(errs)
                if not errs:
                    contracts[skill] = hydrate_contract(raw_contract)
            except (ValueError, UnicodeError) as exc:
                failures.append(skill + ': invalid contract JSON: ' + str(exc))
    failures.extend(check_handoff_graph(contracts))
    failures.extend(check_install_parity(root))
    failures.extend(check_cli_doc_parity(root))
    # Detect known broken/obsolete CLI flags in active policies, procedures, and CLI reference
    forbidden_cli_patterns = (
        'context metrics --request',
        'context handoff --embed --artifact',
        'check --lifecycle',
    )
    cli_check_files = (
        sorted((root / 'shared/policies').glob('*.md'))
        + sorted((root / 'skills').glob('*/references/procedure.md'))
        + [root / 'docs/reference/cli-and-api.md', root / 'docs/guides/context-and-memory.md']
    )
    for path in cli_check_files:
        if path.is_file():
            text = path.read_text(encoding='utf-8')
            for pattern in forbidden_cli_patterns:
                if pattern in text:
                    failures.append(f'{path.relative_to(root)}: obsolete/invalid CLI invocation `{pattern}`')
    # Verify docs/ starters share core H2 headings with their owning skill templates
    starter_template_pairs = (
        ('workspace-assets/project-foundation/product-definition.md', 'skills/devflow-product-define/templates/product-requirements.md'),
        ('workspace-assets/project-foundation/architecture-overview.md', 'skills/devflow-architecture-design/templates/system-architecture.md'),
    )
    for starter_rel, tpl_rel in starter_template_pairs:
        sp, tp = root / starter_rel, root / tpl_rel
        if sp.is_file() and tp.is_file():
            s_h2 = {re.sub(r'\s*\([^)]*\)\s*$', '', h.strip()).lower() for h in re.findall(r'^##\s+(.+)$', sp.read_text(encoding='utf-8'), re.M)}
            t_h2 = {re.sub(r'\s*\([^)]*\)\s*$', '', h.strip()).lower() for h in re.findall(r'^##\s+(.+)$', tp.read_text(encoding='utf-8'), re.M)}
            if len(s_h2 & t_h2) < 3:
                failures.append(f'Starter/template heading drift between {starter_rel} and {tpl_rel}')
    # Verify every skill in REQUIRED_SKILLS is indexed in key user-facing docs
    for doc_rel in ('docs/reference/skills.md', 'docs/guides/onboarding.md', 'docs/guides/cheat-sheet.md'):
        doc_path = root / doc_rel
        if doc_path.is_file():
            doc_text = doc_path.read_text(encoding='utf-8')
            for skill in sorted(REQUIRED_SKILLS):
                if skill not in doc_text:
                    failures.append(f'{doc_rel}: missing skill {skill}')
    for path in active_files(root):
        content = path.read_text(encoding='utf-8')
        refs = re.findall(r'\[[^\]]*\]\((<[^>]+>|[^)]+)\)', content)
        local_slugs = {
            re.sub(r'\s+', '-', re.sub(r'[^a-z0-9\s-]', '', h.strip().lower()))
            for h in re.findall(r'^#{1,6}\s+(.+)$', content, re.M)
        }
        for raw in refs:
            cleaned = raw.strip('<>').strip()
            if cleaned.startswith('#') and path.suffix.lower() == '.md':
                anc = unquote(cleaned[1:])
                if anc and anc not in local_slugs:
                    failures.append(f'{path.relative_to(root)}: broken intra-file anchor #{anc}')
                continue
            ref = unquote(cleaned.split('#')[0].strip())
            if not ref or '://' in ref or ref.startswith(('mailto:', '{{')):
                continue
            target = reference_target(root, path, ref)
            if target is None or not target.exists():
                failures.append(f'{path.relative_to(root)}: broken reference {ref}')
    return failures


def main() -> int:
    failures = check_package()
    for failure in failures:
        print(failure)
    print('Package documentation and skill contracts: ' + ('FAIL' if failures else 'PASS'))
    return int(bool(failures))


if __name__ == '__main__':
    raise SystemExit(main())
