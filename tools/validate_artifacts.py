"""Optional structure and traceability checks on generated project artifacts.

Does not approve artifacts, execute tests, or prove correct requirements/coverage.
"""
from __future__ import annotations

import argparse
import json
import re
import hashlib
from pathlib import Path

STAGES = ('feature-specification.md', 'technical-design.md',
          'test-specification.md', 'implementation-tasks.md',
          'implementation-record.md', 'verification-report.md')
AC = re.compile(r'\bAC-\d+\b')
PLACEHOLDER = re.compile(r'\{\{[^{}]+\}\}')


def frontmatter(text):
    if not text.startswith('---\n'):
        return None
    parts = text.split('---\n', 2)
    if len(parts) != 3:
        return None
    values = {}
    for line in parts[1].splitlines():
        if ':' in line and not line.startswith((' ', '\t')):
            key, val = line.split(':', 1)
            values[key.strip()] = val.strip().strip('"\'')
    return values



CONTEXT_STATES = {'CURRENT_AS_CHECKED','CHANGED','UNKNOWN','CONFLICTED','MISSING','SUPERSEDED'}
TREE_STATES = {'CLEAN','DIRTY','UNKNOWN'}
OUTPUT_STATES = {'DONE_WITH_EVIDENCE','PARTIAL','BLOCKED'}
EVIDENCE_STATES = {'PASS','FAIL','BLOCKED','NOT_RUN','DEFERRED','WAIVED'}
CONTEXT_BLOCK = re.compile(r'```devflow-context-json\s*\n(.*?)\n```', re.S)


