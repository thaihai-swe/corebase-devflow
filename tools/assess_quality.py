"""Deterministic offline engineering-contract assessment; never claims production approval."""
from __future__ import annotations
import argparse
import json
import re
import hashlib
from pathlib import Path

DOMAINS = {'product_requirements':15, 'architecture':20, 'skill_contracts':20,
           'workflow_design':15, 'verification_security':20, 'documentation':10}

def assess(root):
    root = Path(root)
    mapping = json.loads((root/'docs/requirements/requirements-traceability.json').read_text())['requirements']
    baseline = (root/'docs/requirements/product-requirements.md').read_text()
    defined = set(re.findall(r'^\| (DF-[A-Z]+-\d+) \|', baseline, re.M))
    actual = [r['requirement_id'] for r in mapping]
    skills = sorted((root/'skills').glob('*/SKILL.md'))
    issues = []
    if len(actual) != len(set(actual)) or set(actual) != defined:
        issues.append('Requirement mappings are duplicated, missing or orphaned')
    if len(skills) != 16:
        issues.append('Expected 16 skill contracts')
    # SKILL.md is deliberately concise. Stage-specific instructions live in a
    # separate procedure and quality checklist; validate the actual package design.
    required_sections = ('## Required context and entry', '## Work method',
      '## Decision rules and boundaries', '## Output and handoff')
    for skill in skills:
        folder = skill.parent
        procedure = folder / 'references/procedure.md'
        checklist = folder / 'references/quality-checklist.md'
        contract = folder / 'references/contract.json'
        if not all(p.is_file() for p in (procedure, checklist, contract)):
            issues.append(str(folder.relative_to(root))+': incomplete skill package')
            continue
        content = procedure.read_text()
        for section in required_sections:
            if section not in content:
                issues.append(str(procedure.relative_to(root))+': missing '+section)
        if '## Stage-specific acceptance' not in checklist.read_text():
            issues.append(str(checklist.relative_to(root))+': no stage acceptance checklist')
    missing_verification = []
    for r in mapping:
        if not (root/'skills'/r['owner_skill']/'SKILL.md').is_file():
            issues.append('Unknown owning skill for '+r['requirement_id'])
        if not r.get('verification') or not r.get('limitations'):
            issues.append('Missing verification specification for '+r['requirement_id'])
    for name in ('architecture/architecture-overview.md','architecture/architecture-decisions.md',
                 'workflows/workflow-overview.md','user-guide/skill-selection.md',
                 'design/validation-design.md','requirements/non-functional-requirements.md'):
        if not (root/'docs'/name).is_file():
            issues.append('Missing documentation '+name)
    # Require the agreed lean maintainer docs layout; never accept legacy authority trees.
    required_domains = {'product', 'requirements', 'architecture',
                        'design', 'workflows', 'user-guide', 'reference'}
    current_domains = {p.name for p in (root / 'docs').iterdir() if p.is_dir()} if (root / 'docs').is_dir() else set()
    # Preserve user-owned visualization assets in the uploaded baseline.
    unsupported = current_domains - required_domains - {'visualization'}
    missing = required_domains - current_domains
    if unsupported or missing:
        issues.append('Unexpected/missing documentation domains: ' + repr(sorted(unsupported | missing)))
    if (root / 'engineer-docs').exists():
        issues.append('Legacy engineer-docs directory must be removed')
    # This is a readiness checklist, not a quality score derived from automated pass counts.
    return {'schema':'devflow-offline-assessment-v1', 'scope':'internal-offline-only',
       'requirements_defined':len(defined),'requirements_mapped':len(set(actual)&defined),
       'skill_contracts':len(skills),'dimensions':DOMAINS, 'findings':issues,
       'verification_unavailable':missing_verification,
       'verification_coverage':'NOT_AUTOMATED',
       'structural_status':'PASS' if not issues else 'FAIL',
       'quality_gate':'PASS' if not issues else 'FAIL',
       'numeric_quality_score':None,'external_host_discovery':'NOT_EVALUATED',
       'project_pilots':'NOT_EVALUATED','release_approval':'NOT_EVALUATED'}

