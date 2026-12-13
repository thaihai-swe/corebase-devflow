"""Inspect and invoke explicitly trusted optional local providers."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

from .common import CommandCapture, atomic_write, bounded_command, bounded_json, bounded_read, kit_root, project_file, resolve_feature_workspace
from .context.sources import redact, redact_command, scrub
from .errors import EXIT_ERROR, EXIT_OK, EXIT_REVIEW, classify_error, log_telemetry
from .limits import MAX_SOURCE_BYTES


def registry(root: Path) -> list[dict]:
    candidates = [
        (root, 'shared/schemas/tool-providers-registry.json'),
        (root, '.corebase-devflow/shared/schemas/tool-providers-registry.json'),
        (kit_root(), 'shared/schemas/tool-providers-registry.json'),
    ]
    for base, relative in candidates:
        path = project_file(base, relative)
        if path.exists():
            items = bounded_json(path).get('providers')
            if not isinstance(items, list) or len(items) > 64:
                raise ValueError('Invalid provider registry')
            seen, preferred = set(), set()
            for item in items:
                if (not isinstance(item, dict) or not provider_name(item.get('id'))
                        or not provider_name(item.get('category')) or item['id'] in seen
                        or not valid_argument(item.get('executable')) or not isinstance(item.get('actions'), dict)):
                    raise ValueError('Invalid or duplicate provider entry')
                kind = item.get('integration', 'cli')
                if kind not in ('cli', 'host-plugin') or item.get('tier', 'custom') not in ('preferred', 'compatibility', 'custom'):
                    raise ValueError('Invalid provider integration or tier')
                if item['id'] == 'context-mode' and kind != 'host-plugin':
                    raise ValueError('Context Mode must be a host plugin')
                if kind == 'host-plugin' and item['actions']:
                    raise ValueError('Host plugins cannot declare executable actions')
                if item.get('tier') == 'preferred':
                    if item['category'] in preferred:
                        raise ValueError('Only one preferred provider per category')
                    preferred.add(item['category'])
                for name, command in item['actions'].items():
                    if (not provider_name(name) or not isinstance(command, list) or not command
                            or len(command) > 128 or not all(valid_argument(arg) for arg in command)
                            or command[0] != item['executable']):
                        raise ValueError('Invalid provider action')
                seen.add(item['id'])
            return items
    raise ValueError('Provider registry not found')


def provider_name(value) -> bool:
    return isinstance(value, str) and bool(re.fullmatch(r'[a-z0-9][a-z0-9-]{0,63}', value))


def valid_argument(value) -> bool:
    return isinstance(value, str) and 0 < len(value) <= 4096 and not any(c in value for c in ('\0', '\r', '\n'))


def configuration(root: Path) -> dict:
    path = project_file(root, '.corebase-devflow/config/tool-providers.md')
    if not path.exists():
        return {}
    if not path.is_file():
        raise ValueError('Provider configuration must be a regular file')
    raw = bounded_read(path, MAX_SOURCE_BYTES + 1)
    if len(raw) > MAX_SOURCE_BYTES:
        raise ValueError('Provider configuration exceeds size limit')
    lines = raw.decode('utf-8').splitlines()
    if not lines or lines[0] != '---':
        return {}
    if '---' not in lines[1:]:
        raise ValueError('Provider configuration has unclosed frontmatter')
    result, category, in_providers, seen_providers = {}, None, False, False
    for line in lines[1:lines.index('---', 1)]:
        line = line.split('#', 1)[0].rstrip()
        if not line:
            continue
        if not line.startswith((' ', '\t')):
            if line == 'providers:' and seen_providers:
                raise ValueError('Duplicate providers section')
            in_providers, category = line == 'providers:', None
            seen_providers = seen_providers or in_providers
            continue
        if not in_providers:
            continue
        m = re.fullmatch(r'  ([a-z0-9][a-z0-9-]{0,63}):', line)
        if m:
            category = m[1]
            if category in result:
                raise ValueError('Duplicate provider category')
            result[category] = {}
            continue
        m = re.fullmatch(r'    (active|mode):\s*([a-z0-9-]+)', line)
        if (not m or not category or m[1] in result[category] or not provider_name(m[2])
                or (m[1] == 'mode' and m[2] not in ('optional', 'required'))):
            raise ValueError('Invalid provider setting')
        result[category][m[1]] = m[2]
    if 'review' in result and 'code-review' in result:
        raise ValueError('Use only code-review or its legacy review alias, not both')
    return result


def inspect_providers(root: Path | str, provider_id: str | None = None) -> list[dict]:
    base = Path(root).resolve()
    config = configuration(base)
    items = []
    for provider in registry(base):
        if provider_id and provider['id'] != provider_id:
            continue
        category = provider['category']
        if provider['id'] == 'open-code-review' and category in ('review', 'code-review'):
            selected = config.get('code-review', config.get('review', {}))
        else:
            selected = config.get(category, {})
        host_only = provider.get('integration') == 'host-plugin'
        items.append({
            **provider,
            'integration': 'host-plugin' if host_only else 'cli',
            'readiness': 'VERIFY_IN_HOST' if host_only else 'EXECUTABLE_ONLY',
            'available': shutil.which(provider['executable']) is not None,
            'active': selected.get('active') == provider['id'],
            'mode': selected.get('mode', 'optional'),
        })
    if provider_id and not items:
        raise ValueError('Unknown provider: ' + provider_id)
    return items


def run_provider(root: Path | str, provider_id: str, action: str, timeout: int = 60,
                 extra_args=None, trusted: bool = False, work_id: str | None = None) -> dict:
    if not trusted:
        raise ValueError('Provider execution requires explicit --trust-project-registry')
    if not provider_name(provider_id) or not provider_name(action):
        raise ValueError('Invalid provider or action name')
    if extra_args is not None and not isinstance(extra_args, (tuple, list)):
        raise ValueError('Invalid provider arguments')
    base = Path(root).resolve()
    provider = inspect_providers(base, provider_id)[0]
    if provider['integration'] == 'host-plugin':
        raise ValueError('Host plugin: configure and verify in the coding host; providers run is unavailable')
    if not provider['active']:
        raise ValueError('Provider is not selected in .corebase-devflow/config/tool-providers.md')
    command = provider.get('actions', {}).get(action)
    if not isinstance(command, list) or not command or any(not isinstance(x, str) or not x for x in command):
        raise ValueError('Unknown or invalid provider action: ' + action)
    if command[0] != provider['executable']:
        raise ValueError('Action executable does not match provider executable')
    extra = list(extra_args) if extra_args is not None else []
    if len(extra) > 128 or not all(valid_argument(arg) for arg in extra):
        raise ValueError('Invalid provider arguments')
    if provider_id == 'gitnexus' and action in ('query', 'context', 'impact'):
        if len(extra) != 1 or not extra[0].strip() or extra[0].lstrip().startswith('-'):
            raise ValueError('Supply one search string or symbol after --')
    if provider_id == 'gitnexus' and action in ('status', 'index-only') and extra:
        raise ValueError('This GitNexus action takes no arguments')
    command = command + extra
    if type(timeout) is not int or not 1 <= timeout <= 600:
        raise ValueError('Timeout must be between 1 and 600 seconds')
    display_command = redact_command(command)
    ev_path = None
    if work_id:
        work = resolve_feature_workspace(base, work_id)
        ev_path = project_file(work, f'evidence/{provider_id}-{action}-{uuid.uuid4().hex}.log')
    if not provider['available']:
        return {'status': 'DEFERRED' if provider['mode'] == 'optional' else 'BLOCKED',
                'reason': 'Provider executable is unavailable', 'command': display_command}
    if ev_path:
        ev_path.parent.mkdir(parents=True, exist_ok=True)
        with ev_path.open('xb') as reserved:
            reserved.write(b'Provider run reserved; evidence not finalized.\n')
    try:
        proc = bounded_command(command, base, timeout=timeout, maximum=MAX_SOURCE_BYTES)
    except OSError:
        proc = CommandCapture(b'', b'', None, 'COMMAND_UNAVAILABLE')
    reason = proc.interruption
    try:
        stdout, stderr = proc.stdout.decode('utf-8'), proc.stderr.decode('utf-8')
    except UnicodeDecodeError:
        stdout, stderr = proc.stdout.decode('utf-8', 'replace'), proc.stderr.decode('utf-8', 'replace')
        reason = reason or 'INVALID_UTF8'
    stdout_clean, stderr_clean = redact(stdout), redact(stderr)
    res = {
        'status': 'BLOCKED' if reason else 'PASS' if proc.exit_code == 0 else 'FAIL',
        'command': display_command, 'exit_code': proc.exit_code,
        'stdout': stdout_clean, 'stderr': stderr_clean,
    }
    if reason:
        res['reason'] = reason
    if reason == 'TIMEOUT':
        res['status'] = 'TIMEOUT'
        res['timeout_seconds'] = timeout
    if reason == 'COMMAND_UNAVAILABLE' and provider['mode'] == 'optional':
        res['status'] = 'DEFERRED'
    if ev_path:
        ts = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        log_text = (
            f'# provider={provider_id} action={action} status={res["status"]} exit_code={proc.exit_code} utc={ts}\n'
            f'# reason={reason} command={json.dumps(display_command)}\n\n'
            f'## stdout\n{stdout_clean}\n\n## stderr\n{stderr_clean}\n'
        ).encode('utf-8')
        atomic_write(ev_path, log_text, prefix='.prov-')
        res['evidence_path'] = ev_path.relative_to(base).as_posix()
        res['sha256'] = 'sha256:' + hashlib.sha256(log_text).hexdigest()
    return res


def main(argv=None) -> int:
    started = time.monotonic()
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='operation', required=True)
    for name in ('list', 'check', 'run'):
        p = sub.add_parser(name)
        p.add_argument('--root', default='.')
        if name == 'list':
            p.add_argument('--preferred', action='store_true', help='Show one recommended integration per purpose')
        if name in ('check', 'run'):
            p.add_argument('--provider', required=True)
        if name == 'run':
            p.add_argument('--action', required=True)
            p.add_argument('--timeout', type=int, default=60)
            p.add_argument('--work-id', help='Save redacted provider evidence receipt under artifacts/work/<work>/evidence/')
            p.add_argument('--trust-project-registry', action='store_true')
            p.add_argument('extra', nargs='*')
    args = parser.parse_args(argv)
    try:
        if args.operation == 'list':
            result = {'status': 'OK', 'providers': inspect_providers(args.root)}
            if args.preferred:
                result['providers'] = [p for p in result['providers'] if p.get('tier') == 'preferred']
            listed = result['providers']
        elif args.operation == 'check':
            result = {'status': 'OK', 'provider': inspect_providers(args.root, args.provider)[0]}
            listed = [result['provider']]
        else:
            result = run_provider(args.root, args.provider, args.action, args.timeout,
                                  args.extra, args.trust_project_registry, work_id=args.work_id)
            listed = []
        for provider in listed:
            provider['actions'] = {action: redact_command(command) for action, command in provider['actions'].items()}
        rendered = json.dumps(scrub(result), indent=2)
        print(rendered)
        rc = EXIT_REVIEW if result.get('status') in ('FAIL', 'BLOCKED', 'TIMEOUT') else EXIT_OK
        log_telemetry(args.project if hasattr(args, 'project') else args.root, 'providers ' + args.operation, rc, started, len(rendered.encode('utf-8')))
        return rc
    except (ValueError, OSError) as exc:
        payload = classify_error(exc)
        rendered = json.dumps(payload, separators=(',', ':'))
        print(rendered)
        log_telemetry(args.root, 'providers ' + getattr(args, 'operation', 'unknown'), EXIT_ERROR, started, len(rendered.encode('utf-8')))
        return EXIT_ERROR


if __name__ == '__main__':
    raise SystemExit(main())
