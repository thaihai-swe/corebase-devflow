"""Read-only repository inventory and restart information."""
from __future__ import annotations

from ..common import load_project_paths, project_file
from ..context.sources import read_source, safe_file
from ..tasks.authorization import authorize
from ..tasks.lifecycle import IMPLEMENT
from .living_specs import preview
from .recovery import recovery_findings


def inventory(project, module=None):
    docs = load_project_paths(project)['docs_root']
    groups = {
        'guidance': ('AGENTS.md', 'CONTRIBUTING.md', 'README.md', '.editorconfig'),
        'knowledge': tuple(f'{docs}/{name}' for name in ('index.md', 'README.md', 'requirements.md',
                       'architecture.md', 'adr', 'project/conventions.md', 'engineering/conventions.md', 'requirements/index.md', 'design/overview.md',
                       'project/project-profile.md', 'architecture/overview.md', 'product/requirements.md')),
        'build': ('Makefile', 'justfile', 'package.json', 'pyproject.toml', 'go.mod', 'Cargo.toml',
                  'pom.xml', 'build.gradle', 'build.gradle.kts', 'CMakeLists.txt', 'composer.json', 'Gemfile', 'global.json'),
        'automation': ('.github/workflows', '.gitlab-ci.yml', 'Jenkinsfile', '.corebase-devflow/config/quality-gates.json'),
        'boundaries': ('src', 'apps', 'packages', 'services', 'modules', 'tests', 'migrations', 'api'),
    }
    groups['contracts'] = ('openapi.yaml', 'openapi.json', 'schema.graphql', 'proto', 'contracts')
    groups['practices'] = ('pytest.ini', 'ruff.toml', '.prettierrc', 'eslint.config.js', 'tsconfig.json',
                           'CODEOWNERS', '.github/CODEOWNERS', 'docs/CODEOWNERS')
    if module:
        if not safe_file(project, module, False).is_dir():
            raise ValueError('Expected an existing module directory')
        groups = {group: tuple(module + '/' + ref for ref in refs) for group, refs in groups.items()}
    observed, unknown = {}, []
    for group, refs in groups.items():
        observed[group] = []
        for ref in refs:
            try:
                path = project_file(project, ref)
                if path.is_file() or path.is_dir():
                    observed[group].append(ref)
            except (ValueError, OSError):
                unknown.append(ref)
    return {'schema': 'devflow-inventory', 'observed': observed, 'unknown': unknown,
            'not_observed': [k for k, values in observed.items() if not values],
            'scope': ('Known root markers only' if not module else 'Known markers under ' + module)
                     + '; confirm owners, commands and boundaries from source.',
            'state_mutated': False, 'approval': 'NOT_EVALUATED'}


def resume_details(project, work, wid, data, ready):
    delta = 'MISSING_REQUIREMENTS'
    if project_file(work, 'requirements.md').is_file():
        text, _ = read_source(project, (work / 'requirements.md').relative_to(project).as_posix())
        delta = preview(project, wid, text)['status']
    findings = recovery_findings(work, data)
    checks, permissions = {}, {}
    for task in (data or {}).get('tasks', []):
        execution = task['execution']
        for check in execution['checks']:
            result = check['result']
            checks[result] = checks.get(result, 0) + 1
        if execution['status'] != 'in_progress':
            continue
        tid = task['id']
        permissions[tid] = 'REVIEW_REQUIRED'
        try:
            if data['plan']['approval'] != 'APPROVED' or execution.get('plan_revision') != data['plan']['revision']:
                continue
            authorize(data, tid, project, data['plan']['approval_ref'], 'approve', 'reviewer')
            record = authorize(data, tid, project, execution['authorization'], 'start', IMPLEMENT)
            if record['actor'] == execution.get('actor'):
                permissions[tid] = 'START_RECEIPT_MATCHES'
        except (ValueError, OSError, KeyError, TypeError):
            continue
    return {'delta': delta, 'recovery': findings, 'recorded_checks': checks, 'start_receipts': permissions,
            'ready_tasks': ready['ready_tasks'] if ready else [], 'blocked_tasks': ready['blocked_tasks'] if ready else [],
            'task_issues': ready['task_issues'] if ready else {}, 'expected': ready['expected'] if ready else None}


