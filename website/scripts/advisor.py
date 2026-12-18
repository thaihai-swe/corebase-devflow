"""Render static choices from the CLI router for the documentation build."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'runtime'))
from devflow_runtime.workflow.router import INTENTS, RISKS, route

scopes = ['', 'localized', 'cross-module', 'architecture']
risks = ['', *RISKS]
routes = {}
for intent in INTENTS:
    for scope in scopes:
        for risk in risks:
            result = route(risk_flags=[risk] if risk else [], signals=[scope] if scope else [], intent=intent)
            routes[f'{intent}:{scope}:{risk}'] = {k: result[k] for k in ('first_skill', 'starting_prompt', 'safeguards')}
skills = []
for entry in sorted((Path(__file__).resolve().parents[2] / 'skills').glob('*/SKILL.md')):
    name = entry.parent.name
    description = next(line for line in entry.read_text(encoding='utf-8').splitlines() if line.startswith('description: '))
    group = name.split('-')[1]
    category = 'Product & Planning' if group in ('product', 'planning') else group.title()
    skills.append({'name': name, 'category': category, 'desc': description.split(': ', 1)[1]})
print(json.dumps({'skills': skills, 'intents': {k: v[0] for k, v in INTENTS.items()}, 'scopes': scopes, 'risks': risks, 'routes': routes}))
