"""Check active Markdown references and the required 16 skill package contracts.

Historical archive documents are deliberately excluded: their references describe a
removed runtime and are not operational instructions.
"""
from __future__ import annotations

import sys
from pathlib import Path
_runtime_home = Path(__file__).resolve().parent.parent
for _folder in (_runtime_home, _runtime_home / 'validators', _runtime_home / 'context_harness'):
    sys.path.insert(0, str(_folder))

import re
import hashlib
import json
from pathlib import PurePosixPath
from urllib.parse import unquote
from common import PROJECT_DOCUMENTS, document_status


def reference_target(root, path, ref):
    """Check starter links in their installed layout, not the flat source folder."""
    import posixpath
    assets = Path(root) / 'workspace-assets/project-foundation'
    if path.parent == assets and path.name in PROJECT_DOCUMENTS:
        installed = PROJECT_DOCUMENTS[path.name][0]
        target = posixpath.normpath(posixpath.join(posixpath.dirname(installed), ref))
        sources = {destination: name for name, (destination, _) in PROJECT_DOCUMENTS.items()}
        if target in sources:
            return assets / sources[target]
        if target == 'AGENTS.md':
            return Path(root) / target
        # Unknown installed destinations cannot be validated against kit docs
        # or a coincidentally matching filename in the flat source folder.
        return None
    return path.parent / ref

REQUIRED_SKILLS = {
    'devflow-product-init', 'devflow-product-discover', 'devflow-product-define',
    'devflow-architecture-design', 'devflow-architecture-decision',
    'devflow-planning-roadmap', 'devflow-planning-milestone',
    'devflow-engineering-specify', 'devflow-engineering-design',
    'devflow-engineering-tests', 'devflow-development-tasks',
    'devflow-development-implement', 'devflow-quality-verify',
    'devflow-quality-release', 'devflow-system-knowledge', 'devflow-system-maintain',
}


def active_files(root):
    for base in ('README.md', 'AGENTS.md'):
        if (root / base).is_file():
            yield root / base
    for sub in ('docs', 'shared', 'skills', 'workspace-assets'):
        for p in sorted((root / sub).rglob('*.md')):
            if 'archive' not in p.relative_to(root).parts:
                yield p



def _contract_schema():
    shared = _runtime_home / 'shared'
    if not shared.is_dir():
        shared = _runtime_home.parent / 'shared'
    return json.loads((shared / 'skill-contract.schema.json').read_text(encoding='utf-8'))


def validate_contract(contract, skill, allowed=REQUIRED_SKILLS, *, _schema=None):
    """Use the shipped structural schema, then check skill-specific relationships.

    The shared interpreter supports only the schema subset shipped by this kit.
    Free-text applicability and model behavior remain outside validation.
    """
    from common import validate_structure
    try:
        validate_structure(contract, _contract_schema() if _schema is None else _schema, skill)
    except ValueError as exc:
        return [str(exc)]
    errors = []
    def error(message):
        errors.append(skill + ': ' + message)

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

SKILL_ID = re.compile(r'^devflow-[a-z]+(?:-[a-z]+)+$')

def load_contract(kit,skill):
    from context_sources import safe_file
    from common import bounded_json, bounded_read, json_object
    if not isinstance(skill,str) or not SKILL_ID.fullmatch(skill): raise ValueError('Invalid skill name')
    path=safe_file(kit, 'skills/' + skill + '/references/contract.json', False)
    observed_raw = None
    if (Path(kit) / 'manifest.json').is_file():
        manifest = bounded_json(safe_file(kit, 'manifest.json'))
        if manifest.get('schema') != 2 or not isinstance(manifest.get('hosts'), dict):
            raise ValueError('Invalid installed harness manifest')
        project = Path(kit).resolve().parent
        candidates = []
        def identity(candidate):
            stat = candidate.stat()
            return stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns
        for host in sorted(manifest['hosts']):
            # Only manifest-registered hosts are eligible; never follow symlinks.
            candidate = safe_file(project, host + '/skills/' + skill + '/references/contract.json', must_exist=False)
            if candidate.is_file():
                if candidate.stat().st_size > 262144:
                    raise ValueError('Installed skill contract exceeds size limit')
                relative = candidate.relative_to(project).as_posix()
                expected = manifest['hosts'][host].get('files', {}).get(relative)
                before = identity(candidate)
                raw = bounded_read(candidate, 262145)
                if len(raw) > 262144:
                    raise ValueError('Installed skill contract exceeds size limit')
                fingerprint = hashlib.sha256(raw).hexdigest()
                if fingerprint != expected:
                    raise ValueError('Installed skill contract differs from managed digest: ' + relative)
                candidates.append((candidate, fingerprint, raw, before))
        if candidates:
            for candidate, _, _, before in candidates:
                safe_file(project, candidate.relative_to(project).as_posix())
                if identity(candidate) != before:
                    raise ValueError('Installed skill contract changed during loading: ' + skill)
            digests = {item[1] for item in candidates}
            if len(digests) != 1:
                raise ValueError('Installed hosts have mismatched skill contracts: '+skill)
            path, _, observed_raw, _ = candidates[0]
        else:
            raise ValueError('No registered host provides the selected skill contract')
    if not path.is_file(): raise ValueError('Unknown or unavailable selected skill: '+skill)
    if path.is_symlink() or path.stat().st_size > 262144:
        raise ValueError('Unsafe or oversized skill contract')
    data = json_object(observed_raw) if observed_raw is not None else bounded_json(path)
    if data.get('skill')!=skill or data.get('invocation')!={'mode':'manual','auto_next':False}:
        raise ValueError('Skill contract is not a valid manual-only contract')
    errors = validate_contract(data, skill)
    if errors:
        raise ValueError('Invalid skill contract: ' + '; '.join(errors))
    return data


