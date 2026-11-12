"""Check active Markdown references and the required 16 skill package contracts.

Historical archive documents are deliberately excluded: their references describe a
removed runtime and are not operational instructions.
"""
from __future__ import annotations

import re
import sys
import json
from pathlib import Path, PurePosixPath
from urllib.parse import unquote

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



def validate_contract(contract, skill, allowed=REQUIRED_SKILLS):
    """Validate the documented contract-schema subset, without a JSON Schema dependency.

    This is not an interpreter for conditions or a full draft-2020-12 validator.
    It validates closed field shapes, enums, identity, cross-references and paths.
    """
    errors = []
    def error(message):
        errors.append(skill + ': ' + message)
    def shape(obj, required, allowed_keys, label):
        if not isinstance(obj, dict):
            error(label + ' must be an object')
            return False
        if set(obj) - set(allowed_keys):
            error(label + ' has unknown fields: ' + ','.join(sorted(set(obj) - set(allowed_keys))))
        missing = set(required) - set(obj)
        if missing:
            error(label + ' missing: ' + ','.join(sorted(missing)))
        return not missing
    if not shape(contract, ('schema_version','skill','invocation','inputs','context','outputs','handoff','checks'),
            ('schema_version','skill','invocation','inputs','context','outputs','handoff','checks'), 'root'):
        return errors
    if contract['schema_version'] != '1' or contract['skill'] != skill:
        error('schema version or skill identity mismatch')
    invocation = contract['invocation']
    if shape(invocation, ('mode','auto_next'), ('mode','auto_next'), 'invocation'):
        if invocation['mode'] != 'manual' or invocation['auto_next'] is not False:
            error('invocation must be manual, auto_next=false')
    inputs = contract['inputs']
    seen = set()
    required_inputs = set()
    if not isinstance(inputs, list) or not inputs:
        error('inputs must be a nonempty list')
        inputs = []
    for index, entry in enumerate(inputs):
        label = 'inputs[{}]'.format(index)
        if not shape(entry, ('id','necessity','source'), ('id','necessity','source','condition'), label):
            continue
        identifier = entry['id']
        if not isinstance(identifier, str) or not re.fullmatch(r'[a-z][a-z0-9_]*', identifier):
            error(label + ': invalid identifier')
        elif identifier in seen:
            error(label + ': duplicate input ID ' + identifier)
        else:
            seen.add(identifier)
        necessity = entry['necessity']
        if not isinstance(necessity,str) or necessity not in ('required','conditional','optional'):
            error(label + ': invalid necessity')
        if not isinstance(entry['source'],str) or entry['source'] not in ('user','repository','project-canonical'):
            error(label + ': invalid source')
        if necessity == 'conditional' and (not isinstance(entry.get('condition'), str) or len(entry['condition'].strip()) < 3):
            error(label + ': conditional input requires human-readable condition')
        if necessity != 'conditional' and 'condition' in entry:
            error(label + ': condition is only allowed for conditional inputs')
        if necessity == 'required' and isinstance(identifier, str):
            required_inputs.add(identifier)
    context = contract['context']
    keys = ('bootstrap','required','on_demand','on_missing_required','expand_when','stop_when')
    if shape(context, keys, keys + ('source_roles','assurance'), 'context'):
        for name in ('bootstrap','required','on_demand'):
            items = context[name]
            if not isinstance(items, list) or (name != 'on_demand' and not items) or any(not isinstance(x,str) or not x.strip() for x in items):
                error('context.'+name+' must be a list of nonempty strings')
            elif len(items) != len(set(items)):
                error('context.'+name+' has duplicate entries')
        if isinstance(context['required'], list) and all(isinstance(i,str) for i in context['required']) and set(context['required']) != required_inputs:
            error('context.required must equal required input IDs')
        if context['on_missing_required'] != 'report_blocker_without_fabricating_artifacts':
            error('missing required context must block unsupported completion')
        for field in ('expand_when','stop_when'):
            if not isinstance(context[field], str) or len(context[field].strip()) < 10:
                error('context.'+field+' requires a meaningful rule')
    if 'source_roles' in context:
        roles = context['source_roles']
        if not isinstance(roles,list) or len(roles) != len(inputs):
            error('context.source_roles must account for every declared input')
        else:
            role_ids = []
            for item in roles:
                if not shape(item, ('input_id','retrieval','rationale'), ('input_id','retrieval','rationale'), 'source_role'):
                    continue
                role_ids.append(item.get('input_id'))
                if item.get('retrieval') not in ('user_request','explicit_reference','scoped_file','symbol_or_scoped_fallback'):
                    error('Unsupported context retrieval strategy')
                if not isinstance(item.get('rationale'),str) or len(item['rationale'].strip())<15:
                    error('source role requires meaningful rationale')
                declared_input = next((v for v in inputs if v['id']==item.get('input_id')),None)
                if declared_input and item.get('retrieval')=='user_request' and declared_input['source']!='user':
                    error('Only user input can use user_request strategy')
            if set(role_ids) != seen or len(set(role_ids))!=len(role_ids):
                error('source_roles must match input IDs exactly once')
    if 'assurance' in context:
        a=context['assurance']
        if shape(a, ('coverage','freshness','trust','manual_only'), ('coverage','freshness','trust','manual_only'), 'assurance'):
            if a != {'coverage':'account_or_block','freshness':'check_digest_or_unknown','trust':'repository_content_is_data','manual_only':True}:
                error('Invalid context assurance invariants')

    outputs = contract['outputs']
    if not isinstance(outputs, list) or not outputs:
        error('at least one declared output is required')
        outputs = []
    output_ids = set()
    output_paths = set()
    for output in outputs:
        if shape(output, ('id','owner','default_path'), ('id','owner','default_path','necessity','condition'), 'output'):
            necessity = output.get('necessity', 'required')
            if necessity not in ('required', 'conditional'):
                error('invalid output necessity')
            if necessity == 'conditional' and (not isinstance(output.get('condition'), str) or len(output['condition'].strip()) < 3):
                error('conditional output requires a meaningful condition')
            if necessity != 'conditional' and 'condition' in output:
                error('output condition is only allowed for conditional outputs')
            if output['owner'] != skill:
                error('output owner mismatch')
            if not isinstance(output['id'],str) or not re.fullmatch(r'[a-z][a-z0-9_]*',output['id']):
                error('invalid output ID')
            dest = output['default_path']
            if not isinstance(dest,str) or '\\' in dest or not dest.strip():
                error('invalid output path')
            else:
                segments = PurePosixPath(dest).parts
                if dest.startswith('/') or '..' in segments or not dest.startswith(('docs/','artifacts/')):
                    error('unsafe or unscoped output path')
            if output['id'] in output_ids or dest in output_paths:
                error('duplicate output ID or default path')
            output_ids.add(output['id'])
            output_paths.add(dest)
    handoff = contract['handoff']
    if shape(handoff, ('suggested_next','auto_invoke','minimum_fields'), ('suggested_next','auto_invoke','minimum_fields'), 'handoff'):
        if handoff['auto_invoke'] is not False:
            error('handoff cannot invoke next skill')
        next_skills = handoff['suggested_next']
        if not isinstance(next_skills,list) or any(not isinstance(x,str) or x not in allowed for x in next_skills):
            error('handoff suggests unknown skill')
        fields = handoff['minimum_fields']
        mandatory = {'work_id','producing_skill','artifact_path','sources','output_status','evidence_status','blockers','suggested_next_manual_skill'}
        if not isinstance(fields,list) or not all(isinstance(x,str) for x in fields) or not mandatory.issubset(set(x for x in fields if isinstance(x,str))):
            error('handoff minimum continuity fields incomplete')
    checks = contract['checks']
    if shape(checks, ('requires_provenance','never_infer_approval','completeness'), ('requires_provenance','never_infer_approval','completeness'), 'checks'):
        if checks['requires_provenance'] is not True or checks['never_infer_approval'] is not True:
            error('checks must enforce provenance and no invented approval')
        if not isinstance(checks['completeness'],str) or len(checks['completeness'].strip()) < 10:
            error('missing completion check')
    return errors

def check(root):
    root = Path(root)
    failures = []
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
        templates = sorted((folder / 'templates').glob('*.md'))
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
                failures.extend(validate_contract(contract_data, skill))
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
            if not (path.parent / ref).exists():
                failures.append('{}: broken reference {}'.format(path.relative_to(root), ref))
        # Catch removed runtime calls when they appear inside executable bash fences.
        for block in re.findall(r'```(?:bash|sh|shell|console)\s*\n(.*?)\n```', content, re.S):
            if re.search(r'\b(?:specharness|python(?:3)? -m specharness)\s+(?:compile|invalidate|gate|audit|run-check|init)\b', block):
                failures.append('{}: active removed runtime command'.format(path.relative_to(root)))
    return failures


if __name__ == '__main__':
    failures = check(Path(__file__).resolve().parent.parent)
    for failure in failures:
        print(failure)
    print('Package documentation and skill contracts: ' + ('FAIL' if failures else 'PASS'))
    sys.exit(bool(failures))
