"""Read-only repository inventory and restart information."""
from __future__ import annotations

from collections import defaultdict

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


def attention(item):
    """Return all applicable signals; a blocked plan can also have stale tests."""
    if item['delivery_status'] == 'INCONSISTENT':
        yield 'inconsistent'
        return
    recovery = {row['code'] for row in item.get('recovery', []) if row['blocking']}
    if recovery & {'INTERRUPTED_WRITE', 'UNFINISHED_CHECK'}:
        yield 'interrupted_write'
    if recovery - {'INTERRUPTED_WRITE', 'UNFINISHED_CHECK'}:
        yield 'unsafe_or_incomplete_scan'
    if 'UNRESOLVED' in item['applicability'].values():
        yield 'missing_inputs'
    if 'REVIEW_REQUIRED' in item['applicability'].values():
        yield 'document_review'
    tasks = item['tasks']
    if tasks and tasks['plan_approval'] != 'APPROVED':
        yield 'plan_approval'
    if tasks and tasks['blocked']:
        yield 'blocked_task'
    if item['stale_tasks']:
        yield 'stale_evidence'
    if 'failed' in item['verification_states'].values():
        yield 'failed_verification'
    if item['delivery_status'] in ('VERIFICATION_BLOCKED', 'AWAITING_VERIFICATION'):
        yield 'verification_needed'
    if item['delivery_status'] in ('VERIFIED', 'AWAITING_HUMAN_REVIEW'):
        yield 'human_review'
    if item['delivery_status'] in ('BLOCKED', 'REVIEW_REQUIRED') or item.get('task_issues'):
        yield 'review_required'


def factory_summary(items):
    groups = defaultdict(list)
    for item in items:
        for key in attention(item):
            groups[key].append(item['work_id'])
    ledgers = [i['tasks'] for i in items if 'total' in (i['tasks'] or {})]
    fields = ('total', 'pending', 'in_progress', 'implemented', 'blocked', 'verified_passed',
              'stale', 'mapped_acs', 'mapped_acs_verified')
    return {
        'active': len(items), 'readable_ledgers': len(ledgers),
        'review_required': sum(i['continuation_status'] == 'REVIEW_REQUIRED' for i in items),
        'tasks': {key: sum(t[key] for t in ledgers) for key in fields} if ledgers else None,
        'attention': dict(sorted(groups.items())),
        'outcomes': {key: 'NOT_MEASURED' for key in
                     ('first_pass_acceptance', 'review_duration', 'rework_rate', 'escaped_defects')},
    }


# A signal is a reason to investigate, not proof of a shared root cause.
_PREVENTION = {
    'inconsistent': ('Reconcile workspace identity and damaged records with their owner.',
                     'An invalid ledger must never contribute a passing result.'),
    'interrupted_write': ('Inspect actual side effects before resuming an interrupted write.',
                          'Interrupt a disposable run before completion. Resume must stop for reconciliation.'),
    'unsafe_or_incomplete_scan': ('Review evidence paths and scan limits before relying on this record.',
                                  'Simulate an incomplete scan. Confirm it cannot clear the recovery gate.'),
    'blocked_task': ('Inspect the task blocker and confirm its prerequisite with the owner.',
                     'Remove the prerequisite in a fixture and check that the task cannot proceed.'),
    'failed_verification': ('Compare failing evidence with the acceptance criterion and the implementation revision.',
                            'Reproduce the failed behavior alongside a passing control before proposing a fix.'),
    'stale_evidence': ('Identify the changed input and obtain new independent evidence for that revision.',
                       'Change a reviewed input in a fixture. The previous PASS must no longer count.'),
}


def improvements(status):
    """Derive review candidates from the same observations as the dashboard."""
    grouped = defaultdict(list)
    for item in status['items']:
        for signal in attention(item):
            if signal not in _PREVENTION:
                continue
            source = {'work_id': item['work_id'], 'path': item['path']}
            if signal in ('failed_verification', 'stale_evidence'):
                state = 'failed' if signal == 'failed_verification' else 'stale'
                source['task_ids'] = [k for k, v in item['verification_states'].items() if v == state]
            grouped[signal].append(source)
    proposals = []
    for signal, (review, regression) in _PREVENTION.items():
        if signal in grouped:
            proposals.append({'signal': signal, 'sources': grouped[signal], 'review': review,
                              'regression': regression, 'scope': 'PROJECT', 'decision': 'PROPOSED'})
    return {'schema': 'devflow-improvements', 'status': 'REVIEW_REQUIRED' if proposals else 'OK',
            'work_count': status['work_count'], 'proposals': proposals, 'approval': 'NOT_EVALUATED',
            'state_mutated': False, 'next_skill_auto_invoked': False}
