"""Maintainer offline assessment, transport benchmark, and prompt-layout diagnostics."""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'runtime'))

DOMAINS = {'product_requirements': 15, 'architecture': 20, 'skill_contracts': 20,
           'workflow_design': 15, 'verification_security': 20, 'documentation': 10}


def requirement_coverage(baseline: str, mapping: list[dict]) -> tuple[int, int, bool]:
    # The acceptance map cites requirement IDs again without a priority.
    ids = re.findall(r'^\| (DF-[A-Z]+-\d+) \| (?:MUST|SHOULD|MAY) \|', baseline, re.M)
    defined = set(ids)
    mapped = {row['requirement_id'] for row in mapping}
    complete = bool(ids) and len(ids) == len(defined) == len(mapping) and defined == mapped
    return len(defined), len(defined & mapped), complete


def assess(root: Path | str) -> dict:
    root = Path(root)
    mapping = json.loads((root / 'docs/specs/requirements-traceability.json').read_text(encoding='utf-8'))['requirements']
    baseline = (root / 'docs/specs/product-and-requirements.md').read_text(encoding='utf-8')
    defined, mapped, complete = requirement_coverage(baseline, mapping)
    skills = sorted((root / 'skills').glob('*/SKILL.md'))
    from devflow_runtime.validators.contracts import check_package
    issues = check_package(root)
    if not complete:
        issues.append('Requirement mappings are duplicated, missing or orphaned')
    if len(skills) != 16:
        issues.append('Expected 16 skill contracts')
    required_sections = ('## Required context and entry', '## Work method',
                         '## Decision rules and boundaries', '## Output and handoff', '## Acceptance checklist')
    for skill in skills:
        folder = skill.parent
        procedure = folder / 'references/procedure.md'
        contract = folder / 'references/contract.json'
        if not all(p.is_file() for p in (procedure, contract)):
            issues.append(str(folder.relative_to(root)) + ': incomplete skill package')
            continue
        content = procedure.read_text(encoding='utf-8')
        for section in required_sections:
            if section not in content:
                issues.append(str(procedure.relative_to(root)) + ': missing ' + section)
    test_index: dict[str, set[str]] = {}
    for test_file in sorted((root / 'tests').glob('test_*.py')) if (root / 'tests').is_dir() else []:
        tree = ast.parse(test_file.read_text(encoding='utf-8'))
        test_index[test_file.relative_to(root).as_posix()] = {
            node.name
            for cls in tree.body if isinstance(cls, ast.ClassDef)
            for node in cls.body if isinstance(node, ast.FunctionDef) and node.name.startswith('test_')
        }
    for r in mapping:
        if not (root / 'skills' / r['owner_skill'] / 'SKILL.md').is_file():
            issues.append('Unknown owning skill for ' + r['requirement_id'])
        if not r.get('verification') or not r.get('limitations'):
            issues.append('Missing verification specification for ' + r['requirement_id'])
        else:
            for rel_test, methods_str in re.findall(r'(tests/test_[A-Za-z0-9_]+\.py):\s*([A-Za-z0-9_,\s]+)', r['verification']):
                if rel_test not in test_index:
                    issues.append(f"{r['requirement_id']}: missing test file {rel_test}")
                    continue
                for method in re.findall(r'\btest_[A-Za-z0-9_]+\b', methods_str):
                    if method not in test_index[rel_test]:
                        issues.append(f"{r['requirement_id']}: missing test method {rel_test}::{method}")
    for name in ('specs/architecture.md', 'specs/system-design.md',
                 'specs/product-and-requirements.md', 'guides/workflows.md',
                 'guides/onboarding.md', 'reference/skills.md', 'reference/cli-and-api.md'):
        if not (root / 'docs' / name).is_file():
            issues.append('Missing documentation ' + name)
    required_domains = {'guides', 'reference', 'specs'}
    current_domains = {p.name for p in (root / 'docs').iterdir() if p.is_dir()} if (root / 'docs').is_dir() else set()
    unsupported = current_domains - required_domains - {'visualizations', 'examples', 'engineering', 'evaluation'}
    missing = required_domains - current_domains
    if unsupported or missing:
        issues.append('Unexpected/missing documentation domains: ' + repr(sorted(unsupported | missing)))
    return {
        'schema': 'devflow-offline-assessment', 'scope': 'internal-offline-only',
        'requirements_defined': defined, 'requirements_mapped': mapped,
        'skill_contracts': len(skills), 'dimensions': DOMAINS, 'findings': issues,
        'structural_status': 'PASS' if not issues else 'FAIL',
        'quality_gate': 'PASS' if not issues else 'FAIL',
        'numeric_quality_score': None, 'external_host_discovery': 'NOT_EVALUATED',
        'project_pilots': 'NOT_EVALUATED', 'release_approval': 'NOT_EVALUATED',
    }


