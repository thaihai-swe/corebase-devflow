"""Optional structure and traceability checks on generated project artifacts.

Does not approve artifacts, execute tests, or prove correct requirements/coverage.
"""
from __future__ import annotations

import argparse
import json
import re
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