def compare_context_strategies(fixture):
    """Compare identical source snapshots; raw bytes are never model tokens."""
    if not isinstance(fixture,dict) or not isinstance(fixture.get('tasks'),list) or not fixture['tasks']:
        raise ValueError('Comparison requires tasks')
    reports=[]
    for task in fixture['tasks']:
        sources=task.get('sources',[])
        catalog={}
        if not isinstance(sources,list) or not sources:raise ValueError('Task requires canonical source snapshot')
        for item in sources:
            if not isinstance(item,dict) or set(item)-{'id','content','required','required_fragments'} or not {'id','content','required'}.issubset(item) or not isinstance(item['id'],str) or not isinstance(item['content'],str) or type(item['required']) is not bool or item['id'] in catalog:
                raise ValueError('Invalid source corpus')
            fragments = item.get('required_fragments', [])
            if not isinstance(fragments, list) or any(not isinstance(f,str) or not f or f not in item['content'] for f in fragments):
                raise ValueError('Invalid fixture correctness fragments')
            catalog[item['id']]=item
        required={k for k,v in catalog.items() if v['required']}
        strategies=task.get('strategies',{})
        if not isinstance(strategies,dict) or set(strategies)!={'full_document','progressive','scoped'}:
            raise ValueError('Comparison requires full_document, progressive, scoped')
        reports_by_strategy={}
        for label,selections in strategies.items():
            if not isinstance(selections,list):raise ValueError('Selections must be lists')
            seen_pairs=set();seen_sources=set();selected_bytes=0;unnecessary_bytes=0;duplicate_bytes=0
            by_source={}; selected_chars=0
            for row in selections:
                if not isinstance(row,dict) or set(row)!={'source_id','excerpt'}:raise ValueError('Invalid selection')
                sid=row['source_id'];snippet=row['excerpt'];source=catalog.get(sid)
                if not source or not isinstance(snippet,str) or not snippet or snippet not in source['content']:
                    raise ValueError('Selection is not grounded in canonical source')
                selected_bytes+=len(snippet.encode('utf-8'))
                selected_chars+=len(snippet)
                by_source.setdefault(sid, []).append(snippet)
                key=(sid,snippet)
                if key in seen_pairs:duplicate_bytes+=len(snippet.encode('utf-8'))
                if not source['required']:unnecessary_bytes+=len(snippet.encode('utf-8'))
                seen_pairs.add(key);seen_sources.add(sid)
            missing_fragments = {sid: [f for f in catalog[sid].get('required_fragments', []) if not any(f in excerpt for excerpt in by_source.get(sid, []))] for sid in required}
            missing_fragments = {sid: values for sid,values in missing_fragments.items() if values}
            coverage=len(required & seen_sources)
            precision=len(required & seen_sources)/len(seen_sources) if seen_sources else None
            reports_by_strategy[label]={'required_sources_found':coverage,'required_sources_total':len(required),
                'required_recall':coverage/len(required) if required else 1.0,
                'source_relevance_precision':precision,'selected_excerpt_bytes':selected_bytes, 'selected_excerpt_chars': selected_chars,
                'retrieved_excerpt_count': len(selections), 'missing_required_fragments': missing_fragments,
                'duplicate_excerpt_bytes':duplicate_bytes,
                'unnecessary_excerpt_bytes':unnecessary_bytes+duplicate_bytes,
                'coverage_sufficient':required.issubset(seen_sources) and not missing_fragments}
        telemetry=task.get('host_telemetry')
        if telemetry is None:
            token_report={'status':'NOT_MEASURED','model_input_token_difference':'NOT_MEASURED'}
        else:
            if not isinstance(telemetry,dict) or set(telemetry)!=set(strategies):
                raise ValueError('Telemetry must specify each strategy')
            models=set();readings={}
            for k,v in telemetry.items():
                if not isinstance(v,dict) or set(v)!={'origin','model_id','input_tokens'} or v['origin']!='host-telemetry' or type(v['input_tokens']) is not int or v['input_tokens']<0 or not isinstance(v['model_id'],str) or not v['model_id']:
                    raise ValueError('Unverifiable host token provenance')
                models.add(v['model_id']);readings[k]=v['input_tokens']
            if len(models)!=1:raise ValueError('Model differs across strategies; token comparison invalid')
            token_report={'status':'HOST_REPORTED_UNAUDITED','model_id':next(iter(models)),
                          'input_tokens':readings,
                          'model_input_token_difference':readings['full_document']-readings['scoped'],
                          'note':'Values supplied by fixture, not authenticated by this checker'}
        reports.append({'task_id':task.get('id','UNKNOWN'),
                        'source_snapshot_sha256': hashlib.sha256(json.dumps(sources,sort_keys=True).encode()).hexdigest(),
                        'strategies':reports_by_strategy,'token_comparison':token_report,
                        'quality_outcome':'NOT_EVALUATED',
                        'competitive_superiority':'NOT_ESTABLISHED'})
    return {'schema':'devflow-context-comparison-v1','basis':'same-snapshot-offline-selection',
            'results':reports,'model_quality':'NOT_EVALUATED',
            'note':'Source relevance uses fixture labels, not semantic judgments; byte metrics are not tokens.'}


def instruction_inventory(root):
    """Available file bytes, never an assertion about hidden host/model loading."""
    root = Path(root)
    entries = {}
    for skill in sorted((root / 'skills').glob('*/SKILL.md')):
        entries[skill.parent.name] = {
            'entry_bytes': skill.stat().st_size,
            'supporting_bytes_available': sum((skill.parent / 'references' / name).stat().st_size
                                              for name in ('contract.json', 'procedure.md', 'quality-checklist.md'))}
    return {'origin': 'observed-repository-file-bytes', 'project_agents_bytes': (root / 'AGENTS.md').stat().st_size,
            'selected_skills': entries, 'effective_host_instruction_bytes': 'NOT_MEASURED',
            'model_input_tokens': 'NOT_MEASURED', 'cached_tokens': 'NOT_MEASURED',
            'cache_write_tokens': 'NOT_MEASURED', 'actual_cost': 'NOT_MEASURED',
            'note': 'One selected skill; supporting files are read only when applicable. File bytes are not model tokens.'}