def check(root):
    root = Path(root)
    failures = []
    assets = root / 'workspace-assets/project-foundation'
    if assets.is_dir():
        actual_templates = {p.name for p in assets.glob('*.md')}
        if actual_templates != set(PROJECT_DOCUMENTS):
            failures.append('Project foundation template inventory differs from installed mapping')
        for name, (_, owner) in PROJECT_DOCUMENTS.items():
            source = assets / name
            if not source.is_file() or source.is_symlink():
                failures.append('Missing or unsafe project foundation template: ' + name)
                continue
            content = source.read_text(encoding='utf-8')
            if document_status(content) != 'NOT_STARTED' or 'Owner: ' + owner not in content:
                failures.append('Project foundation status or owner mismatch: ' + name)
            if 'Approval: NOT_APPROVED' not in content or '## Purpose and maintenance' not in content:
                failures.append('Project foundation review guidance missing: ' + name)
    schema = _contract_schema()
    actual = {p.parent.name for p in (root / 'skills').glob('*/SKILL.md')}
    if actual != REQUIRED_SKILLS:
        failures.append('Skill catalog mismatch. Missing: {} Extra: {}'.format(
            sorted(REQUIRED_SKILLS - actual), sorted(actual - REQUIRED_SKILLS)))
    if not (root / "shared/skill-contract.schema.json").is_file():
        failures.append("Missing shared skill contract schema")
    for skill in sorted(REQUIRED_SKILLS):
        folder = root / 'skills' / skill
        for relative in ('SKILL.md', 'references/procedure.md', 'references/quality-checklist.md'):
            if not (folder / relative).is_file():
                failures.append(skill + ': missing ' + relative)
        templates = sorted(p for p in (folder / 'templates').iterdir() if p.suffix in ('.md', '.json', '.yaml'))
        expected_template_count = 2 if skill in ('devflow-planning-milestone', 'devflow-quality-release') else 1
        if len(templates) != expected_template_count:
            failures.append(skill + ': expected {} template(s)'.format(expected_template_count))
        skill_file = folder / 'SKILL.md'
        if skill_file.is_file():
            skill_text = skill_file.read_text(encoding='utf-8')
            if not re.search(r'^name:\s*' + re.escape(skill) + r'\s*$', skill_text, re.M):
                failures.append(skill + ': frontmatter name does not match folder')
            # Explicit user preference: do not restore optional host policy metadata.
            # Manual-only is checked in the JSON contract and skill procedure.
            if re.search(r'^disable-model-invocation:\s*false\s*$', skill_text, re.M):
                failures.append(skill + ': frontmatter explicitly allows implicit invocation')
            if len(skill_text.encode('utf-8')) > 2048:
                failures.append(skill + ': SKILL.md exceeds 2048-byte entry budget')
            if '.corebase-devflow/shared/workflow-and-handoffs.md' not in skill_text:
                failures.append(skill + ': missing shared invocation protocol reference')
            if 'references/contract.json' not in skill_text:
                failures.append(skill + ': SKILL.md must reference its contract')
            if re.search(r'(?i)do not run the next skill automatically unless|user-authorized end-to-end task',skill_text):
                failures.append(skill + ': legacy chaining exception remains')
        contract_file = folder / 'references/contract.json'
        if not contract_file.is_file():
            failures.append(skill + ': missing references/contract.json')
        else:
            try:
                contract_data = json.loads(contract_file.read_text(encoding='utf-8'))
                failures.extend(validate_contract(contract_data, skill, _schema=schema))
            except (ValueError, UnicodeError) as exc:
                failures.append(skill + ': invalid contract JSON: ' + str(exc))
        # Host files removed by the user are intentionally not required or generated.
    for path in active_files(root):
        content = path.read_text(encoding='utf-8')
        refs = re.findall(r'\[[^\]]*\]\((<[^>]+>|[^)]+)\)', content)
        if path.name == 'SKILL.md':
            refs.extend(re.findall(r'`((?:references/|templates/|../../shared/)[^`]+)`', content))
        for raw in refs:
            ref = unquote(raw.strip('<>').split('#')[0].strip())
            if not ref or '://' in ref or ref.startswith(('mailto:', '{{')):
                continue
            # Targets with fragments remain valid even when no fragment supplied.
            target = reference_target(root, path, ref)
            if target is None or not target.exists():
                failures.append('{}: broken reference {}'.format(path.relative_to(root), ref))
        # Catch removed runtime calls when they appear inside executable bash fences.
        for block in re.findall(r'```(?:bash|sh|shell|console)\s*\n(.*?)\n```', content, re.S):
            if re.search(r'\b(?:specharness|python(?:3)? -m specharness)\s+(?:compile|invalidate|gate|audit|run-check|init)\b', block):
                failures.append('{}: active removed runtime command'.format(path.relative_to(root)))
    return failures


def main():
    root = Path(__file__).resolve().parents[2]
    failures = check(root)
    for failure in failures:
        print(failure)
    print('Package documentation and skill contracts: ' + ('FAIL' if failures else 'PASS'))
    return int(bool(failures))


if __name__ == '__main__':
    raise SystemExit(main())