def benchmark_transport(root: Path | str, repeats: int = 5) -> dict:
    if type(repeats) is not int or not 1 <= repeats <= 30:
        raise ValueError('Benchmark repeats must be 1..30')
    root = Path(root).resolve()
    env = dict(os.environ, PYTHONPATH=str(root / 'runtime'), PYTHONDONTWRITEBYTECODE='1')
    ids = [f'REQ-{i:03d}' for i in range(1, 9)]
    text = '# Synthetic requirements\n\n' + '\n\n'.join(
        f'- {identifier}: Preserve scoped behavior.\n  Validate the input boundary.\n  Record the observed outcome.\n  Reject unsupported inputs.'
        for identifier in ids
    ) + '\n'
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / 'requirements.md'
        source.write_text(text, encoding='utf-8')
        base = [sys.executable, '-m', 'devflow_runtime.context.cli', 'get', '--project', folder, '--file', 'requirements.md']
        selection = [arg for identifier in ids for arg in ('--id', identifier)]
        scenarios = {
            'batch_default': [base + selection],
            'batch_json': [base + selection + ['--format', 'json']],
            'batch_slim': [base + selection + ['--format', 'slim']],
            'individual_default': [base + ['--id', i] for i in ids],
        }
        durations = {k: [] for k in scenarios}
        sizes = {k: [] for k in scenarios}
        expected = None
        for iteration in range(repeats):
            labels = list(scenarios)
            points = labels[iteration % len(labels):] + labels[:iteration % len(labels)]
            for label in points:
                start = time.perf_counter()
                responses = [subprocess.run(command, capture_output=True, check=True, timeout=15, env=env)
                             for command in scenarios[label]]
                durations[label].append((time.perf_counter() - start) * 1000)
                sizes[label].append(sum(len(r.stdout) for r in responses))
                observed = {}
                for response in responses:
                    if label != 'batch_json':
                        text_out = response.stdout.decode('utf-8')
                        if 'status=RETRIEVED' not in text_out or 'complete=true' not in text_out:
                            raise ValueError('Slim benchmark retrieval incomplete')
                        current_ref = None
                        for raw_line in text_out.splitlines():
                            if raw_line.startswith('## '):
                                parts = [p.strip() for p in raw_line[3:].split('|')]
                                meta = dict(p.split('=', 1) for p in parts[1:] if '=' in p)
                                current_ref = meta['reference']
                                observed[current_ref] = (meta['status'], [])
                            elif current_ref and ': ' in raw_line and not raw_line.startswith('#'):
                                num, body = raw_line.split(': ', 1)
                                observed[current_ref][1].append({'line': int(num), 'text': body})
                        continue
                    result = json.loads(response.stdout)
                    if result['status'] != 'RETRIEVED' or not result['mandatory_context_complete']:
                        raise ValueError('Benchmark fixture retrieval incomplete')
                    for item in result['sources']:
                        ex = item['excerpt']
                        lines = ex['lines']
                        if result.get('excerpt_line_encoding') == 'number-text-pairs':
                            lines = [{'line': n, 'text': t} for n, t in lines]
                        observed[item['reference']] = (item['status'], lines)
                if set(observed) != set(ids) or (expected is not None and observed != expected):
                    raise ValueError('Benchmark content or required-ID coverage changed')
                expected = observed
    return {
        'schema': 'devflow-transport-benchmark',
        'basis': 'local synthetic fixture; Python subprocess startup included',
        'python_version': sys.version.split()[0], 'repeats_per_strategy': repeats,
        'required_ids': len(ids), 'equivalent_selected_content': True,
        'strategies': {k: {'cli_calls_per_sample': len(scenarios[k]),
                           'median_stdout_bytes': statistics.median(sizes[k]),
                           'median_elapsed_ms': round(statistics.median(durations[k]), 2)} for k in scenarios},
        'actual_model_tokens': 'NOT_MEASURED', 'provider_cache': 'NOT_MEASURED',
        'actual_model_cost': 'NOT_MEASURED', 'engineering_correctness': 'NOT_EVALUATED',
    }


