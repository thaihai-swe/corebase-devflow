"""Bounded, read-only impact analysis of explicit work relationships."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from collections import deque
from pathlib import Path

_HOME = Path(__file__).resolve().parent
for _path in (_HOME, _HOME / 'context_harness', _HOME / 'validators'):
    sys.path.insert(0, str(_path))
from common import valid_identifier
from context_sources import safe_file, read_source, git_snapshot, present, reference
from tasks.store import load_work
from tasks.lifecycle import freshness
from context_tasks import verification_freshness


MAX_NODES = 4096


def changed_paths(project, base):
    """Compare a real commit with the working tree, including untracked paths."""
    if not isinstance(base, str) or not base or base.startswith('-') or len(base) > 200:
        raise ValueError('Invalid base revision')
    def git(*args):
        result = subprocess.run(['git', '-C', str(project)] + list(args), capture_output=True,
                                timeout=10, env=dict(os.environ, GIT_OPTIONAL_LOCKS='0'))
        if result.returncode:
            raise ValueError('Git comparison unavailable; provide an existing base commit or explicit changed files')
        if len(result.stdout) > 1_000_000:
            raise ValueError('Git change list exceeds 1 MB; narrow work scope')
        return result.stdout
    revision = git('rev-parse', '--verify', '--end-of-options', base + '^{commit}').decode().strip()
    paths = git('diff', '--name-only', '-z', revision, '--').split(b'\0')
    paths += git('ls-files', '--others', '--exclude-standard', '-z').split(b'\0')
    return revision, sorted({p.decode('utf-8') for p in paths if p})


def analyze(project, work_id, changed=(), identifiers=(), base=None, depth=4):
    project = Path(project).resolve()
    if not valid_identifier(work_id) or type(depth) is not int or not 1 <= depth <= 8:
        raise ValueError('Invalid work ID or depth (1..8)')
    if len(changed) > 128 or len(identifiers) > 128:
        raise ValueError('At most 128 explicit changes per request')
    data, _, work = load_work(project, work_id)
    previous, observed = ('UNKNOWN', []) if base is None else changed_paths(project, base)
    paths = sorted(set(changed) | set(observed))
    if len(paths) > 512:
        raise ValueError('More than 512 changed files; narrow the comparison')
    for path in paths:
        safe_file(project, path, False)
    if any(not valid_identifier(identifier) for identifier in identifiers):
        raise ValueError('Invalid changed identifier')
    nodes, edges, unknown = {}, [], []
    edge_keys = set()
    def node(key, kind, **values):
        if key not in nodes and len(nodes) >= MAX_NODES:
            raise ValueError('Impact graph exceeds 4096 nodes; narrow work scope')
        nodes.setdefault(key, dict(id=key, kind=kind, **values))
        return key
    def edge(source, target, reason):
        key = (source, target, reason)
        if key not in edge_keys:
            edge_keys.add(key)
            edges.append({'source': source, 'target': target, 'basis': reason})
        if len(edges) > MAX_NODES * 4:
            raise ValueError('Impact graph exceeds edge limit')
    def file_node(path):
        safe_file(project, path, False)
        return node('file:' + path, 'file', path=path)
    plan = work.relative_to(project).as_posix() + '/implementation-tasks.yaml'
    if data is None:
        unknown.append('No canonical task plan; bounded small-fix work requires manual dependency review')
    else:
        if len(data['tasks']) > 512:
            raise ValueError('Impact analysis supports at most 512 tasks per work item')
        documents = {}
        for role, path in data['plan']['sources'].items():
            if path is None:
                continue
            locator = (work / path).relative_to(project).as_posix()
            f = file_node(locator)
            try:
                text, sha = read_source(project, locator)
                nodes[f]['sha256'] = sha
                documents[role] = (locator, text)
            except (ValueError, OSError) as exc:
                unknown.append('Source unavailable: ' + locator + ': ' + str(exc))
        for role, (locator, content) in documents.items():
            for line in content.splitlines():
                refs = sorted(set(re.findall(r'(?<![A-Za-z0-9_-])(?:REQ|FR|NFR|AC|TEST|ADR)-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*(?![A-Za-z0-9_-])', line)))
                for identifier in refs:
                    kind = 'test' if identifier.startswith('TEST-') else 'acceptance_criterion' if identifier.startswith('AC-') else 'requirement'
                    key = node('id:' + identifier, kind, reference=identifier)
                    edge(file_node(locator), key, 'ID occurs in canonical ' + role + ' source; definition requires reference resolution')
                    if role == 'design':
                        edge(key, file_node(locator), 'Design explicitly references ID')
                    for other in refs:
                        if identifier.startswith(('REQ-', 'FR-', 'NFR-')) and other.startswith('AC-') or identifier.startswith('AC-') and other.startswith('TEST-'):
                            edge(key, node('id:' + other, 'test' if other.startswith('TEST-') else 'acceptance_criterion', reference=other), 'Explicit same-line reference association; semantic relation requires review')
        reference_cache = {}
        for task in data['tasks']:
            tid = node('task:' + task['id'], 'task', task_id=task['id'],
                       execution=task['execution']['status'], verification=task['verification']['status'])
            if 'design' in documents:
                edge(file_node(documents['design'][0]), tid, 'Work plan declares governing design source; task-specific applicability requires review')
            edge(file_node(plan), tid, 'Canonical task specification/state file; exact changed fields require review')
            for dependency in task['spec']['depends_on']:
                edge(node('task:' + dependency, 'task', task_id=dependency), tid, 'Declared depends_on')
            for kind in ('ac', 'tests'):
                for identifier in task['spec'][kind]:
                    ref = node('id:' + identifier, 'test' if kind == 'tests' else 'acceptance_criterion', reference=identifier)
                    edge(ref, tid, 'Task explicitly references ' + identifier)
                    # Test revalidation is associated with its task; this is not a call graph.
                    if kind == 'tests':
                        edge(tid, ref, 'Task declares applicable test')
                    resolved = False
                    for role, (locator, text) in documents.items():
                        if re.search(r'(?<![A-Za-z0-9_-])' + re.escape(identifier) + r'(?![A-Za-z0-9_-])', text):
                            cache_key = (locator, identifier)
                            if cache_key not in reference_cache:
                                reference_cache[cache_key] = reference(project, locator, identifier, 1)
                            resolution = reference_cache[cache_key]
                            edge(file_node(locator), ref, 'Canonical source mentions referenced ID; definition status ' + resolution['status'])
                            if resolution['status'] in ('RETRIEVED', 'PARTIAL'):
                                resolved = True
                    if not resolved:
                        unknown.append('Definition missing or ambiguous: ' + identifier)
            for target in task['spec']['targets']:
                edge(file_node(target), tid, 'Declared task target prefix; semantic dependency not proven')
                for path in paths:
                    if path == target or path.startswith(target.rstrip('/') + '/'):
                        edge(file_node(path), tid, 'Changed path lies in declared target scope')
            for check in task['execution']['checks']:
                key = node('check:' + task['id'] + ':' + check['id'], 'execution_evidence',
                           task_id=task['id'], check_id=check['id'], result=check['result'], revision=check['revision'])
                edge(tid, key, 'Execution evidence depends on task implementation')
                if check['evidence'] is not None:
                    locator = (work / check['evidence']).relative_to(project).as_posix()
                    edge(file_node(locator), key, 'Recorded evidence file')
                    p = safe_file(project, locator, False)
                    if not p.is_file() or p.stat().st_size > 4 * 1024 * 1024:
                        nodes[key]['source_state'] = 'MISSING_OR_UNKNOWN'
                    else:
                        nodes[key]['source_state'] = 'CURRENT_AS_CHECKED' if hashlib.sha256(p.read_bytes()).hexdigest() == check['sha256'] else 'CHANGED'
            verification = task['verification']
            if verification['status'] != 'not_run':
                key = node('verification:' + task['id'], 'verification', task_id=task['id'],
                           status=verification['status'], revision=verification['revision'],
                           source_state=verification_freshness(task, work, project, freshness))
                edge(tid, key, 'Independent verification depends on task revision')
                if verification['report']:
                    edge(file_node((work / verification['report']).relative_to(project).as_posix()), key, 'Verification report')
        unknown.append('Undeclared code callers, external consumers and cross-work dependencies require review')
    starts = ['file:' + p for p in paths] + ['id:' + i for i in identifiers]
    adjacency = {}
    for link in edges:
        adjacency.setdefault(link['source'], []).append(link)
    queue = deque((s, 0) for s in starts)
    distances, reasons, boundary = {}, {}, []
    while queue:
        key, distance = queue.popleft()
        if key in distances:
            continue
        distances[key] = distance
        if distance == depth and adjacency.get(key):
            boundary.append(key)
            continue
        for link in adjacency.get(key, []):
            reasons.setdefault(link['target'], []).append(link)
            queue.append((link['target'], distance + 1))
    affected = []
    actions = {'task': ['review', 'require_authorization', 'reimplement_if_needed'],
               'test': ['rerun_selected_test'], 'verification': ['reverify_evidence'],
               'execution_evidence': ['recheck_freshness'], 'file': ['reinspect'],
               'acceptance_criterion': ['review_specification']}
    for key, distance in sorted(distances.items(), key=lambda v: (v[1], v[0])):
        item = dict(nodes.get(key, {'id': key, 'kind': 'unknown'}))
        item.update(distance=distance, relation='direct' if distance <= 1 else 'transitive',
                    classification='UNKNOWN' if previous == 'UNKNOWN' else 'POSSIBLY_BREAKING',
                    rationale='Explicit structural relationship; semantic compatibility requires review',
                    evidence=reasons.get(key, []), candidate_actions=actions.get(item['kind'], ['review']))
        affected.append(item)
    unmapped = [s for s in starts if s not in adjacency and s not in nodes]
    unknown.extend('No declared relationship: ' + s for s in unmapped)
    if boundary:
        unknown.append('Traversal depth reached; additional dependents may exist')
    return {'schema': 'devflow-impact-v1', 'status': 'REVIEW_REQUIRED' if unknown else 'ANALYZED',
            'work_id': work_id, 'previous_revision': previous, 'source_snapshot': git_snapshot(project),
            'changed_files': paths, 'changed_ids': sorted(set(identifiers)), 'depth': depth,
            'affected': affected, 'unknown_boundaries': sorted(set(unknown)), 'depth_boundary': sorted(boundary),
            'state_mutated': False, 'approval': 'NOT_EVALUATED', 'next_skill_auto_invoked': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=('analyze',))
    parser.add_argument('--project', default='.')
    parser.add_argument('--work-id', required=True)
    parser.add_argument('--base-revision')
    parser.add_argument('--changed-file', action='append', default=[])
    parser.add_argument('--changed-id', action='append', default=[])
    parser.add_argument('--depth', type=int, default=4)
    parser.add_argument('--human', action='store_true')
    args = parser.parse_args()
    try:
        result = analyze(args.project, args.work_id, args.changed_file, args.changed_id, args.base_revision, args.depth)
        presented, output = present(result, 262144, args.human)
        print(output)
        return 0 if presented['status'] == 'ANALYZED' else 2
    except (ValueError, OSError, subprocess.SubprocessError, UnicodeError, RecursionError) as exc:
        print(json.dumps({'status': 'ERROR', 'message': str(exc)}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
