"""Deterministic offline engineering-contract assessment; never claims production approval."""
from __future__ import annotations
import argparse
import ast
import json
import re
from pathlib import Path

DOMAINS = {'product_requirements':15, 'architecture':20, 'skill_contracts':20,
           'workflow_design':15, 'verification_security':20, 'documentation':10}

def assess(root):
    root = Path(root)
    mapping = json.loads((root/'docs/02-requirements/requirements-traceability.json').read_text())['requirements']
    baseline = (root/'docs/02-requirements/product-requirements.md').read_text()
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
    # Verify that traceability entries name actual test methods; a nonempty string is not evidence.
    declared_tests = set()
    for file in sorted((root / 'tests').glob('test_*.py')) + sorted((root / 'tools').glob('*selftest*.py')):
        tree = ast.parse(file.read_text(encoding='utf-8'))
        for cls in tree.body:
            if isinstance(cls, ast.ClassDef):
                for method in cls.body:
                    if isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)) and method.name.startswith('test_'):
                        declared_tests.add(cls.name + '.' + method.name)
    missing_verification = []
    for r in mapping:
        if r.get('verification') not in declared_tests:
            missing_verification.append(r['requirement_id'] + ': ' + str(r.get('verification')))
        if not (root/'skills'/r['owner_skill']/'SKILL.md').is_file():
            issues.append('Unknown owning skill for '+r['requirement_id'])
        if not r.get('verification') or not r.get('limitations'):
            issues.append('Missing verification specification for '+r['requirement_id'])
    for name in ('03-architecture/architecture-overview.md','03-architecture/architecture-decisions.md',
                 '05-workflows/workflow-overview.md','06-user-guide/skill-selection.md',
                 '04-design/validation-design.md','02-requirements/non-functional-requirements.md'):
        if not (root/'docs'/name).is_file():
            issues.append('Missing documentation '+name)
    # Require the agreed lean maintainer docs layout; never accept legacy authority trees.
    required_domains = {'01-product', '02-requirements', '03-architecture',
                        '04-design', '05-workflows', '06-user-guide', 'reference'}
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
       'verification_coverage':'PARTIAL' if missing_verification else 'MAPPED_TO_PRESENT_TESTS',
       'structural_status':'PASS' if not issues else 'FAIL',
       'quality_gate':'PASS' if not issues and not missing_verification else 'FAIL',
       'numeric_quality_score':None,'external_host_discovery':'NOT_EVALUATED',
       'project_pilots':'NOT_EVALUATED','release_approval':'NOT_EVALUATED'}

