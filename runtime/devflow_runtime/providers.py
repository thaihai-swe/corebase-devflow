"""Inspect and invoke explicitly trusted optional local providers."""
from __future__ import annotations

import argparse
import json
import re
import shutil
import time
from pathlib import Path

from .common import kit_root
from .errors import EXIT_ERROR, EXIT_OK, classify_error, log_telemetry
from .limits import MAX_SOURCE_BYTES


def registry(root: Path) -> list[dict]:
    candidates = [
        root / 'shared/schemas/tool-providers-registry.json',
        root / '.corebase-devflow/shared/schemas/tool-providers-registry.json',
        kit_root() / 'shared/schemas/tool-providers-registry.json',
    ]
    for path in candidates:
        if path.is_file():
            data = json.loads(path.read_text(encoding='utf-8'))
            if not isinstance(data.get('providers'), list):
                raise ValueError('Invalid provider registry: ' + str(path))
            return data['providers']
    raise ValueError('Provider registry not found')


def configuration(root: Path) -> dict:
    path = root / '.corebase-devflow/config/tool-providers.md'
    if not path.is_file():
        return {}
    text = path.read_text(encoding='utf-8')
    if not text.startswith('---\n'):
        return {}
    result, category = {}, None
    for line in text.split('---', 2)[1].splitlines():
        m = re.fullmatch(r'  ([a-z-]+):\s*', line)
        if m:
            category = m[1]
            result[category] = {}
        m = re.fullmatch(r'    (active|mode):\s*([a-z0-9-]+)\s*', line)
        if m and category:
            result[category][m[1]] = m[2]
    return result


def inspect_providers(root: Path | str, provider_id: str | None = None) -> list[dict]:
    base = Path(root).resolve()
    config = configuration(base)
    items = []
    for provider in registry(base):
        if provider_id and provider['id'] != provider_id:
            continue
        selected = config.get(provider['category'], {})
        items.append({
            **provider,
            'available': shutil.which(provider['executable']) is not None,
            'active': selected.get('active') == provider['id'],
            'mode': selected.get('mode', 'optional'),
        })
    if provider_id and not items:
        raise ValueError('Unknown provider: ' + provider_id)
    return items


def run_provider(root: Path | str, provider_id: str, action: str, timeout: int = 60,
                 extra_args=None, trusted: bool = False) -> dict:
    import subprocess
    if not trusted:
        raise ValueError('Provider execution requires explicit --trust-project-registry')
    base = Path(root).resolve()
    provider = inspect_providers(base, provider_id)[0]
    if not provider['active']:
        raise ValueError('Provider is not selected in .corebase-devflow/config/tool-providers.md')
    command = provider.get('actions', {}).get(action)
    if not isinstance(command, list) or not command or any(not isinstance(x, str) or not x for x in command):
        raise ValueError('Unknown or invalid provider action: ' + action)
    if command[0] != provider['executable']:
        raise ValueError('Action executable does not match provider executable')
    command = command + (list(extra_args) if extra_args is not None else [])
    if not 1 <= timeout <= 600:
        raise ValueError('Timeout must be between 1 and 600 seconds')
    if not provider['available']:
        return {'status': 'DEFERRED' if provider['mode'] == 'optional' else 'BLOCKED',
                'reason': 'Provider executable is unavailable', 'command': command}
    try:
        proc = subprocess.run(command, cwd=base, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {'status': 'TIMEOUT', 'command': command, 'timeout_seconds': timeout}
    return {
        'status': 'PASS' if proc.returncode == 0 else 'FAIL',
        'command': command, 'exit_code': proc.returncode,
        'stdout': proc.stdout[:MAX_SOURCE_BYTES], 'stderr': proc.stderr[:MAX_SOURCE_BYTES],
    }


def main(argv=None) -> int:
    started = time.monotonic()
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='operation', required=True)
    for name in ('list', 'check', 'run'):
        p = sub.add_parser(name)
        p.add_argument('--root', default='.')
        if name in ('check', 'run'):
            p.add_argument('--provider', required=True)
        if name == 'run':
            p.add_argument('--action', required=True)
            p.add_argument('--timeout', type=int, default=60)
            p.add_argument('--trust-project-registry', action='store_true')
            p.add_argument('extra', nargs='*')
    args = parser.parse_args(argv)
    try:
        if args.operation == 'list':
            result = {'status': 'OK', 'providers': inspect_providers(args.root)}
        elif args.operation == 'check':
            result = {'status': 'OK', 'provider': inspect_providers(args.root, args.provider)[0]}
        else:
            result = run_provider(args.root, args.provider, args.action, args.timeout, args.extra, args.trust_project_registry)
        rendered = json.dumps(result, indent=2)
        print(rendered)
        log_telemetry(args.root, 'providers ' + args.operation, EXIT_OK, started, len(rendered.encode('utf-8')))
        return EXIT_OK
    except (ValueError, OSError) as exc:
        payload = classify_error(exc)
        rendered = json.dumps(payload, separators=(',', ':'))
        print(rendered)
        log_telemetry(args.root, 'providers ' + getattr(args, 'operation', 'unknown'), EXIT_ERROR, started, len(rendered.encode('utf-8')))
        return EXIT_ERROR


if __name__ == '__main__':
    raise SystemExit(main())
