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
    required_sections = ('## Preconditions and inputs','## Procedure','## Deliverables',
      '## Quality and safety gate','## Required entry, exit and resumption checks',
      '## Failure and ambiguity handling','## Handoff')
    for skill in skills:
        content = skill.read_text()
        for section in required_sections:
            if section not in content:
                issues.append(str(skill.relative_to(root))+': missing '+section)
    # Verify that traceability entries name actual test methods; a nonempty string is not evidence.
    declared_tests = set()
    for file in sorted((root / 'tests').glob('test_*.py')):
        tree = ast.parse(file.read_text(encoding='utf-8'))
        for cls in tree.body:
            if isinstance(cls, ast.ClassDef):
                for method in cls.body:
                    if isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)) and method.name.startswith('test_'):
                        declared_tests.add(cls.name + '.' + method.name)
    for r in mapping:
        if r.get('verification') not in declared_tests:
            issues.append('Verification method is missing: ' + str(r.get('verification')) + ' for ' + r['requirement_id'])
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
    if current_domains != required_domains:
        issues.append('Unexpected/missing maintainer documentation domains: ' + repr(sorted(current_domains ^ required_domains)))
    if (root / 'engineer-docs').exists():
        issues.append('Legacy engineer-docs directory must be removed')
    # This is a readiness checklist, not a quality score derived from automated pass counts.
    return {'schema':'devflow-offline-assessment-v1', 'scope':'internal-offline-only',
       'requirements_defined':len(defined),'requirements_mapped':len(set(actual)&defined),
       'skill_contracts':len(skills),'dimensions':DOMAINS, 'findings':issues,
       'structural_status':'PASS' if not issues else 'FAIL',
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


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',default=str(Path(__file__).resolve().parent.parent))
    parser.add_argument('--output')
    parser.add_argument('--benchmark',help='Optional controlled source-excerpt benchmark JSON')
    args=parser.parse_args()
    result=benchmark_context(json.loads(Path(args.benchmark).read_text(encoding='utf-8'))) if args.benchmark else assess(args.root)
    report=json.dumps(result,indent=2)+'\n'
    if args.output: Path(args.output).write_text(report)
    print(report,end='')
    if args.benchmark:
        return 0 if result['fixture_target_met'] else 1
    return 0 if result['structural_status']=='PASS' else 1
if __name__=='__main__': raise SystemExit(main())
