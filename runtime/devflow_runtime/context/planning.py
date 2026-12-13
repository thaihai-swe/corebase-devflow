"""Local context budgets and bounded dependency-aware selector identity."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from ..limits import MAX_FRESHNESS_TOTAL_BYTES
from .sources import extract_local_imports, safe_file


# Context bytes, response bytes. Explicit caller overrides take precedence.
BUDGETS = {'scope': (4096, 8192), 'engineering': (12288, 24576),
           'evidence': (8192, 16384), 'deep': (32768, 65536)}


def operation_budget(args):
    profile = args.budget
    if profile == 'auto':
        if args.command == 'assemble':
            profile = 'evidence' if args.skill == 'devflow-quality-verify' else 'engineering'
        elif args.check_id or args.git_diff:
            profile = 'deep'
        elif args.evidence or args.failed_only or args.history:
            profile = 'evidence'
        elif args.task_id or args.outline:
            profile = 'scope'
        else:
            profile = 'engineering'
    if not profile:
        return {}
    context, response = BUDGETS[profile]
    return {'max_context_bytes': context, 'max_response_bytes': response}


def dependency_key(project, request, read):
    """Hash resolved local imports, never cache a selector on incomplete inspection."""
    if not request.get('symbol'):
        return ''
    path = request['path']
    if Path(path).suffix.lower() not in ('.py', '.js', '.jsx', '.ts', '.tsx'):
        return None
    try:
        content, digest = read(path)
        if digest != request['expected_digest']:
            return None
        imports = extract_local_imports(project, path, content)
        if len(imports) >= 32:
            return None
        dependencies = []
        total = 0
        for item in imports:
            locator = item['path']
            total += safe_file(project, locator).stat().st_size
            if total > MAX_FRESHNESS_TOTAL_BYTES:
                return None
            dependencies.append((locator, read(locator)[1]))
        return hashlib.sha256(json.dumps(dependencies).encode()).hexdigest()
    except (ValueError, OSError):
        return None


def opposing_requirements(sources):
    """Conservative same-ID, same-action modal polarity check on selected text only."""
    rule = re.compile(r'^\s*[-* ]*((?:AC|REQ|FR|NFR)-[\w.-]+)[: |]+(.+?)\s+(?:must|shall)\s+(not\s+)?(.+)$', re.I)
    claims = {}
    for source in sources:
        if not source['path'].lower().endswith('.md'):
            continue
        for line in (source.get('excerpt') or source).get('lines', []):
            match = rule.match(' '.join(line['text'].split()))
            if match:
                ident, subject, negative, action = match.groups()
                key = (ident.upper(), subject.casefold(), action.casefold().rstrip('.'))
                claims.setdefault(key, {}).setdefault(bool(negative), set()).add(source['path'])
    return [{'id': key[0], 'paths': sorted(rows[True] | rows[False])}
            for key, rows in claims.items() if len(rows) == 2]
