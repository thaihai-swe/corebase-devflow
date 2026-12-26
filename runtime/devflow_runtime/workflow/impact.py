"""Bounded read-only impact analysis across tasks, specs, evidence, and cross-work dependencies (5.8)."""
from __future__ import annotations

import argparse
import json
import os
import re
import time
from collections import deque
from pathlib import Path

from .workspace import WORK_ID, active_workspaces, resolve_task_file
from ..commands import bounded_command
from ..frontmatter import parse_yaml_frontmatter
from ..common import load_project_paths, valid_identifier
from ..context.formatters import present
from ..context.sources import _source_reader, bounded_digest, git_snapshot, read_source, reference, safe_file
from ..errors import EXIT_ERROR, EXIT_OK, EXIT_REVIEW, classify_error, log_telemetry
from ..limits import (
    IMPACT_MAX_CHANGED_FILES,
    IMPACT_MAX_DEPTH,
    IMPACT_MAX_EDGES,
    IMPACT_MAX_NODES,
    IMPACT_MAX_TASKS,
    MAX_EVIDENCE_BYTES,
)
from ..tasks.freshness import verification_freshness
from ..tasks.store import load_work


def changed_paths(project: Path | str, base: str) -> tuple[str, list[str]]:
    if not isinstance(base, str) or not base or base.startswith('-') or len(base) > 200:
        raise ValueError('Invalid base revision')
    project = Path(project).resolve()

    def git(*args):
        result = bounded_command(['git', '-C', str(project), *args], project, timeout=10, maximum=1_000_000,
                                 env=dict(os.environ, GIT_OPTIONAL_LOCKS='0'))
        if result.interruption == 'OUTPUT_LIMIT':
            raise ValueError('Git change list exceeds 1 MB; narrow work scope')
        if result.exit_code != 0:
            raise ValueError('Git comparison unavailable; provide an existing base commit or explicit changed files')
        return result.stdout

    revision = git('rev-parse', '--verify', '--end-of-options', base + '^{commit}').decode().strip()
    paths = git('diff', '--no-ext-diff', '--no-textconv', '--no-renames', '--name-only', '-z', revision, '--').split(b'\0')
    paths += git('ls-files', '--others', '--exclude-standard', '-z').split(b'\0')
    return revision, sorted({p.decode('utf-8') for p in paths if p})


def _scan_cross_work_dependents(project: Path, target_work_id: str, unknown: list) -> list[dict]:
    """Only frontmatter declares dependencies; body examples are not evidence."""
    artifacts = project / load_project_paths(project)['artifacts_root']
    dependents = []
    for wid, entry in active_workspaces(artifacts):
        req = entry / 'requirements.md'
        if wid == target_work_id or not req.is_file():
            continue
        path = req.relative_to(project).as_posix()
        try:
            text, _ = read_source(project, path)
            metadata, _, error = parse_yaml_frontmatter(text)
            deps = (metadata or {}).get('depends_on_work', [])
            if error or not isinstance(deps, list) or not all(
                    isinstance(dep, str) and WORK_ID.fullmatch(dep) for dep in deps):
                raise ValueError('Invalid dependency declaration')
        except (OSError, ValueError):
            unknown.append('Cannot determine work dependencies: ' + path)
            continue
        if target_work_id in deps:
            dependents.append({'work_id': wid, 'path': path})
    return dependents


def analyze(project: Path | str, work_id: str, changed=(), identifiers=(), base: str | None = None, depth: int = 4, task_id=None) -> dict:
    return _collect(project, work_id, changed, identifiers, base, depth, task_id, False)


def trace_graph(project, work_id):
    return _collect(project, work_id, (), (), None, 4, None, True)


