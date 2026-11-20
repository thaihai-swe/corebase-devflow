"""Inspect and invoke optional providers without engineering harness state."""
from __future__ import annotations

import sys
from pathlib import Path
_runtime_home = Path(__file__).resolve().parent
for _folder in (_runtime_home, _runtime_home / 'validators', _runtime_home / 'context_harness'):
    sys.path.insert(0, str(_folder))

import argparse
import json
import re
import shutil
import subprocess

_runtime = Path(__file__).resolve().parent
KIT = _runtime.parent if _runtime.name == 'runtime' else _runtime


def registry(root):
    project = root / 'shared/tool-providers-registry.json'
    central = root / '.corebase-devflow/shared/tool-providers-registry.json'
    candidates = [project, central]
    if not project.is_file() and not central.is_file():
        hosts = sorted(path for path in root.glob('*/shared/tool-providers-registry.json') if path.is_file())
        if len(hosts) > 1:
            raise ValueError('Found multiple host registries; create an explicit project registry at ' + str(project))
        candidates += hosts
    candidates += [KIT / 'shared/tool-providers-registry.json']
    for path in candidates:
        if path.is_file():
            data = json.loads(path.read_text())
            if not isinstance(data.get('providers'), list):
                raise ValueError('Invalid provider registry: ' + str(path))
            return data['providers']
    raise ValueError('Provider registry not found')


def configuration(root):
    path = root / 'docs/project/tool-providers.md'
    if not path.is_file():
        return {}
    text = path.read_text()
    if not text.startswith('---\n'):
        return {}
    result = {}
    category = None
    for line in text.split('---', 2)[1].splitlines():
        match = re.fullmatch(r'  ([a-z-]+):\s*', line)
        if match:
            category = match[1]
            result[category] = {}
        match = re.fullmatch(r'    (active|mode):\s*([a-z0-9-]+)\s*', line)
        if match and category:
            result[category][match[1]] = match[2]
    return result


def inspect(root, provider_id=None):
    config = configuration(root)
    items = []
    for provider in registry(root):
        if provider_id and provider['id'] != provider_id:
            continue
        selected = config.get(provider['category'], {})
        items.append({**provider,
                      'available': shutil.which(provider['executable']) is not None,
                      'active': selected.get('active') == provider['id'],
                      'mode': selected.get('mode', 'optional')})
    if provider_id and not items:
        raise ValueError('Unknown provider: ' + provider_id)
    return items


def run(root, provider_id, action, timeout=60, extra_args=None, trusted=False):
    if not trusted:
        raise ValueError("Provider execution requires explicit --trust-project-registry; review command and project registry first")
    provider = inspect(root, provider_id)[0]
    if not provider['active']:
        raise ValueError('Provider is not selected in docs/project/tool-providers.md')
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
        process = subprocess.run(command, cwd=root, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {'status': 'TIMEOUT', 'command': command, 'timeout_seconds': timeout}
    return {'status': 'PASS' if process.returncode == 0 else 'FAIL', 'command': command,
            'exit_code': process.returncode, 'stdout': process.stdout, 'stderr': process.stderr}


def main():
    parser = argparse.ArgumentParser(description=__doc__, epilog='For run, pass extra action arguments after --.')
    parser.add_argument('operation', choices=('list', 'check', 'run'))
    parser.add_argument('--root', type=Path, default=Path('.'))
    parser.add_argument('--provider')
    parser.add_argument('--action')
    parser.add_argument('--timeout', type=int, default=60)
    parser.add_argument('--trust-project-registry', action='store_true', help='Explicitly acknowledge that the project registry supplies executable commands')
    argv = sys.argv[1:]
    separator = argv.index('--') if '--' in argv else len(argv)
    args = parser.parse_args(argv[:separator])
    extra_args = argv[separator + 1:]
    if separator < len(argv) and args.operation != 'run':
        parser.error('extra arguments are only supported for run')
    if args.operation != 'list' and not args.provider:
        parser.error('--provider is required')
    if args.operation == 'run' and not args.action:
        parser.error('--action is required')
    try:
        result = run(args.root.resolve(), args.provider, args.action, args.timeout, extra_args, trusted=args.trust_project_registry) if args.operation == 'run' else inspect(args.root.resolve(), args.provider)
    except (OSError, ValueError) as error:
        parser.exit(1, str(error) + '\n')
    print(json.dumps(result, indent=2))
    if isinstance(result, dict) and result['status'] in {'FAIL', 'BLOCKED', 'TIMEOUT'}:
        parser.exit(1)


if __name__ == '__main__':
    main()