def check_context_record(data, root, work_id, rel):
    """Validate an *optional inline* continuity block; does not assert semantic truth.

    Findings are (severity, message). JSON-provided claims never grant permission.
    """
    findings = []
    def issue(level, message):
        findings.append((level, message))
    if not isinstance(data, dict):
        return [('ERROR','Context record must be a JSON object')]
    # High-confidence examples only; not a comprehensive secrets scanner.
    raw = json.dumps(data)
    if re.search(r'-----BEGIN [A-Z ]*PRIVATE KEY-----|\bAKIA[0-9A-Z]{16}\b|\bghp_[A-Za-z0-9]{20,}\b|\bsk-[A-Za-z0-9]{20,}\b', raw):
        issue('ERROR','Context record appears to contain a credential or private key')
    mandatory = {'work_id','producing_skill','artifact_path','output_status','evidence_status',
                 'working_tree','sources','blockers','suggested_next_manual_skill'}
    unknown = set(data) - (mandatory | {'evidence_refs','changed_paths','decisions','input_resolution'})
    if unknown:
        issue('ERROR','Unknown context keys: ' + ', '.join(sorted(unknown)))
    missing = mandatory - set(data)
    if missing:
        issue('ERROR','Missing context keys: ' + ', '.join(sorted(missing)))
        return findings
    if data['work_id'] != work_id:
        issue('ERROR','Context work_id mismatch')
    if not isinstance(data['producing_skill'], str) or not re.fullmatch(r'devflow-[a-z]+(?:-[a-z]+)+', data['producing_skill']):
        issue('ERROR','Invalid producing_skill')
    if not isinstance(data['output_status'],str) or data['output_status'] not in OUTPUT_STATES or not isinstance(data['evidence_status'],str) or data['evidence_status'] not in EVIDENCE_STATES:
        issue('ERROR','Invalid context output or evidence status')
    if not isinstance(data['working_tree'],str) or data['working_tree'] not in TREE_STATES:
        issue('ERROR','Invalid working_tree; unknown is not clean')
    if data['working_tree'] == 'DIRTY' and data['output_status'] == 'DONE_WITH_EVIDENCE':
        issue('WARNING','Working tree is dirty; verify material evidence against this state')
    dest = data['artifact_path']
    if not isinstance(dest,str) or dest.startswith('/') or '..' in Path(dest).parts or '\\' in dest or not dest.startswith(('docs/','artifacts/')):
        issue('ERROR','Unsafe context artifact_path')
    elif dest != rel:
        issue('WARNING','Context artifact_path differs from containing document')
    next_skill=data['suggested_next_manual_skill']
    if next_skill is not None and (not isinstance(next_skill,str) or not re.fullmatch(r'devflow-[a-z]+(?:-[a-z]+)+',next_skill)):
        issue('ERROR','Invalid suggested next manual skill')
    for field in ('blockers','evidence_refs','changed_paths','decisions'):
        if field in data and (not isinstance(data[field],list) or any(not isinstance(v,str) or not v.strip() for v in data[field])):
            issue('ERROR','Invalid context list ' + field)
    if data['evidence_status'] == 'PASS' or data['output_status'] == 'DONE_WITH_EVIDENCE':
        if not data.get('evidence_refs'):
            issue('ERROR','Success claims require explicit observed evidence_refs')
    # The optional matrix allows deterministic assessment of the declared skill
    # inputs. Free-text conditional applicability is not evaluated by this tool.
    # A missing matrix remains compatible with older handoffs but is explicit.
    resolution=data.get('input_resolution')
    if resolution is None:
        issue('WARNING','No input_resolution matrix; required-input completeness cannot be checked')
    elif not isinstance(resolution,dict):
        issue('ERROR','input_resolution must map contract input IDs to states')
    else:
        try:
            contract_path = Path(__file__).resolve().parent.parent / 'skills' / data['producing_skill'] / 'references/contract.json'
            declared = json.loads(contract_path.read_text(encoding='utf-8'))['inputs']
        except (KeyError, TypeError, OSError, ValueError):
            issue('WARNING','Selected skill contract unavailable for input_resolution validation')
            declared = []
        mandatory_inputs = {v['id'] for v in declared if v['necessity'] in ('required','conditional')}
        valid_inputs = {v['id'] for v in declared}
        for missing_id in sorted(mandatory_inputs - set(resolution)):
            issue('ERROR','Missing required/conditional input resolution: '+missing_id)
        for key, value in resolution.items():
            if key not in valid_inputs:
                issue('ERROR','Undeclared input_resolution ID: '+str(key))
            if not isinstance(value,dict) or set(value) != {'state','source_refs'}:
                issue('ERROR','Invalid input_resolution entry: '+str(key))
                continue
            state=value['state']
            refs=value['source_refs']
            if not isinstance(state,str) or state not in ('RESOLVED','MISSING','AMBIGUOUS','CONFLICTED','UNKNOWN','NOT_APPLICABLE'):
                issue('ERROR','Invalid input state: '+str(key))
            if not isinstance(refs,list) or any(not isinstance(v,str) or not v for v in refs):
                issue('ERROR','Invalid source_refs for '+str(key))
            is_required=any(v['id']==key and v['necessity']=='required' for v in declared)
            if is_required and state=='NOT_APPLICABLE':
                issue('ERROR','Required input cannot be NOT_APPLICABLE: '+str(key))
            if state=='RESOLVED' and not refs:
                issue('ERROR','Resolved input requires source_refs: '+str(key))
            if state in ('MISSING','AMBIGUOUS','CONFLICTED','UNKNOWN'):
                issue('WARNING','Input requires attention: {} ({})'.format(key,state))
                if data['output_status']=='DONE_WITH_EVIDENCE':
                    issue('ERROR','Cannot declare output complete with unresolved input: '+str(key))
    sources=data['sources']
    if not isinstance(sources,list) or not sources:
        issue('ERROR','Context sources must be a nonempty list')
        return findings
    if isinstance(resolution,dict):
        locators={src.get('path_or_uri') for src in sources if isinstance(src,dict) and isinstance(src.get('path_or_uri'),str)}
        for key, value in resolution.items():
            if isinstance(value,dict) and isinstance(value.get('source_refs'),list):
                for ref in value['source_refs']:
                    if isinstance(ref,str) and ref not in locators and ref!='user-request':
                        issue('ERROR','Input {} references source absent from context.sources: {}'.format(key,ref))
    for index, source in enumerate(sources):
        label='source[{}]'.format(index)
        if not isinstance(source,dict):
            issue('ERROR',label+' must be an object')
            continue
        required={'path_or_uri','purpose','claimed_authority','revision_or_digest','observed_state'}
        if required-set(source):
            issue('ERROR',label+' missing: '+', '.join(sorted(required-set(source))))
            continue
        if set(source)-required:
            issue('ERROR',label+' unknown source fields')
        invalid_source = False
        for field in required:
            if not isinstance(source[field],str) or not source[field].strip():
                issue('ERROR',label+' invalid '+field)
                invalid_source = True
        if invalid_source:
            continue
        status=source['observed_state']
        if not isinstance(status,str) or status not in CONTEXT_STATES:
            issue('ERROR',label+' invalid observed_state')
        if status in ('UNKNOWN','CONFLICTED','MISSING','SUPERSEDED','CHANGED'):
            issue('WARNING',label+' requires review: '+status)
        locator=source['path_or_uri']
        if not isinstance(locator,str):
            continue
        if locator.startswith(('https://','http://')):
            if source['revision_or_digest'].startswith('sha256:'):
                issue('WARNING',label+' cannot verify remote SHA-256 offline')
            continue
        if locator.startswith('/') or '\\' in locator or '..' in Path(locator).parts or '://' in locator:
            issue('ERROR',label+' unsafe or unsupported source locator')
            continue
        file=root/locator
        if not file.resolve().is_relative_to(root.resolve()) or file.is_symlink():
            issue('ERROR',label+' source path escapes repository or is symlink')
            continue
        if not file.is_file():
            issue('WARNING',label+' local source not available for verification')
            continue
        revision=source['revision_or_digest']
        if revision.startswith('sha256:'):
            hexdigest=revision.partition(':')[2]
            if not re.fullmatch(r'[a-f0-9]{64}',hexdigest):
                issue('ERROR',label+' invalid SHA-256 digest')
            elif hashlib.sha256(file.read_bytes()).hexdigest() != hexdigest:
                issue('ERROR',label+' source SHA-256 mismatch: changed or stale')
        elif revision=='UNKNOWN':
            if status=='CURRENT_AS_CHECKED':
                issue('WARNING',label+' cannot establish freshness from UNKNOWN revision')
        elif re.fullmatch(r'(?:git:)?[a-fA-F0-9]{7,64}', revision):
            if status == 'CURRENT_AS_CHECKED':
                issue('WARNING',label+' Git/reference value not independently checked against working tree')
        else:
            issue('WARNING',label+' revision is not a verifiable local SHA-256 (treated as claim)')
    return findings

