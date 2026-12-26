"""Generate an offline workspace dashboard or a single work item trace."""
from __future__ import annotations

import argparse
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

from ..context.sources import git_snapshot, read_source, safe_file, scrub
from ..limits import IMPACT_MAX_EDGES, IMPACT_MAX_NODES
from ..tasks.verification import report_rows
from ..validators.artifacts import TEST_ID
from .impact import trace_graph
from .living_specs import visible_lines
from ..dashboard.traceability import PREFIX, render

ID = re.compile(r'(?:' + '|'.join(PREFIX) + r')-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*')


def collect(root, work_id, sources):
    nodes, edges, gaps, work = trace_graph(root, work_id)
    definitions = {}
    results = defaultdict(list)
    paths = [(work / name).relative_to(root).as_posix() for name in
             ('requirements.md', 'technical-design.md', 'test-specification.md', 'verification-report.md')]
    if len(sources) > 12:
        raise ValueError('Select at most 12 additional Markdown sources')
    recorded = {gap.split()[0] for gap in gaps if ' recorded as ' in gap}
    for path in dict.fromkeys(paths + list(sources)):
        if not path.endswith('.md'):
            raise ValueError('Expected a Markdown source')
        if not safe_file(root, path, False).is_file() and path not in sources:
            continue
        text, digest = read_source(root, path)
        if nodes.get('file:' + path, {}).get('sha256', digest) != digest:
            raise ValueError('Source changed during trace; retry')
        if path == paths[1]:
            nodes.setdefault('file:' + path, dict(kind='file', sha256=digest))
        for index, line in visible_lines(text.splitlines(keepends=True)):
            location = f'{path}:{index + 1}'
            if line.startswith('Trace:'):
                fields = [s.strip() for s in line[6:].split('|')]
                if len(fields) not in (2, 3) or not ID.fullmatch(fields[0]) or not fields[1] or len(line) > 512:
                    raise ValueError('Invalid Trace declaration at ' + location)
                key = 'id:' + fields[0]
                if key in definitions:
                    raise ValueError('Duplicate Trace declaration at ' + location)
                parents = fields[2].split() if len(fields) == 3 else []
                if any(not ID.fullmatch(p) for p in parents):
                    raise ValueError('Invalid Trace reference at ' + location)
                definitions[key] = (location, parents)
                nodes.setdefault(key, {'kind': 'declaration'}).update(title=fields[1], source=location)
            elif path == paths[-1]:
                row = next(report_rows(line), [])
                if len(row) == 9 and TEST_ID.fullmatch(row[0]):
                    key = 'id:' + row[0]
                    state = row[2].upper()
                    if state not in ('PASS', 'FAIL', 'BLOCKED', 'NOT_RUN'):
                        state = 'UNKNOWN'
                    results[key].append(f'{state} · revision {row[7][:80]} · {location}')
                    nodes.setdefault(key, {'kind': 'test'})
                    if state != 'PASS' and row[0] not in recorded:
                        gaps.append(f'{row[0]} reported {state} at {location}')
            if len(nodes) > IMPACT_MAX_NODES or len(gaps) + len(results) > IMPACT_MAX_EDGES:
                raise ValueError('Trace exceeds limits; narrow scope')
    for key, (location, parents) in definitions.items():
        for parent in parents:
            if 'id:' + parent not in nodes:
                gaps.append(f'Unresolved {parent} at {location}')
            else:
                edges.append(dict(source='id:' + parent, target=key, basis='Declared at ' + location))
            if len(edges) + len(gaps) > IMPACT_MAX_EDGES:
                raise ValueError('Too many trace relationships')
    # A declaration is more precise than a same-line mention of the same pair.
    declared = {(e['source'], e['target']) for e in edges if e['basis'].startswith('Declared at ')}
    edges = [e for e in edges if e['basis'] != 'Same-line traceability reference'
             or (e['source'], e['target']) not in declared]
    observed = {e['target'] for e in edges if e['source'].startswith('id:DEPLOY-')}
    deployed = {e['source'] for e in edges if e['target'].startswith('id:DEPLOY-')}
    mapped = {e['source'] for e in edges if e['target'].startswith('id:TEST-')}
    for key, node in nodes.items():
        if key.startswith('id:OBS-') and key not in observed:
            gaps.append(key[3:] + ' has no direct deployment reference')
        if key.startswith('id:BUILD-') and key not in deployed:
            gaps.append(key[3:] + ' has no direct deployment reference')
        if key.startswith('id:AC-') and key not in mapped:
            gaps.append(key[3:] + ' has no direct test link')
        if key.startswith('id:TEST-'):
            if len(results[key]) != 1:
                gaps.append(key[3:] + ' has no unique reported outcome')
            else:
                node['reported'] = results[key][0]
        if node.get('source_state') in ('CHANGED', 'MISSING_OR_UNKNOWN', 'STALE'):
            gaps.append(key + ': ' + node['source_state'])
    return nodes, edges, gaps


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['view'])
    parser.add_argument('--project', default='.')
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument('--work-id')
    scope.add_argument('--workspace', action='store_true', help='Summarize active work, milestones and releases')
    parser.add_argument('--source', action='append', default=[])
    parser.add_argument('--focus')
    parser.add_argument('--html', required=True)
    args = parser.parse_args(argv)
    if args.workspace and (args.focus or args.source):
        parser.error('--focus and --source require --work-id')
    root = Path(args.project).resolve()
    try:
        dest = safe_file(root, args.html, False)
        if 'evidence' in args.html.lower().split('/') or dest.suffix != '.html':
            raise ValueError('Choose a new project-relative .html file')
        snapshot = git_snapshot(root)
        if args.workspace:
            from ..dashboard.workspace import workspace_page
            output = workspace_page(root, snapshot)
        else:
            graph = collect(root, args.work_id, args.source)
            output = render(args.work_id, snapshot, graph, args.focus)
        with os.fdopen(os.open(dest, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), 'wb') as stream:
            stream.write(output)
        print('Generated', args.html, '· workspace snapshot' if args.workspace else f'· review notes: {len(set(graph[2]))}')
        return 0
    except (ValueError, OSError) as exc:
        print(scrub(str(exc)), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