def layout_hosts():
    from install_skills import HOST_SURFACES
    return tuple(surface['aliases'][0] for surface in HOST_SURFACES.values())


def offline_suite() -> dict:
    """Run every offline gate without invoking a host or short-circuiting failures."""
    checks = {
        'assessment_and_contracts': ['tools/assess_quality.py'],
        'context_cost': ['tools/context_cost.py'],
        'tests': ['-m', 'unittest', 'discover', '-s', 'tests'],
        'skill_scenarios': ['tools/run_skill_evals.py', '--mode', 'dry-run'],
        **{host + '_layout': ['tools/assess_quality.py', '--benchmark-feature', '--host', host]
           for host in layout_hosts()},
    }
    outcomes = {}
    for name, args in checks.items():
        run = subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True, text=True, check=False)
        outcomes[name] = 'PASS' if run.returncode == 0 else 'FAIL'
        if run.returncode or name == 'tests':
            print(name, run.stdout, run.stderr, file=sys.stderr)
    return {'scope': 'offline-only', 'checks': outcomes, 'model_executed': False,
            'quality_gate': 'PASS' if set(outcomes.values()) == {'PASS'} else 'FAIL'}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', default=str(ROOT))
    parser.add_argument('--output')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--offline-suite', action='store_true', help='Run all offline gates for this checkout')
    mode.add_argument('--skill-inventory', action='store_true')
    mode.add_argument('--benchmark-feature', action='store_true')
    mode.add_argument('--benchmark-transport', action='store_true')
    mode.add_argument('--prompt-layout', help='Maintainer diagnostic prompt-layout for SKILL')
    parser.add_argument('--project', default=str(ROOT))
    parser.add_argument('--work-id', default='FEAT-001')
    parser.add_argument('--repeats', type=int, default=5)
    parser.add_argument('--host', choices=layout_hosts())
    args = parser.parse_args()
    if args.host and not args.benchmark_feature:
        parser.error('--host requires --benchmark-feature')
    from skill_evaluation import fixture, inventory, prompt_layout
    if args.offline_suite:
        if Path(args.root).resolve() != ROOT:
            parser.error('--offline-suite runs only against this checkout')
        result = offline_suite()
    elif args.prompt_layout:
        result = prompt_layout(args.root, args.project, args.prompt_layout, args.work_id)
    elif args.skill_inventory:
        result = inventory(args.root)
    elif args.benchmark_feature:
        result = fixture(args.root, args.host or 'codex')
    elif args.benchmark_transport:
        result = benchmark_transport(args.root, args.repeats)
    else:
        result = assess(args.root)
    report = json.dumps(result, indent=2) + '\n'
    if args.output:
        Path(args.output).write_text(report, encoding='utf-8')
    print(report, end='')
    return 0 if result.get('quality_gate', 'PASS') == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
