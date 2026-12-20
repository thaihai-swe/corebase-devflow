"""Offline context regression gate. No live models, billing or provider APIs."""
from __future__ import annotations

import argparse
import hashlib
import json
import tempfile
from pathlib import Path

from skill_evaluation import ROOT, SLIM_BUDGETS, fixture, inventory
from install_skills import HOST_SURFACES, desired_files, starter_files
from devflow_runtime.validators.contracts import SKILL_INSTRUCTIONS
from devflow_runtime.context.formatters import present, render_slim
from devflow_runtime.context.handoff import create_handoff, resume_record
from devflow_runtime.context.retrieval import retrieve_sources
from devflow_runtime.context.reuse import reuse_plan


def profiles(encoder=None):
    core = (ROOT / 'shared/policies/core-protocol.md').read_bytes()
    rows = []
    for entry in inventory(ROOT)['skills']:
        root = ROOT / 'skills' / entry['skill']
        instructions = {name: (root / name).read_bytes() for name in SKILL_INSTRUCTIONS}
        bodies = [core, *instructions.values()]
        description = next(line for line in instructions['SKILL.md'].decode().splitlines() if line.startswith('description:'))
        rows.append({'skill': entry['skill'], 'entry_bytes': sum(map(len, bodies)),
                     'description_bytes': len(description.encode()),
                     'skill_bytes': len(instructions['SKILL.md']),
                     'procedure_bytes': len(instructions['references/procedure.md']),
                     'procedure_tokens': len(encoder.encode_ordinary(instructions['references/procedure.md'].decode()))
                     if encoder else 'NOT_MEASURED',
                     'description_tokens': len(encoder.encode_ordinary(description)) if encoder else 'NOT_MEASURED',
                     'templates_available_bytes': entry['template_bytes'],
                     'entry_tokens': sum(len(encoder.encode_ordinary(b.decode())) for b in bodies)
                     if encoder else 'NOT_MEASURED'})
    return rows


def host_footprint(encoder=None):
    """Installed bytes, not a claim about automatic loading or prompt caching."""
    with tempfile.TemporaryDirectory() as tmp:
        full = starter_files(Path(tmp))
        foundation = starter_files(Path(tmp), topics=())
    starter = foundation['AGENTS.md']
    footprints = {mode: {'files': len(files), 'bytes': sum(map(len, files.values()))}
                  for mode, files in (('foundation', foundation), ('full', full))}
    hosts = {}
    for host, surface in HOST_SURFACES.items():
        files = desired_files(host, include_shared=False)
        entries = [body for path, body in files.items() if path.endswith('/SKILL.md')]
        headers = [body.split(b'\n---\n', 1)[0] + b'\n---\n' for body in entries]
        hosts[surface['aliases'][0]] = {
            'skill_count': len(entries), 'frontmatter_bytes': sum(map(len, headers)),
            'frontmatter_tokens': sum(len(encoder.encode_ordinary(h.decode())) for h in headers)
            if encoder else 'NOT_MEASURED',
        }
    return {'empty_project_starters': footprints, 'starter_agents_bytes': len(starter),
            'starter_agents_tokens': len(encoder.encode_ordinary(starter.decode())) if encoder else 'NOT_MEASURED',
            'host_layouts': hosts}


def workflow_cost(rows):
    """Static instruction reads only; not host cache hits or billed tokens."""
    sizes = {row['skill']: row['entry_bytes'] for row in rows}
    shared = (ROOT / 'shared/policies/core-protocol.md').stat().st_size
    stages = ['engineering-specify', 'engineering-design', 'development-tasks',
              'development-implement', 'quality-verify']
    cold = sum(sizes['devflow-' + stage] for stage in stages)
    # Discovery is reported separately: descriptions are already part of SKILL.md.
    return {'stages': stages, 'protocol_bytes': shared, 'cold_bytes': cold,
            'all_entry_bytes': sum(sizes.values()),
            'all_description_bytes': sum(row['description_bytes'] for row in rows),
            'single_protocol_read_bytes': cold - shared * (len(stages) - 1)}