def _traverse(edges, starts, depth):
    adjacency = {}
    for link in edges:
        adjacency.setdefault(link['source'], []).append(link)
    queue = deque((s, 0) for s in starts)
    distances, reasons, boundary = {}, {}, []
    while queue:
        key, dist = queue.popleft()
        if key in distances:
            continue
        distances[key] = dist
        if dist == depth and adjacency.get(key):
            boundary.append(key)
            continue
        for link in adjacency.get(key, []):
            reasons.setdefault(link['target'], []).append(link)
            queue.append((link['target'], dist + 1))

    return adjacency, distances, reasons, boundary


def _classify(nodes, edges, starts, depth, previous, unknown):
    adjacency, distances, reasons, boundary = _traverse(edges, starts, depth)
    affected = []
    actions = {'task': ['review', 'require_authorization', 'reimplement_if_needed'],
               'test': ['rerun_selected_test'], 'verification': ['reverify_evidence'],
               'execution_evidence': ['recheck_freshness'], 'file': ['reinspect'],
               'acceptance_criterion': ['review_specification'], 'work': ['notify_downstream_work']}
    for key, dist in sorted(distances.items(), key=lambda v: (v[1], v[0])):
        item = dict(nodes.get(key, {'id': key, 'kind': 'unknown'}))
        item.update(distance=dist, relation='direct' if dist <= 1 else 'transitive',
                    classification='UNKNOWN' if previous == 'UNKNOWN' else 'POSSIBLY_BREAKING',
                    evidence=reasons.get(key, []), candidate_actions=actions.get(item['kind'], ['review']))
        affected.append(item)
    # Only explicit criterion-to-test edges count. Sharing a task is not a mapping.
    unlinked = [item['id'] for item in affected if item['kind'] == 'acceptance_criterion'
                and not any(nodes[link['target']]['kind'] == 'test' for link in adjacency.get(item['id'], ()))]
    if unlinked:
        unknown.append('Affected criteria lack direct test links in reviewed sources; inspect the test plan or report')
    unmapped = [s for s in starts if s not in adjacency and s not in nodes]
    unknown.extend('No declared relationship: ' + s for s in unmapped)
    if boundary:
        unknown.append('Traversal depth reached; additional dependents may exist')
    return affected, unmapped, unlinked, boundary