def check(root, work_id):
    root = Path(root).resolve()
    if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_.-]{0,100}', work_id):
        raise ValueError('Invalid work ID')
    path = root / 'artifacts' / work_id
    # Reject directory symlink traversal and any path outside project.
    if not path.resolve().is_relative_to(root) or path.is_symlink():
        raise ValueError('Unsafe work folder')
    results = []
    def record(level, file, issue):
        results.append({'level': level, 'path': str(file), 'message': issue})
    if not path.is_dir():
        record('ERROR', 'artifacts/' + work_id, 'Work folder does not exist')
        return results
    texts = {}
    for name in STAGES:
        f = path / name
        rel = 'artifacts/' + work_id + '/' + name
        if not f.is_file():
            record('WARNING', rel, 'Missing stage artifact (may be work in progress)')
            continue
        if f.is_symlink() or not f.resolve().is_relative_to(path.resolve()):
            record('ERROR', rel, 'Unsafe artifact symlink')
            continue
        t = f.read_text(encoding='utf-8')
        texts[name] = t
        meta = frontmatter(t)
        if meta is None:
            record('WARNING', rel, 'No parseable YAML-style frontmatter; use project convention or add metadata')
        else:
            current_id = meta.get('work_id', 'UNKNOWN')
            if current_id not in (work_id, 'UNKNOWN', 'TBD'):
                record('ERROR', rel, 'work_id does not match requested folder')
            if current_id in ('UNKNOWN', 'TBD'):
                record('WARNING', rel, 'work_id unresolved')
            for field in ('status', 'owner', 'source_refs', 'last_reviewed'):
                if not meta.get(field):
                    record('WARNING', rel, 'Missing metadata field: ' + field)
            if meta.get('source_refs') in ('[]', 'UNKNOWN'):
                record('WARNING', rel, 'No concrete source_refs')
        if PLACEHOLDER.search(t) or re.search(r'\[(?:ID|source|actual environment|evidence|check|path|skill)\]', t, re.I):
            record('WARNING', rel, 'Template placeholders remain; review completeness')
        context_blocks = list(CONTEXT_BLOCK.finditer(t))
        if len(context_blocks) > 1:
            record('ERROR', rel, 'More than one inline context record is ambiguous')
        for match in context_blocks:
            try:
                context = json.loads(match.group(1))
            except (ValueError, UnicodeError) as error:
                record('ERROR', rel, 'Invalid inline context JSON: ' + str(error))
                continue
            for level, message in check_context_record(context, root, work_id, rel):
                record(level, rel, message)
        for raw in re.findall(r'\[[^\]]*\]\((<[^>]+>|[^)]+)\)', t):
            dest = raw.strip('<>').split('#')[0].strip()
            if not dest or '://' in dest or dest.startswith(('mailto:', '#', '{{')):
                continue
            if not (f.parent / dest).exists():
                record('WARNING', rel, 'Broken local Markdown link: ' + dest)
    if 'feature-specification.md' in texts and 'test-specification.md' in texts:
        acs = set(AC.findall(texts['feature-specification.md']))
        tests = set(AC.findall(texts['test-specification.md']))
        for ac in sorted(acs - tests):
            record('WARNING', 'artifacts/' + work_id + '/test-specification.md',
                   'No planned test reference for acceptance criterion ' + ac)
        if not acs:
            record('WARNING', 'artifacts/' + work_id + '/feature-specification.md',
                   'No numbered AC identifiers found; cannot assess linkage')
    if 'verification-report.md' in texts:
        t = texts['verification-report.md']
        if re.search(r'\bAPPROVED\b', t, re.I) and not re.search(r'\bNOT_APPROVED\b', t, re.I):
            record('WARNING', 'artifacts/' + work_id + '/verification-report.md',
                   'Approval claim requires independent authorized reviewer evidence')
        if re.search(r'\|\s*PASS\s*\|', t, re.I) and not re.search(r'(?i)(exit code|log path|evidence reference|ci run|artifact ref)', t):
            record('WARNING', 'artifacts/' + work_id + '/verification-report.md',
                   'PASS shown without discoverable execution evidence context')
    # Parse structured table rows; mentions in prose never prove a link.
    def rows(doc):
        output = []
        for line in texts.get(doc, '').splitlines():
            if line.lstrip().startswith('|'):
                fields = [x.strip().strip('`') for x in line.strip().strip('|').split('|')]
                if not all(set(x) <= set('-: ') for x in fields):
                    output.append(fields)
        return output

    ac_coverage_rows = rows('test-specification.md')
    task_rows = rows('implementation-tasks.md')
    evidence_rows = rows('verification-report.md')
    specs = set(AC.findall(texts.get('feature-specification.md', '')))
    tests_by_ac = {}
    for fields in ac_coverage_rows:
        for ac in AC.findall(' '.join(fields[:3])):
            tests_by_ac.setdefault(ac, set()).update(re.findall(r'\bTEST-\d+\b', ' '.join(fields)))
    for ac in sorted(specs):
        if ac not in tests_by_ac or not tests_by_ac[ac]:
            record('WARNING', 'test-specification.md', 'No structured test mapping for ' + ac)
    planned = set(re.findall(r'\bTEST-\d+\b', texts.get('test-specification.md', '')))
    implemented = set()
    for fields in task_rows:
        if any(re.fullmatch(r'TASK-\d+', v) for v in fields):
            implemented.update(re.findall(r'\bTEST-\d+\b', ' '.join(fields)))
    for test in sorted(planned - implemented):
        if 'implementation-tasks.md' in texts:
            record('WARNING', 'implementation-tasks.md', 'Planned test not linked from a structured implementation task: ' + test)
    valid_evidence = set()
    for fields in evidence_rows:
        if len(fields) >= 9 and re.fullmatch(r'TEST-\d+', fields[0]):
            test, ac, state, cmd, exitcode, timestamp, environment, revision, evidence = fields[:9]
            if state.upper() in ('PASSED', 'PASS'):
                missing = [key for key, value in [('command', cmd), ('exit code', exitcode),
                    ('UTC timestamp', timestamp), ('environment', environment),
                    ('revision', revision), ('evidence', evidence)]
                    if not value or value.upper() in ('UNKNOWN', 'NOT_RUN', '—', '-', 'N/A')]
                if missing:
                    record('ERROR', 'verification-report.md', test + ' claims PASSED without ' + ', '.join(missing))
                else:
                    # Local relative evidence paths must actually exist. Immutable CI URLs need independent checking.
                    if '://' not in evidence and not (path / evidence).is_file():
                        record('ERROR', 'verification-report.md', test + ' evidence file is missing: ' + evidence)
                    if test not in planned:
                        record('ERROR', 'verification-report.md', 'Passed test missing from planned scenarios: ' + test)
                    if not missing:
                        valid_evidence.add(test)
    if re.search(r'(?im)^\s*(?:approval|engineering_approval):\s*APPROVED\s*$', texts.get('verification-report.md', '')):
        record('WARNING', 'verification-report.md', 'Approval field requires separately recorded reviewer identity and decision')
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', default='.')
    parser.add_argument('--work-id', required=True)
    parser.add_argument('--strict', action='store_true', help='Treat warnings as failures')
    parser.add_argument('--json', action='store_true', help='Print a JSON report')
    args = parser.parse_args()
    try:
        findings = check(args.root, args.work_id)
    except (OSError, ValueError) as error:
        parser.exit(2, 'Artifact validation failed: ' + str(error) + '\n')
    errors = sum(f['level'] == 'ERROR' for f in findings)
    warnings = sum(f['level'] == 'WARNING' for f in findings)
    result = {'work_id': args.work_id, 'errors': errors, 'warnings': warnings,
              'structural_status': 'FAIL' if errors or (args.strict and warnings) else 'PASS',
              'engineering_approval': 'NOT_EVALUATED', 'findings': findings}
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        for f in findings:
            print('{level}: {path}: {message}'.format(**f))
        print('Structure: {} | errors={} warnings={} | approval=NOT_EVALUATED'.format(
            result['structural_status'], errors, warnings))
    return 1 if errors or (args.strict and warnings) else 0


if __name__ == '__main__':
    raise SystemExit(main())