def reconciliation(knowledge):
    """Report project-wide declarations separately from work-specific gates."""
    edges = knowledge['knowledge_map']['edges']
    pending = sorted({e['from'] for e in edges if e['state'] != 'CURRENT_AS_CHECKED'})
    conflicts = [f for f in knowledge['findings'] if f.get('code') == 'KNOWLEDGE_BASELINE_CONFLICT']
    return {'status': 'REVIEW_REQUIRED' if pending or conflicts else ('CHECKED_REFERENCES' if edges else 'UNKNOWN'),
            'documents': pending, 'conflicts': conflicts, 'scope': 'PROJECT_DECLARATIONS_ONLY',
            'suggested_manual_skill': 'devflow-system-knowledge' if pending or conflicts else None}


def engineering_status(project, wid, data, states, release=None):
    """Join declared criteria to ledger evidence without inferring approval."""
    from ..validators.check_cli import run_check, run_check_docs
    from ..validators.release import check_release

    check = run_check(project, wid, include_spec=True)
    spec = check['specification']
    criteria = spec['criteria']
    tasks = {}
    for task in (data or {}).get('tasks', []):
        for ac in task['spec']['ac']:
            tasks.setdefault(ac, []).append(task['id'])
    verification = {key: [] for key in ('failed', 'stale', 'blocked', 'not_run', 'passed', 'unmapped')}
    for ac, row in criteria.items():
        row['tasks'] = tasks.get(ac, [])
        results = {states.get(tid, 'not_run') for tid in row['tasks']}
        outcome = next((key for key in ('failed', 'stale', 'blocked') if key in results), None)
        if not outcome:
            outcome = 'passed' if results == {'passed'} else ('not_run' if results else 'unmapped')
        verification[outcome].append(ac)
    knowledge = run_check_docs(project, knowledge_map=True)
    edges = knowledge['knowledge_map']['edges']
    operational = {'status': 'NOT_EVALUATED'}
    if release:
        issues, digest = check_release(project, release)
        operational = {'status': 'REVIEW_REQUIRED' if issues else 'STRUCTURALLY_CHECKED',
                       'folder': release, 'digest': digest, 'findings': issues, 'evidence_verified': False}
    return {'reconciliation': reconciliation(knowledge), 'specification': spec, 'verification': verification,
            'planned': sum(bool(row['tests']) for row in criteria.values()),
            'undeclared_criteria': sorted(tasks.keys() - criteria.keys()),
            'findings': check['findings'], 'release': operational,
            'project_knowledge': {'edges_checked': len(edges), 'findings': knowledge['findings'],
                                  'changed': sorted({e['to'] for e in edges if e['state'] == 'CHANGED'})}}


def engineering_action(report, item):
    for finding in report['findings']:
        if finding['severity'] == 'MUST_BLOCK':
            return finding['code'] + ': ' + finding['message']
    if report['undeclared_criteria']:
        return 'Reconcile undeclared ledger criterion ' + report['undeclared_criteria'][0]
    if item['blockers']:
        return item['blockers'][0]
    for state, verb in [('failed', 'Review failure for'), ('stale', 'Reverify'),
                        ('blocked', 'Resolve verification blocker for')]:
        if report['verification'][state]:
            return verb + ' ' + report['verification'][state][0]
    if item['tasks'] and report['verification']['unmapped']:
        return 'Review missing task coverage for ' + report['verification']['unmapped'][0]
    if report['release']['status'] == 'REVIEW_REQUIRED':
        return 'Review release evidence: ' + report['release']['findings'][0]['message']
    return None
