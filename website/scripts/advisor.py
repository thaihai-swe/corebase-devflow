"""Render static choices from the CLI router for the documentation build."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'runtime'))
from devflow_runtime import __version__
from devflow_runtime.frontmatter import parse_yaml_frontmatter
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
    meta, _, error = parse_yaml_frontmatter(entry.read_text(encoding='utf-8'))
    contract = json.loads((entry.parent / 'references/contract.json').read_text(encoding='utf-8'))
    if error or not meta or meta.get('name') != name or contract.get('skill') != name:
        raise ValueError(f'{entry}: {error or "skill identity mismatch"}')
    description = meta.get('description')
    if not isinstance(description, str) or not description.strip():
        raise ValueError(f'{entry}: missing skill description')
    group = name.split('-')[1]
    category = 'Product & Planning' if group in ('product', 'planning') else group.title()
    skills.append({'name': name, 'category': category, 'desc': description})
print(json.dumps({'version': __version__, 'skills': skills, 'intents': {k: v[0] for k, v in INTENTS.items()}, 'scopes': scopes, 'risks': risks, 'routes': routes}))