def benchmark_context(fixture):
    """Offline comparison of selected excerpts, not model execution or tokens."""
    tasks=fixture.get('tasks') if isinstance(fixture,dict) else None
    if not isinstance(tasks,list) or not tasks:
        raise ValueError('Benchmark must define nonempty tasks list')
    results=[]
    for task in tasks:
        sources=task.get('sources',[])
        if not isinstance(sources,list) or not sources:
            raise ValueError('Each task requires source snapshot')
        catalog={}
        for src in sources:
            if not isinstance(src,dict) or set(src)!={'id','content','required'} or not isinstance(src['id'],str) or not isinstance(src['content'],str) or type(src['required']) is not bool or src['id'] in catalog:
                raise ValueError('Invalid or duplicate source in fixture')
            catalog[src['id']]=src
        required={sid for sid,src in catalog.items() if src['required']}
        measured={}
        for strategy in ('baseline','enhanced'):
            selections=task.get(strategy)
            if not isinstance(selections,list):raise ValueError('Missing '+strategy+' selections')
            observed=set();dup=set(); irrelevant_bytes=0;repeat_bytes=0;total_bytes=0
            for item in selections:
                if not isinstance(item,dict) or set(item)!={'source_id','excerpt'} or not isinstance(item['excerpt'],str):
                    raise ValueError('Selection must identify an exact source excerpt')
                sid=item['source_id']; content=catalog.get(sid)
                if not content or item['excerpt'] not in content['content']:
                    raise ValueError('Selection excerpt absent from immutable source snapshot')
                b=len(item['excerpt'].encode('utf-8'));total_bytes+=b
                key=(sid,item['excerpt'])
                if not content['required']:irrelevant_bytes+=b
                elif key in dup:repeat_bytes+=b
                dup.add(key);observed.add(sid)
            if required-observed:
                raise ValueError('Required sources omitted in '+strategy+': '+repr(sorted(required-observed)))
            measured[strategy]={'required_coverage':len(required & observed),'required_count':len(required),
                                'selected_excerpt_bytes':total_bytes,'unnecessary_excerpt_bytes':irrelevant_bytes+repeat_bytes,
                                'duplicate_excerpt_bytes':repeat_bytes}
        before=measured['baseline']['unnecessary_excerpt_bytes']
        after=measured['enhanced']['unnecessary_excerpt_bytes']
        reduction=(before-after)*100.0/before if before>0 else None
        results.append({'task_id':task.get('id','UNKNOWN'),'baseline':measured['baseline'],
                        'enhanced':measured['enhanced'],'unnecessary_byte_reduction_pct':reduction,
                        'model_input_tokens':'NOT_MEASURED','output_correctness':'NOT_EVALUATED'})
    measured=[r for r in results if r['unnecessary_byte_reduction_pct'] is not None]
    meets=bool(measured) and all(r['unnecessary_byte_reduction_pct']>=15 for r in measured)
    return {'schema':'devflow-context-benchmark-v1','kind':'controlled-offline-excerpt-fixture',
            'results':results,'target_minimum_unnecessary_byte_reduction_pct':15,
            'fixture_target_met':meets,'model_token_savings':'NOT_MEASURED',
            'model_quality':'NOT_EVALUATED'}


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
            if not isinstance(item,dict) or set(item)!={'id','content','required'} or not isinstance(item['id'],str) or not isinstance(item['content'],str) or type(item['required']) is not bool or item['id'] in catalog:
                raise ValueError('Invalid source corpus')
            catalog[item['id']]=item
        required={k for k,v in catalog.items() if v['required']}
        strategies=task.get('strategies',{})
        if not isinstance(strategies,dict) or set(strategies)!={'full_document','progressive','scoped'}:
            raise ValueError('Comparison requires full_document, progressive, scoped')
        reports_by_strategy={}
        for label,selections in strategies.items():
            if not isinstance(selections,list):raise ValueError('Selections must be lists')
            seen_pairs=set();seen_sources=set();selected_bytes=0;unnecessary_bytes=0;duplicate_bytes=0
            for row in selections:
                if not isinstance(row,dict) or set(row)!={'source_id','excerpt'}:raise ValueError('Invalid selection')
                sid=row['source_id'];snippet=row['excerpt'];source=catalog.get(sid)
                if not source or not isinstance(snippet,str) or not snippet or snippet not in source['content']:
                    raise ValueError('Selection is not grounded in canonical source')
                selected_bytes+=len(snippet.encode('utf-8'))
                key=(sid,snippet)
                if key in seen_pairs:duplicate_bytes+=len(snippet.encode('utf-8'))
                if not source['required']:unnecessary_bytes+=len(snippet.encode('utf-8'))
                seen_pairs.add(key);seen_sources.add(sid)
            coverage=len(required & seen_sources)
            precision=len(required & seen_sources)/len(seen_sources) if seen_sources else None
            reports_by_strategy[label]={'required_sources_found':coverage,'required_sources_total':len(required),
                'required_recall':coverage/len(required) if required else 1.0,
                'source_relevance_precision':precision,'selected_excerpt_bytes':selected_bytes,
                'duplicate_excerpt_bytes':duplicate_bytes,
                'unnecessary_excerpt_bytes':unnecessary_bytes+duplicate_bytes,
                'coverage_sufficient':required.issubset(seen_sources)}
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
                        'strategies':reports_by_strategy,'token_comparison':token_report,
                        'quality_outcome':'NOT_EVALUATED',
                        'competitive_superiority':'NOT_ESTABLISHED'})
    return {'schema':'devflow-context-comparison-v1','basis':'same-snapshot-offline-selection',
            'results':reports,'model_quality':'NOT_EVALUATED',
            'note':'Source relevance uses fixture labels, not semantic judgments; byte metrics are not tokens.'}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',default=str(Path(__file__).resolve().parent.parent))
    parser.add_argument('--output')
    parser.add_argument('--benchmark',help='Optional controlled source-excerpt benchmark JSON')
    parser.add_argument('--compare-context',help='Offline three-strategy context comparison fixture JSON')
    args=parser.parse_args()
    if args.benchmark and args.compare_context:parser.error('Choose only one benchmark mode')
    result=(compare_context_strategies(json.loads(Path(args.compare_context).read_text(encoding='utf-8'))) if args.compare_context
            else benchmark_context(json.loads(Path(args.benchmark).read_text(encoding='utf-8'))) if args.benchmark
            else assess(args.root))
    report=json.dumps(result,indent=2)+'\n'
    if args.output: Path(args.output).write_text(report)
    print(report,end='')
    if args.compare_context:
        return 0 if all(v['strategies']['scoped']['coverage_sufficient'] for v in result['results']) else 2
    if args.benchmark:
        return 0 if result['fixture_target_met'] else 1
    return 0 if result['quality_gate']=='PASS' else 1
if __name__=='__main__': raise SystemExit(main())
