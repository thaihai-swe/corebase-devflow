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