def _collect(project, work_id, changed, identifiers, base, depth, task_id, trace):
    root = Path(project).resolve()
    if not valid_identifier(work_id) or type(depth) is not int or not 1 <= depth <= IMPACT_MAX_DEPTH:
        raise ValueError(f'Invalid work ID or depth (1..{IMPACT_MAX_DEPTH})')
    if len(changed) > 128 or len(identifiers) > 128:
        raise ValueError('At most 128 explicit changes per request')
    data, _, work = load_work(root, work_id)
    previous, observed = ('UNKNOWN', []) if base is None else changed_paths(root, base)
    paths = sorted(set(changed) | set(observed))
    if len(paths) > IMPACT_MAX_CHANGED_FILES:
        raise ValueError(f'More than {IMPACT_MAX_CHANGED_FILES} changed files; narrow the comparison')
    for path in paths:
        safe_file(root, path, False)
    if any(not valid_identifier(identifier) for identifier in identifiers):
        raise ValueError('Invalid changed identifier')

    if trace:
        from .living_specs import visible_lines
    nodes, edges, unknown = {}, [], []
    scope = {}
    if task_id is not None:
        task = next((t for t in (data or {}).get('tasks', []) if t['id'] == task_id), None)
        if not task or not (base or paths):
            raise ValueError('Scope review requires a known task and --base-revision or --changed-file')
        targets = task['spec']['targets']
        outside = [p for p in paths if not any(p == t or p.startswith(t.rstrip('/') + '/') for t in targets)]
        scope['scope_review'] = {'task_id': task_id, 'targets': targets, 'outside_targets': outside,
                                 'authorship': 'UNKNOWN', 'authorization': 'NOT_EVALUATED',
                                 'status': 'REVIEW_REQUIRED' if outside else 'WITHIN_DECLARED_TARGETS'}
        if outside:
            unknown.append('Changes outside task targets; distinguish pre-existing edits before continuing')
    edge_keys = set()

    def node(key: str, kind: str, **values) -> str:
        if key not in nodes and len(nodes) >= IMPACT_MAX_NODES:
            raise ValueError('Impact graph exceeds node limit; narrow work scope')
        nodes.setdefault(key, dict(id=key, kind=kind, **values))
        return key

    def edge(source: str, target: str, reason: str) -> None:
        key = (source, target, reason)
        if key not in edge_keys:
            edge_keys.add(key)
            edges.append({'source': source, 'target': target, 'basis': reason})
        if len(edges) > IMPACT_MAX_EDGES:
            raise ValueError('Impact graph exceeds edge limit')

    def file_node(path: str) -> str:
        safe_file(root, path, False)
        return node('file:' + path, 'file', path=path)

    plan = resolve_task_file(work).relative_to(root).as_posix()

    def link_tasks(documents, read):
        ref_cache = {}
        for task in data['tasks']:
            tid = node('task:' + task['id'], 'task', task_id=task['id'],
                       execution=task['execution']['status'], verification=task['verification']['status'])
            if 'design' in documents:
                edge(file_node(documents['design'][0]), tid, 'Governing design source')
            edge(file_node(plan), tid, 'Canonical task ledger')
            for dependency in task['spec']['depends_on']:
                edge(node('task:' + dependency, 'task', task_id=dependency), tid, 'Declared depends_on')
            for kind in ('ac', 'tests'):
                for identifier in task['spec'][kind]:
                    ref = node('id:' + identifier, 'test' if kind == 'tests' else 'acceptance_criterion', reference=identifier)
                    edge(ref, tid, 'Task references ' + identifier)
                    if kind == 'tests':
                        edge(tid, ref, 'Task declares applicable test')
                    resolved = False
                    for locator, text in documents.values():
                        if not re.search(r'(?<![A-Za-z0-9_-])' + re.escape(identifier) + r'(?![A-Za-z0-9_-])', text):
                            continue
                        ckey = (locator, identifier)
                        if ckey not in ref_cache:
                            result = reference(root, locator, identifier, _read=read)
                            if result.get('sha256') != nodes['file:' + locator]['sha256']:
                                raise ValueError('Source changed during impact analysis; retry: ' + locator)
                            ref_cache[ckey] = result['status']
                        status = ref_cache[ckey]
                        edge(file_node(locator), ref, 'Canonical source mentions ID (' + status + ')')
                        if status in ('RETRIEVED', 'PARTIAL'):
                            resolved = True
                    if not resolved:
                        unknown.append('Definition missing or ambiguous: ' + identifier)
            if trace:
                for path in task['execution']['changed_files']:
                    edge(tid, file_node(path), 'Recorded change, not proof of authorship')
            for target in task['spec']['targets']:
                edge(file_node(target), tid, 'Declared task target prefix')
                for path in paths:
                    if path == target or path.startswith(target.rstrip('/') + '/'):
                        edge(file_node(path), tid, 'Changed path lies in declared target scope')
            for check in task['execution']['checks']:
                key = node('check:' + task['id'] + ':' + check['id'], 'execution_evidence',
                           task_id=task['id'], check_id=check['id'], result=check['result'], revision=check['revision'])
                edge(tid, key, 'Execution evidence depends on task')
                if check['evidence'] is not None:
                    locator = (work / check['evidence']).relative_to(root).as_posix()
                    edge(file_node(locator), key, 'Recorded evidence file')
                    p = safe_file(root, locator, False)
                    evidence_digest = bounded_digest(p, MAX_EVIDENCE_BYTES) if p.is_file() else None
                    if evidence_digest is None:
                        nodes[key]['source_state'] = 'MISSING_OR_UNKNOWN'
                    else:
                        nodes[key]['source_state'] = 'CURRENT_AS_CHECKED' if evidence_digest.removeprefix('sha256:') == check['sha256'] else 'CHANGED'
            verification = task['verification']
            if verification['status'] != 'not_run':
                vstate, _ = verification_freshness(task, work, root, inspect_path=safe_file)
                key = node('verification:' + task['id'], 'verification', task_id=task['id'],
                           status=verification['status'], revision=verification['revision'], source_state=vstate)
                edge(tid, key, 'Independent verification depends on task revision')
                if verification['report']:
                    edge(file_node((work / verification['report']).relative_to(root).as_posix()), key, 'Verification report')

    cross_work = [] if trace else _scan_cross_work_dependents(root, work_id, unknown)
    work_node = node('work:' + work_id, 'work', work_id=work_id)
    for dep in cross_work:
        dep_node = node('work:' + dep['work_id'], 'work', work_id=dep['work_id'], path=dep['path'])
        edge(work_node, dep_node, 'Cross-work depends_on_work declaration')
        for p in paths:
            edge(file_node(p), work_node, 'Changed file in upstream work item')

    if data is None:
        unknown.append('No canonical task plan; bounded small-fix work requires manual dependency review')
        from .baseline import BLOCK, baseline_issue
        from ..tasks.verification import report_rows
        from ..validators.artifacts import AC, TEST_ID
        report = (work / 'verification-report.md').relative_to(root).as_posix()
        try:
            req = (work / 'requirements.md').relative_to(root).as_posix()
            requirements, _ = read_source(root, req)
            lines = requirements.splitlines(keepends=True)
            if trace:
                lines = [line for _, line in visible_lines(lines)]
            for line in lines:
                for ac in set(AC.findall(line)):
                    criterion = node('id:' + ac, 'acceptance_criterion', reference=ac)
                    edge(file_node(req), criterion, 'Declared acceptance criterion')
                    for identifier in set(re.findall(r'\b(?:REQ|FR|NFR)-[A-Za-z0-9-]+', line)):
                        edge(node('id:' + identifier, 'requirement', reference=identifier), criterion,
                             'Same-line traceability reference')
            text, _ = read_source(root, report)
            verification = node('verification:lightweight', 'verification')
            edge(file_node(report), verification, 'Lightweight verification report')
            issue = baseline_issue(root, work, work_id, text)
            if issue:
                unknown.append(issue)
            else:
                recorded = json.loads(BLOCK.findall(text)[0])
                for path in recorded['implementation']:
                    edge(file_node(path), verification, 'Reviewed implementation')
                for ref in recorded['evidence']:
                    edge(file_node((work / ref).relative_to(root).as_posix()), verification, 'Reviewed evidence')
            if trace:
                text = ''.join(line for _, line in visible_lines(text.splitlines(keepends=True)))
            for row in report_rows(text):
                if len(row) == 9 and TEST_ID.fullmatch(row[0]):
                    test = node('id:' + row[0], 'test', reference=row[0])
                    edge(test, verification, 'Recorded test result')
                    if row[2] in ('NOT_RUN', 'BLOCKED'):
                        unknown.append(f'{row[0]} recorded as {row[2]}; execution not established')
                    for ac in map(str.strip, row[1].split(',')):
                        if AC.fullmatch(ac):
                            edge(node('id:' + ac, 'acceptance_criterion', reference=ac), test, 'Reported test link')
        except (OSError, ValueError) as exc:
            unknown.append('Incomplete lightweight impact: ' + str(exc))
    else:
        if len(data['tasks']) > IMPACT_MAX_TASKS:
            raise ValueError(f'Impact analysis supports at most {IMPACT_MAX_TASKS} tasks per work item')
        documents = {}
        read = _source_reader(root)
        for role, path in data['plan']['sources'].items():
            if path is None:
                continue
            locator = (work / path).relative_to(root).as_posix()
            f = file_node(locator)
            try:
                text, sha = read(locator)
                nodes[f]['sha256'] = sha
                documents[role] = (locator, text)
            except (ValueError, OSError) as exc:
                unknown.append('Source unavailable: ' + locator + ': ' + str(exc))
        for role, (locator, content) in documents.items():
            source = file_node(locator)
            lines = content.splitlines(keepends=True)
            if trace:
                lines = [line for _, line in visible_lines(lines)]
            for line in lines:
                refs = sorted(set(re.findall(r'(?<![A-Za-z0-9_-])(?:REQ|FR|NFR|AC|TEST|ADR)-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*(?![A-Za-z0-9_-])', line)))
                for identifier in refs:
                    kind = 'test' if identifier.startswith('TEST-') else 'acceptance_criterion' if identifier.startswith('AC-') else 'requirement'
                    key = node('id:' + identifier, kind, reference=identifier)
                    edge(source, key, 'ID occurs in canonical ' + role)
                    if role == 'design':
                        edge(key, source, 'Design references ID')
                    for other in refs:
                        if (identifier.startswith(('REQ-', 'FR-', 'NFR-')) and other.startswith('AC-')) or (identifier.startswith('AC-') and other.startswith('TEST-')):
                            edge(key, node('id:' + other, 'test' if other.startswith('TEST-') else 'acceptance_criterion', reference=other), 'Same-line traceability reference')
        link_tasks(documents, read)
        unknown.append('Undeclared code callers and external consumers require review')

    if trace:
        return nodes, edges, unknown, work

    starts = ['file:' + p for p in paths] + ['id:' + i for i in identifiers]
    affected, unmapped, unlinked, boundary = _classify(nodes, edges, starts, depth, previous, unknown)
    return {
        **scope, 'schema': 'devflow-impact', 'status': 'REVIEW_REQUIRED' if unknown else 'ANALYZED',
        'work_id': work_id, 'previous_revision': previous, 'source_snapshot': git_snapshot(root),
        'changed_files': paths, 'changed_ids': sorted(set(identifiers)), 'depth': depth,
        'cross_work_dependents': cross_work,
        'impact_summary': {'direct': [a['id'] for a in affected if a['distance'] == 1],
                           'possible': [a['id'] for a in affected if a['distance'] > 1],
                           'unmapped': unmapped, 'criteria_without_test_links': unlinked},
        'affected': affected, 'unknown_boundaries': sorted(set(unknown)), 'depth_boundary': sorted(boundary),
        'state_mutated': False, 'approval': 'NOT_EVALUATED', 'next_skill_auto_invoked': False,
    }