def benchmark(root, count):
    # Fixed selectors, scattered across a tree. Not a search or semantic relevance benchmark.
    expected = {0, count // 2, count - 1}
    for i in range(count):
        path = root / f'm{i}.py'
        path.write_text('def unrelated():\n    return 42\n' * 100 + f'def target_{i}():\n    return {i}\n')
    requests = [{'path': f'm{i}.py', 'symbol': f'target_{i}', 'reason': 'fixture'} for i in sorted(expected)]
    result = retrieve_sources(root, requests + requests)
    slim = render_slim(result)
    hits = sum(f'def target_{i}():' in slim and f'202:     return {i}\n' in slim + '\n' for i in expected)
    return {'repository_files': count, 'explicit_selector_recall': hits / len(expected),
            'deduplicated': len(result['deduplicated']), 'irrelevant_bodies': slim.count('def unrelated'),
            'slim_bytes': len(slim.encode()), 'complete': result['mandatory_context_complete']}


def handoff_cost(root):
    """Measure actual serialized views, including the cost of a changed-source follow-up."""
    work = root / 'artifacts/work/FEAT-001-demo'
    work.mkdir(parents=True)
    (work / 'requirements.md').write_bytes(b'# Requirements\n')
    skill = 'devflow-engineering-specify'
    refs = []
    plan = {'work_id': 'FEAT-001', 'selected_skill': skill, 'material_sources': refs}
    metrics = []
    for count in (0, 8, 32, 128):
        while len(refs) < count:
            name = f'source-{len(refs):03}.md'
            (root / name).write_bytes(b'example')
            refs.append({'path': name, 'role': 'requirements',
                         'digest': 'sha256:' + hashlib.sha256(b'example').hexdigest()})
        receipt = create_handoff(ROOT, root, skill, 'FEAT-001', source_plan=plan, persist=False)
        resumed = resume_record(root, receipt)
        row = {'sources': count}
        for op, result in [('create', receipt), ('resume', resumed)]:
            for fmt in ('json', 'slim'):
                output, text = present(result, fmt=fmt)
                if output.get('truncated'):
                    raise ValueError('Unexpected benchmark clipping')
                row[f'{op}_{fmt}_bytes'] = len(text.encode())
        metrics.append(row)
    name = refs[0]['path']
    (root / name).write_bytes(b'changed')
    changed = resume_record(root, receipt)
    follow = retrieve_sources(root, [{'path': name, 'reason': 'changed source'}])
    if name not in present(changed, fmt='slim')[1] or 'changed' not in render_slim(follow):
        raise ValueError('Missing changed source or follow-up content')
    recovery = {'operations': 2}
    for fmt in ('json', 'slim'):
        recovery[fmt + '_bytes'] = sum(len(present(op, fmt=fmt)[1].encode()) for op in (changed, follow))
    return {'views': metrics, 'changed_and_follow_up': recovery}


def session_cost(run):
    """One assembly, five task updates and one handoff; exclude fixture comparison calls."""
    implementation = [row for row in run['response_costs']
                      if row['operation'].startswith('standard:devflow-development-implement:')
                      or row['operation'] in ('task:start', 'task:check', 'task:progress', 'task:finish')]
    if [row['operation'].split(':')[-1] for row in implementation] != [
            'assemble', 'start', 'check', 'progress', 'check', 'finish', 'handoff']:
        raise ValueError('Implementation cost comparison requires the complete seven-response sequence')
    totals = {key: sum(row[key] for row in implementation) for key in implementation[0] if key != 'operation'}
    return {'basis': 'Same scripted observations projected as JSON and slim; not host usage',
            'implementation': totals, 'responses': run['response_costs'],
            'comparison_only_subset_of_cli_output': run['comparison_only_subset'],
            'fixture_limits_bytes_tokens': SLIM_BUDGETS}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--files', type=int, default=1000)
    parser.add_argument('--model', help='Optional locally installed tiktoken model mapping (may fetch encoding data)')
    parser.add_argument('--session', action='store_true', help='Measure scripted installed CLI output, not model usage')
    args = parser.parse_args()
    if not 3 <= args.files <= 10000:
        parser.error('choose 3–10000 files')
    encoder = None
    if args.model:
        try:
            import tiktoken
            encoder = tiktoken.encoding_for_model(args.model)
        except (ImportError, KeyError) as exc:
            parser.error(str(exc))
    rows = profiles(encoder)
    with tempfile.TemporaryDirectory() as tmp:
        observed = benchmark(Path(tmp), args.files)
        handoffs = handoff_cost(Path(tmp))
        bindings = {role: {'paths': ['source-000.md'], 'applicable': True}
                    for role in ('work_requirements', 'acceptance_criteria')}
        plan = reuse_plan(ROOT, tmp, 'devflow-engineering-design', 'FEAT-001', {'bindings': bindings})
        reads = plan['planning_observations']
    workflow = workflow_cost(rows)
    installation = host_footprint(encoder)
    session = fixture(ROOT, encoder=encoder) if args.session else None
    ok = (reads == {'unique_paths': 1, 'repeated_paths': 1} and all(r['create_slim_bytes'] <= 1024 and r['resume_slim_bytes'] <= 1024
              for r in handoffs['views']) and workflow['cold_bytes'] <= 29000 and
          workflow['all_description_bytes'] <= 1500 and len(rows) == 16 and
          max(r['entry_bytes'] for r in rows) <= 12288 and
          observed['complete'] and observed['explicit_selector_recall'] == 1 and
          observed['deduplicated'] == 3 and not observed['irrelevant_bodies'] and observed['slim_bytes'] <= 1024)
    print(json.dumps({'gate': 'PASS' if ok else 'FAIL',
                      'installation': installation, 'planning_observations': reads,
                      'scripted_cli_output': session['cli_transport'] if session else 'NOT_RUN',
                      'response_comparison': session_cost(session) if session else 'NOT_RUN',
                      'handoffs': handoffs, 'retrieval': observed, 'profiles': rows, 'instruction_workflow': workflow,
                      'tokenizer_model': args.model, 'host_tokens': 'NOT_MEASURED'}, indent=2))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
