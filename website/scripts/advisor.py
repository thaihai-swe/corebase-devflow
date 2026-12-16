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
            result = route('auto', [risk] if risk else [], [scope] if scope else [], intent)
            routes[f'{intent}:{scope}:{risk}'] = {k: result[k] for k in ('depth', 'starting_prompt')}
print(json.dumps({'intents': {k: v[0] for k, v in INTENTS.items()}, 'scopes': scopes, 'risks': risks, 'routes': routes}))