def benchmark_transport(root, repeats=7):
    """Measure actual local subprocess transport on an identical synthetic source."""
    import statistics
    import subprocess
    import sys
    import tempfile
    import time
    if type(repeats) is not int or not 1 <= repeats <= 30:
        raise ValueError('Benchmark repeats must be 1..30')
    root = Path(root).resolve()
    cli = root / 'runtime/context_harness/cli.py'
    ids = ['REQ-%03d' % i for i in range(1, 9)]
    text = '# Synthetic requirements\n\n' + '\n\n'.join(
        '- ' + identifier + ': Preserve scoped behavior.\n'
        '  Validate the input boundary.\n  Record the observed outcome.\n'
        '  Reject unsupported inputs.' for identifier in ids) + '\n'
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / 'requirements.md'
        source.write_text(text, encoding='utf-8')
        base = [sys.executable, str(cli), 'sources', '--project', folder, '--file', 'requirements.md']
        selection = [arg for identifier in ids for arg in ('--id', identifier)]
        scenarios = {'batch_default':[base + selection], 'batch_compact':[base + selection + ['--compact']],
                     'individual_default':[base + ['--id', i] for i in ids]}
        durations = {k:[] for k in scenarios}
        sizes = {k:[] for k in scenarios}
        expected = None
        for iteration in range(repeats):
            labels = list(scenarios)
            points = labels[iteration % len(labels):] + labels[:iteration % len(labels)]
            for label in points:
                start = time.perf_counter()
                responses = [subprocess.run(command, capture_output=True, check=True, timeout=15)
                             for command in scenarios[label]]
                durations[label].append((time.perf_counter() - start)*1000)
                sizes[label].append(sum(len(r.stdout) for r in responses))
                observed = {}
                for response in responses:
                    result = json.loads(response.stdout)
                    if result['status'] != 'RETRIEVED' or not result['mandatory_context_complete']:
                        raise ValueError('Benchmark fixture retrieval incomplete')
                    for item in result['sources']:
                        excerpt = item['excerpt']
                        lines = excerpt['lines']
                        if result.get('excerpt_line_encoding') == 'number-text-pairs-v1':
                            lines = [dict(line=n, text=t) for n,t in lines]
                        observed[item['reference']] = (item['sha256'], item['status'], lines)
                if set(observed) != set(ids) or (expected is not None and observed != expected):
                    raise ValueError('Benchmark content, provenance or required-ID coverage changed')
                expected = observed
    return {'schema':'devflow-transport-benchmark-v1', 'basis':'local synthetic fixture; Python subprocess startup included',
            'python_version':sys.version.split()[0], 'repeats_per_strategy':repeats,
            'required_ids':len(ids), 'equivalent_selected_content':True,
            'strategies':{k:{'cli_calls_per_sample':len(scenarios[k]),
                             'median_stdout_bytes':statistics.median(sizes[k]),
                             'median_elapsed_ms':round(statistics.median(durations[k]),2)} for k in scenarios},
            'actual_model_tokens':'NOT_MEASURED', 'provider_cache':'NOT_MEASURED',
            'actual_model_cost':'NOT_MEASURED', 'engineering_correctness':'NOT_EVALUATED'}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',default=str(Path(__file__).resolve().parent.parent))
    parser.add_argument('--output')
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--compare-context',help='Offline three-strategy context comparison fixture JSON')
    mode.add_argument('--skill-inventory',action='store_true',help='Derive input and output inventory from skill contracts')
    mode.add_argument('--benchmark-feature',action='store_true',help='Run scripted scoped feature fixture')
    mode.add_argument('--benchmark-transport',action='store_true',help='Run bounded local transport benchmark')
    parser.add_argument('--repeats',type=int,default=7,help='Transport benchmark samples per strategy')
    args=parser.parse_args()
    from skill_evaluation import inventory, fixture
    if args.skill_inventory or args.benchmark_feature:
        result = inventory(args.root) if args.skill_inventory else fixture(args.root)
        report = json.dumps(result, indent=2)+'\n'
        if args.output: Path(args.output).write_text(report)
        print(report,end='')
        return 0
    result=(benchmark_transport(args.root,args.repeats) if args.benchmark_transport else
            compare_context_strategies(json.loads(Path(args.compare_context).read_text(encoding='utf-8'))) if args.compare_context else assess(args.root))
    report=json.dumps(result,indent=2)+'\n'
    if args.output: Path(args.output).write_text(report)
    print(report,end='')
    if args.benchmark_transport:
        return 0
    if args.compare_context:
        return 0 if all(v['strategies']['scoped']['coverage_sufficient'] for v in result['results']) else 2
    return 0 if result['quality_gate']=='PASS' else 1
if __name__=='__main__': raise SystemExit(main())
