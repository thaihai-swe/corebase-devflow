"""Consent-based OCR CLI setup. No reviews, model setup or project commands."""
from __future__ import annotations

import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import tempfile

OCR_PACKAGE = '@alibaba-group/open-code-review@latest'
OCR_REGISTRY = 'https://registry.npmjs.org'
PROBE_TIMEOUT = 15
INSTALL_TIMEOUT = 180
MAX_OUTPUT = 65536


def run_command(command, *, timeout=PROBE_TIMEOUT, env=None):
    """Keep setup outside the project; bound captured output and execution time.

    Never return raw package-manager output (it can contain user configuration).
    POSIX timeouts stop the process group, including npm's postinstall children.
    """
    with tempfile.TemporaryDirectory(prefix='devflow-ocr-') as cwd, tempfile.TemporaryFile() as output:
        try:
            process = subprocess.Popen(command, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                                       stdout=output, stderr=subprocess.STDOUT,
                                       start_new_session=os.name != 'nt')
            try:
                code = process.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                if os.name == 'nt':
                    try:
                        subprocess.run(['taskkill', '/PID', str(process.pid), '/T', '/F'],
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)
                    except (OSError, subprocess.TimeoutExpired):
                        process.kill()
                else:
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                process.wait()
                return {'exit_code': None, 'error': 'timed out; inspect installation before retrying'}
        except OSError:
            return {'exit_code': None, 'error': 'could not execute command'}
        size = output.tell()
        output.seek(0)
        return {'exit_code': code, 'output': output.read(MAX_OUTPUT).decode('utf-8', errors='replace'),
                'truncated': size > MAX_OUTPUT}


def _probe(command):
    result = run_command(command)
    if result['exit_code'] != 0 or result.get('truncated'):
        return None, {'command': command, 'exit_code': result['exit_code'],
                      'error': result.get('error', 'command failed or output exceeded setup limit')}
    return result['output'], None


def check_ocr(executable):
    """Capability checks only. READY is not evidence that a review was performed."""
    details = {'executable': executable, 'mode': 'delegation'}
    commands = [[executable, '--version'], [executable, 'delegate', 'preview', '--help'],
                [executable, 'delegate', 'rule', '--help']]
    outputs = []
    for command in commands:
        output, error = _probe(command)
        if error:
            return {**details, 'status': 'BLOCKED', 'reason': 'OCR capability check failed', 'failure': error}
        outputs.append(output)
    version = re.search(r'\b(\d+)\.(\d+)\.(\d+)\b', outputs[0])
    if not version or tuple(map(int, version.groups())) < (1, 9, 0):
        return {**details, 'status': 'BLOCKED', 'reason': 'OCR >= 1.9.0 with JSON delegation is required'}
    details['version'] = version.group(0)
    for output in outputs[1:]:
        if not all(flag in output for flag in ('--format', 'json', '--from', '--to', '--commit', '--repo')):
            return {**details, 'status': 'BLOCKED', 'reason': 'Missing JSON delegation capabilities'}
    git = shutil.which('git')
    output, error = _probe([git, '--version']) if git else (None, {'error': 'git not found'})
    version = re.search(r'\b(\d+)\.(\d+)\.(\d+)\b', output or '')
    if error or not version or tuple(map(int, version.groups())) < (2, 41, 0):
        return {**details, 'status': 'BLOCKED', 'reason': 'Git >= 2.41 is required', 'failure': error}
    return {**details, 'status': 'READY', 'git_version': version.group(0),
            'reason': 'CLI capabilities checked; no review or model call performed'}


def install_plan():
    """Disclose the exact package source and npm-selected global location."""
    npm = shutil.which('npm')
    plan = {'package': OCR_PACKAGE, 'registry': OCR_REGISTRY, 'scope': 'global',
            'installer': 'npm',
            'reason': 'npm install runs package scripts that may fetch the OCR binary from GitHub Releases; '
                      'no sudo or shell-profile changes'}
    if not npm:
        return {**plan, 'status': 'BLOCKED', 'reason': 'OCR installation requires npm; install Node.js/npm separately'}
    prefix, error = _probe([npm, 'prefix', '-g'])
    if error or not prefix or not Path(prefix.strip()).is_absolute():
        return {**plan, 'status': 'BLOCKED', 'reason': 'Could not determine npm global prefix', 'failure': error}
    return {**plan, 'status': 'PLANNED', 'prefix': prefix.strip(),
            'command': [npm, 'install', '--global', '--prefix', prefix.strip(),
                        '--registry=' + OCR_REGISTRY, '--no-audit', '--no-fund', OCR_PACKAGE]}


def setup_ocr(*, install=False, executable=None, skip=False, dry_run=False):
    if sum((bool(install), executable is not None, bool(skip))) > 1:
        raise ValueError('Choose only one of --install-ocr, --ocr-executable or --skip-ocr')
    if dry_run:
        return {'status': 'PLANNED' if install else 'NOT_CHECKED', 'mode': 'delegation',
                'installer': 'npm', 'package': OCR_PACKAGE, 'scope': 'global', 'registry': OCR_REGISTRY,
                'reason': 'Preview only; no commands executed or dependencies installed'}
    if skip:
        return {'status': 'SKIPPED', 'mode': 'delegation',
                'reason': 'OCR-required code review remains BLOCKED until setup is complete'}
    # Only explicit install consent may update an existing global installation.
    if not install:
        found = shutil.which(executable if executable is not None else 'ocr')
        if found:
            return check_ocr(str(Path(found).absolute()))
        return {'status': 'BLOCKED' if executable is not None else 'UNAVAILABLE', 'mode': 'delegation',
                'reason': 'OCR not found; rerun setup with --install-ocr or --ocr-executable PATH'}
    plan = install_plan()
    if plan['status'] == 'BLOCKED':
        return plan
    env = dict(os.environ)
    # Let the selected npm package choose its matching binary, not an inherited pin.
    env.pop('OCR_VERSION', None)
    outcome = run_command(plan['command'], timeout=INSTALL_TIMEOUT, env=env)
    if outcome['exit_code'] != 0:
        return {**plan, 'status': 'BLOCKED', 'exit_code': outcome['exit_code'],
                'reason': outcome.get('error', 'npm installation failed; inspect npm diagnostics before retrying')}
    prefix = Path(plan['prefix'])
    candidate = prefix / 'ocr.cmd' if os.name == 'nt' else prefix / 'bin' / 'ocr'
    if not candidate.is_file():
        return {**plan, 'status': 'BLOCKED', 'reason': 'npm succeeded but OCR executable was not found'}
    checked = check_ocr(str(candidate))
    return {**plan, **checked, 'installed': True,
            'host_setup': 'Make this executable available in the coding host PATH; shell profiles were not changed'}
