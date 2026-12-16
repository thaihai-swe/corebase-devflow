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
                       'architecture.md', 'adr', 'project/conventions.md',
                       'project/project-profile.md', 'architecture/overview.md', 'product/requirements.md')),
        'build': ('Makefile', 'justfile', 'package.json', 'pyproject.toml', 'go.mod', 'Cargo.toml',
                  'pom.xml', 'build.gradle', 'build.gradle.kts', 'CMakeLists.txt', 'composer.json', 'Gemfile', 'global.json'),
        'automation': ('.github/workflows', '.gitlab-ci.yml', 'Jenkinsfile', '.corebase-devflow/config/quality-gates.json'),
        'boundaries': ('src', 'apps', 'packages', 'services', 'modules', 'tests', 'migrations', 'api'),
    }
    if module:
        if not safe_file(project, module, False).is_dir():
            raise ValueError('Expected an existing module directory')
        groups['contracts'] = ('openapi.yaml', 'openapi.json', 'schema.graphql', 'proto', 'contracts')
        groups['practices'] = ('pytest.ini', 'ruff.toml', '.prettierrc', 'eslint.config.js', 'tsconfig.json',
                               'CODEOWNERS', '.github/CODEOWNERS')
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
    return {'schema': 'devflow-inventory-v1', 'observed': observed, 'unknown': unknown,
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
