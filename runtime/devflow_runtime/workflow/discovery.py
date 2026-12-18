"""Opt-in source inspection. Candidates never stand in for reviewed authority."""
from pathlib import Path
import re

from ..common import bounded_command
from ..context.sources import extract_local_imports, read_source, safe_file
from .overview import inventory
from .router import route

HINTS = {
    'billing': r'payment|invoice|refund|billing',
    'authorization': r'permission|authorize|access_control|role_required',
    'migration': r'migrations?|alter table',
    'public-interface': r'openapi|graphql|public api|webhook',
    'security': r'password|credential|authenticate',
    'sensitive-data': r'personal.data|social.security|passport',
    'production': r'production|deployment|rollout',
}


def related(base, targets):
    """Only inspect tracked names. Do not scan arbitrary file contents or run project tools."""
    try:
        result = bounded_command(['git', 'ls-files', '-z', '--cached'], base, timeout=3, maximum=524288)
        if result.exit_code or result.interruption:
            return None
        names = result.stdout.decode('utf-8').split('\0')
    except (ValueError, OSError):
        return None
    stems = {Path(p).stem.lower() for p in targets if len(Path(p).stem) >= 3}
    matches = []
    for name in names:
        if not name or name in targets or not any(stem in name.lower() for stem in stems):
            continue
        try:
            if not safe_file(base, name, False).is_file():
                continue
        except (ValueError, OSError):
            continue
        matches.append(name)
        if len(matches) == 24:
            break
    return matches


def inspect_route(project, targets, *, risk_flags=(), signals=(), intent=None):
    base = Path(project).resolve()
    if not 1 <= len(targets) <= 8:
        raise ValueError('Inspect 1–8 project sources')
    observations, candidates = [], set()
    for path in dict.fromkeys(targets):
        text, digest = read_source(base, path, 65536)
        hints = sorted(key for key, pattern in HINTS.items() if re.search(pattern, path + '\n' + text, re.I))
        candidates.update(hints)
        observations.append({'path': path, 'digest': digest, 'risk_hints': hints,
                             'imports': extract_local_imports(base, path, text)})
    advice = route(risk_flags=set(risk_flags) | candidates, signals=signals, intent=intent)
    advice.update(risk_assessment='DECLARED_AND_HEURISTIC', declared_risks=sorted(set(risk_flags)),
                  inspected=observations, related_tracked_names=related(base, targets), markers=inventory(base),
                  coverage='PARTIAL', omission_review=[])
    advice['activities'].append('Check callers, existing decisions, tests and project commands. '
                                'Inspect unresolved dependencies before narrowing scope; hints are not authority.')
    return advice
