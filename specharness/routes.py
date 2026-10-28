"""Bundled skill contracts and project selection overrides."""
from __future__ import annotations

from .policy import DELIVERY, OUTPUTS, artifact_problems, review_problems, stage_problems, strict
from .registry import SKILLS
from .state import ContractError

ENTRY = ('SPECIFYING', 'DESIGNING', 'DESIGN_APPROVED', 'TEST_PLANNED', 'IMPLEMENTING', 'VERIFYING')
EXIT = ('SPEC_REVIEW', 'DESIGN_REVIEW', 'TEST_PLANNED', 'TASKS_READY', 'VERIFYING', 'VERIFYING')
START = (('SELECTED', 'SPECIFYING'), ('SPEC_APPROVED', 'DESIGNING'), ('DESIGN_APPROVED',),
         ('TEST_PLANNED',), ('TASKS_READY', 'IMPLEMENTING'), ('VERIFYING',))
REQUIRED = ((), OUTPUTS[:1], OUTPUTS[:2], OUTPUTS[:3], OUTPUTS[:4], OUTPUTS[:5])
HEADINGS = {
    'feature_specification': ('Scope and explicit exclusions', 'Acceptance criteria (binary observable AC IDs)', 'Source control and review'),
    'technical_design': ('Approved feature and constraints', 'Data and control flow', 'Security and trust boundaries'),
    'test_specification': ('Acceptance criteria coverage', 'Explicit test scenarios', 'Execution and evidence contract'),
    'implementation_tasks': ('Objective and boundary', 'Ordered tasks', 'Review and handoff'),
    'implementation_record': ('Objective and boundary', 'Execution results', 'Review and handoff'),
    'verification_report': ('Environment and evaluated revision', 'Test execution summary (actual, never assumed)', 'Gate decision, reviewer and date'),
}
SUPPORT_OUTPUTS = {
    'product-init': ('project_profile',), 'product-discover': ('discovery_report',),
    'product-define': ('product_definition', 'software_requirements'),
    'architecture-design': ('system_architecture',), 'planning-roadmap': ('roadmap',),
    'planning-milestone': ('milestone_requirements', 'development_step'), 'architecture-decision': ('architecture_decision',),
    'system-knowledge': ('project_memory',), 'system-maintain': ('harness_diagnostics',),
    'quality-release': ('release_readiness',),
}
SUPPORT_HANDOFFS = {
    'product-init': ('product-discover','product-define','engineering-specify'),
    'product-discover': ('product-define','engineering-specify'), 'product-define': ('architecture-design',),
    'architecture-design': ('planning-roadmap','engineering-specify'), 'planning-roadmap': ('planning-milestone',),
    'planning-milestone': ('engineering-specify',), 'architecture-decision': ('engineering-design',),
    'system-knowledge': ('system-maintain',), 'quality-release': ('system-knowledge',),
}
FOUNDATION = ('project-context.md', 'glossary.md', 'code-design.md', 'engineering-conventions.md')


def contract(skill):
    if not isinstance(skill, str) or not skill.strip():
        raise ContractError('Skill ID required')
    name = skill.removeprefix('devflow-')
    if not skill.startswith('devflow-') or name not in SKILLS:
        return {'skill': skill, 'name': '', 'required_artifacts': [], 'outputs': [], 'handoffs': [],
                'foundation': list(FOUNDATION), 'sources': [], 'search_paths': [],
                'channel_budgets': {'rules': 4000, 'project': 4000, 'artifacts': 8000, 'retrieved': 4000}}
    route = {'skill': skill, 'name': name, 'required_artifacts': [], 'outputs': list(SUPPORT_OUTPUTS.get(name, ())),
             'handoffs': ['devflow-'+s for s in SUPPORT_HANDOFFS.get(name,())], 'foundation': list(FOUNDATION), 'sources': [], 'search_paths': [],
             'channel_budgets': {'rules': 4000, 'project': 4000, 'artifacts': 8000, 'retrieved': 4000}}
    if name in DELIVERY:
        i = DELIVERY.index(name)
        route.update(required_artifacts=list(REQUIRED[i]), outputs=[OUTPUTS[i]],
                     entry=ENTRY[i], exit=EXIT[i], start=list(START[i]),
                     handoffs=['devflow-' + DELIVERY[i + 1]] if i + 1 < len(DELIVERY) else ['devflow-quality-release','devflow-system-knowledge'])
    return route


def prerequisites(root, db, target, route):
    task = db.get('tasks', {}).get(target)
    if not task or not strict(task):return []
    problems = []
    for kind in route['required_artifacts']:
        problems.extend(artifact_problems(root, db, target, kind, approved=kind in OUTPUTS[:2]))
    if route['name'] in DELIVERY:
        index = DELIVERY.index(route['name'])
        for previous in DELIVERY[:index]:
            if previous not in task.get('completed_stages',[]):problems.append('Earlier delivery stage is incomplete: '+previous)
            else:problems.extend(stage_problems(root,db,target,previous))
        for stage in ('spec', 'design')[:min(index, 2)]:
            problems.extend(review_problems(root, db, target, stage))
        if index == 0 and not any(target in s.get('required_for', []) or '*' in s.get('required_for', []) for s in db['sources'].values()):
            problems.append('Specification requires a registered request source')
    return problems