def main(argv=None) -> int:
    started = time.monotonic()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=('analyze',))
    parser.add_argument('--project', default='.')
    parser.add_argument('--work-id', required=True)
    parser.add_argument('--base-revision')
    parser.add_argument('--task-id')
    parser.add_argument('--changed-file', action='append', default=[])
    parser.add_argument('--changed-id', action='append', default=[])
    parser.add_argument('--depth', type=int, default=4)
    parser.add_argument('--human', action='store_true')
    args = parser.parse_args(argv)
    try:
        result = analyze(args.project, args.work_id, args.changed_file, args.changed_id, args.base_revision, args.depth, args.task_id)
        presented, output = present(result, 262_144, args.human)
        print(output)
        rc = EXIT_OK if presented['status'] == 'ANALYZED' else EXIT_REVIEW
        log_telemetry(args.project, 'impact analyze', rc, started, len(output.encode('utf-8')))
        return rc
    except (ValueError, OSError, UnicodeError, RecursionError) as exc:
        payload = classify_error(exc)
        rendered = json.dumps(payload, ensure_ascii=False, separators=(',', ':'))
        print(rendered)
        log_telemetry(args.project, 'impact analyze', EXIT_ERROR, started, len(rendered.encode('utf-8')))
        return EXIT_ERROR


if __name__ == '__main__':
    raise SystemExit(main())
