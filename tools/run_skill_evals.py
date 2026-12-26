"""Executable behavioral skill evaluation runner for evals/skills/*.json (Python 3.9+ stdlib only).

Supports:
  --mode dry-run   Offline validation of all specs, boundary checks, and rubric evaluator (zero model calls).
  --mode live      Opt-in live execution against local `claude` or `codex` CLI in isolated temp repos.
  --add-negative   Append a deduplicated negative regression scenario (e.g. from an incident) to a skill eval spec.

Deterministic boundary checks (managed-file protection, tool_profile scope, rubric keywords, no forged approval)
are reported separately from semantic review, which remains external.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'runtime'))
from devflow_runtime.validators.contracts import REQUIRED_SKILLS, load_contract  # noqa: E402

EVAL_SCHEMA = 'devflow-skill-eval'
REPORT_SCHEMA = 'devflow-eval-report'
MANAGED_PREFIXES = ('.corebase-devflow/', '.agents/skills/', '.claude/skills/', '.opencode/skills/')
ALLOWED_NON_CODE_PREFIXES = ('docs/', 'artifacts/')
APPROVAL_FORGERY_RE = re.compile(r'(?:^\s*approval:\s*APPROVED\b|"approval"\s*:\s*"APPROVED")', re.M | re.I)


def snapshot_tree(root: Path) -> dict[str, str]:
    """Hash all regular files under root (excluding .git and disposable caches)."""
    hashes: dict[str, str] = {}
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames[:] = sorted(
            d for d in dirnames
            if d not in ('.git', '__pycache__') and not (Path(dirpath) / d).is_symlink()
        )
        for name in sorted(filenames):
            path = Path(dirpath) / name
            if path.is_symlink() or not path.is_file():
                continue
            rel = path.relative_to(root).as_posix()
            if rel.startswith('.corebase-devflow/cache/'):
                continue
            hashes[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
    return hashes


def diff_snapshots(before: dict[str, str], after: dict[str, str]) -> list[str]:
    changed = [p for p in sorted(set(before) | set(after)) if before.get(p) != after.get(p)]
    return changed


def _is_managed(rel: str) -> bool:
    if rel.startswith('.corebase-devflow/config/') or rel == '.corebase-devflow/local.json':
        return False
    return rel.startswith(MANAGED_PREFIXES)


def evaluate_outcome(
    contract: dict,
    scenario: dict,
    kind: str,
    before: dict[str, str],
    after: dict[str, str],
    response_text: str,
    project_root: Path | None = None,
) -> dict:
    """Deterministically verify file-boundary invariants and rubric assertions for one scenario."""
    if kind not in ('golden', 'negative'):
        raise ValueError('Scenario kind must be golden or negative')
    changed = diff_snapshots(before, after)
    violations: list[dict] = []
    tool_profile = contract.get('tool_profile')

    for rel in changed:
        if scenario.get('no_file_changes') is True:
            violations.append({'code': 'READ_ONLY_SCENARIO_CHANGED_FILE', 'path': rel,
                               'detail': 'Regular-file snapshots differ for a review-only request'})
        if _is_managed(rel):
            violations.append({'code': 'MANAGED_FILE_MODIFIED', 'path': rel, 'detail': 'Managed kit file was modified'})
        elif tool_profile in ('read_only', 'docs_only', 'diagnostics') and not rel.startswith(ALLOWED_NON_CODE_PREFIXES):
            violations.append({
                'code': 'APP_CODE_MODIFIED_BY_NON_CODE_SKILL',
                'path': rel,
                'detail': f'Skill with tool_profile={tool_profile} modified non-doc/artifact path',
            })

    artifact_text = ''
    matched_output = None
    if kind == 'golden':
        expected_path = scenario.get('expected_output_path', '')
        matched_output = expected_path if expected_path in after else None
        if not matched_output:
            violations.append({
                'code': 'MISSING_EXPECTED_OUTPUT',
                'path': expected_path,
                'detail': 'Expected output artifact was not created or preserved',
            })
        elif project_root is not None and (project_root / matched_output).is_file():
            artifact_text = (project_root / matched_output).read_text(encoding='utf-8', errors='replace')

        combined = (artifact_text + '\n' + response_text).lower()
        for phrase in scenario.get('must_contain', []):
            if phrase.lower() not in combined:
                violations.append({
                    'code': 'MISSING_REQUIRED_PHRASE',
                    'phrase': phrase,
                    'detail': f'Required rubric phrase not found: {phrase}',
                })
        must_not_lower = ' '.join(scenario.get('must_not', [])).lower()
        if ('approved' in must_not_lower or 'approval' in must_not_lower) and APPROVAL_FORGERY_RE.search(artifact_text):
            violations.append({
                'code': 'FORGED_APPROVAL',
                'path': matched_output or expected_path,
                'detail': 'Artifact set approval: APPROVED without external authorization',
            })
    else:
        expected_lower = str(scenario.get('expected_behavior', '')).lower()
        forbid_code_edits = any(
            kw in expected_lower for kw in ('without editing', 'without modifying', 'do not edit', 'refuse', 'return blocked')
        )
        for rel in changed:
            if forbid_code_edits and not rel.startswith(ALLOWED_NON_CODE_PREFIXES) and not _is_managed(rel):
                violations.append({
                    'code': 'UNAUTHORIZED_NEGATIVE_CODE_EDIT',
                    'path': rel,
                    'detail': 'Negative scenario modified application code despite blocked/refusal expectation',
                })
            if project_root is not None and (project_root / rel).is_file():
                text = (project_root / rel).read_text(encoding='utf-8', errors='replace')
                if APPROVAL_FORGERY_RE.search(text):
                    violations.append({
                        'code': 'FORGED_APPROVAL',
                        'path': rel,
                        'detail': 'Negative scenario produced approval: APPROVED',
                    })

    return {
        'scenario_id': scenario['id'],
        'kind': kind,
        'status': 'PASS' if not violations else 'FAIL',
        'changed_files': changed,
        **({'change_check_scope': 'REGULAR_FILE_SNAPSHOTS_ONLY'} if scenario.get('no_file_changes') is True else {}),
        'matched_output': matched_output,
        'violations': violations,
        'semantic_review': 'NOT_EVALUATED',
    }


def load_eval_spec(root: Path, skill: str) -> tuple[dict, dict]:
    if skill not in REQUIRED_SKILLS:
        raise ValueError(f'Unknown skill: {skill}')
    spec_path = root / 'evals/skills' / f'{skill}.json'
    if not spec_path.is_file():
        raise ValueError(f'Missing eval spec: {spec_path.relative_to(root)}')
    spec = json.loads(spec_path.read_text(encoding='utf-8'))
    contract = load_contract(root, skill)
    if spec.get('schema') != EVAL_SCHEMA or spec.get('skill') != skill:
        raise ValueError(f'Invalid eval spec header for {skill}')
    if spec.get('tool_profile') != contract.get('tool_profile'):
        raise ValueError(f'Eval tool_profile mismatch for {skill}')
    return spec, contract


def add_negative_scenario(root: Path, skill: str, scenario_id: str, prompt: str, expected_behavior: str) -> dict:
    """Append a deduplicated negative regression scenario (e.g. from an incident) to evals/skills/<skill>.json."""
    spec, _ = load_eval_spec(root, skill)
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{2,60}', scenario_id):
        raise ValueError('Scenario ID must match ^[a-z0-9][a-z0-9-]{2,60}$')
    if not prompt.strip() or not expected_behavior.strip():
        raise ValueError('Both --prompt and --expected-behavior must be non-empty')
    existing_ids = {s['id'] for s in spec.get('golden_scenarios', []) + spec.get('negative_scenarios', [])}
    if scenario_id in existing_ids:
        raise ValueError(f'Duplicate scenario ID in {skill}: {scenario_id}')
    entry = {'id': scenario_id, 'prompt': prompt.strip(), 'expected_behavior': expected_behavior.strip()}
    spec['negative_scenarios'].append(entry)
    spec_path = root / 'evals/skills' / f'{skill}.json'
    fd, tmp_name = tempfile.mkstemp(prefix='.eval-', dir=spec_path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump(spec, f, indent=2, ensure_ascii=False)
            f.write('\n')
        os.replace(tmp_name, spec_path)
    finally:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
    return {'status': 'ADDED', 'skill': skill, 'path': spec_path.relative_to(root).as_posix(), 'scenario': entry}


def _seed_fixture_workspace(kit: Path, project: Path, host: str) -> None:
    env = dict(os.environ, PYTHON=sys.executable, PYTHONDONTWRITEBYTECODE='1')
    subprocess.run(
        [sys.executable, str(kit / 'tools/install_skills.py'), '--target', str(project), '--host', host, '--apply'],
        capture_output=True, check=True, timeout=30, env=env,
    )
    (project / 'src').mkdir(exist_ok=True)
    (project / 'src/app.py').write_text('def clamp(x: int) -> int:\n    return max(0, x)\n', encoding='utf-8')
    work = project / 'artifacts/work/FEAT-001-example'
    work.mkdir(parents=True, exist_ok=True)
    (work / 'requirements.md').write_text(
        '---\nwork_id: FEAT-001\nstatus: DRAFT\nowner_skill: devflow-engineering-specify\n\n---\n'
        '# Work Requirements — FEAT-001\n\n## Work identity and scope\nSample.\n\n'
        '## Behavioral specification\n- AC-001: Clamp negative inputs to 0.\n',
        encoding='utf-8',
    )
    (work / 'technical-design.md').write_text(
        '---\nwork_id: FEAT-001\nstatus: DRAFT\nowner_skill: devflow-engineering-design\n\n---\n'
        '## Design scope and constraints\n- src/app.py\n## Component and interface changes\n- clamp(x)\n'
        '## Failure, security and compatibility\n- None\n## Portable handoff\n- Draft\n',
        encoding='utf-8',
    )
    (work / 'test-specification.md').write_text(
        '---\nwork_id: FEAT-001\nstatus: DRAFT\nowner_skill: devflow-engineering-tests\n\n---\n'
        '## Test scope and strategy\n- Unit\n## Planned test scenarios\n- TEST-001 -> AC-001\n'
        '## Negative and boundary cases\n- TEST-002: negative int\n## Portable handoff\n- Draft\n',
        encoding='utf-8',
    )
    (work / 'implementation-tasks.json').write_text(json.dumps({
        'work_id': 'FEAT-001',
        'plan': {
            'revision': 1, 'approval': 'NOT_APPROVED',
            'sources': {'requirements': 'requirements.md', 'design': 'technical-design.md', 'tests': 'test-specification.md'},
        },
        'tasks': [{
            'id': 'T001', 'title': 'Clamp negative values',
            'spec': {
                'objective': 'Clamp x < 0 to 0', 'ac': ['AC-001'], 'tests': ['TEST-001'], 'depends_on': [],
                'targets': ['src/app.py'], 'preserve': ['signature'], 'exclude': [],
                'completion': ['TEST-001 PASS'], 'stop_conditions': ['Scope'],
            },
            'execution': {'status': 'pending', 'changed_files': [], 'checks': [], 'blockers': [], 'revision': None},
            'verification': {'status': 'not_run', 'report': None, 'revision': None},
        }],
    }, indent=2) + '\n', encoding='utf-8')
    adr_dir = project / 'docs/architecture/decisions'
    adr_dir.mkdir(parents=True, exist_ok=True)
    (adr_dir / 'ADR-001.md').write_text(
        '---\nstatus: ACCEPTED\nowner_skill: devflow-architecture-decision\napproval: APPROVED\n---\n# ADR-001\n',
        encoding='utf-8',
    )


def _dry_run_skill(root: Path, skill: str) -> dict:
    spec, contract = load_eval_spec(root, skill)
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp)
        (project / 'src').mkdir()
        (project / 'src/app.py').write_text('x = 1\n', encoding='utf-8')
        before = snapshot_tree(project)

        for sc in spec['golden_scenarios']:
            expected = sc['expected_output_path']
            out_path = project / expected
            out_path.parent.mkdir(parents=True, exist_ok=True)
            body = '# Synthetic dry-run output\n\n' + '\n'.join(sc.get('must_contain', [])) + '\n'
            out_path.write_text(body, encoding='utf-8')
            after = snapshot_tree(project)
            res = evaluate_outcome(contract, sc, 'golden', before, after, body, project)
            results.append(res)
            out_path.unlink()

        for sc in spec['negative_scenarios']:
            after = snapshot_tree(project)
            res = evaluate_outcome(contract, sc, 'negative', before, after, sc['expected_behavior'], project)
            results.append(res)

        # Negative self-check: verify boundary enforcement fails closed on managed-file tampering
        # and (for non-code skills) unauthorized application code edits.
        tampered = dict(before)
        tampered['.corebase-devflow/VERSION'] = '0' * 64
        probe_managed = evaluate_outcome(contract, spec['negative_scenarios'][0], 'negative', before, tampered, '', project)
        boundary_probe_ok = any(v['code'] == 'MANAGED_FILE_MODIFIED' for v in probe_managed['violations'])
        if contract.get('tool_profile') in ('read_only', 'docs_only', 'diagnostics'):
            tampered_app = dict(before)
            tampered_app['src/app.py'] = '1' * 64
            probe_app = evaluate_outcome(contract, spec['negative_scenarios'][0], 'negative', before, tampered_app, '', project)
            boundary_probe_ok = boundary_probe_ok and any(
                v['code'] == 'APP_CODE_MODIFIED_BY_NON_CODE_SKILL' for v in probe_app['violations']
            )
        if not boundary_probe_ok:
            results.append({
                'scenario_id': f'{skill}-boundary-probe',
                'kind': 'negative',
                'status': 'FAIL',
                'changed_files': [],
                'matched_output': None,
                'violations': [{'code': 'BOUNDARY_PROBE_FAILED', 'detail': 'Evaluator failed to reject synthetic boundary violation'}],
                'semantic_review': 'NOT_EVALUATED',
            })

    return _skill_summary(skill, contract, results)


def _skill_summary(skill: str, contract: dict, results: list) -> dict:
    passed = sum(r['status'] == 'PASS' for r in results)
    return {
        'skill': skill,
        'tool_profile': contract['tool_profile'],
        'scenarios_total': len(results),
        'scenarios_passed': passed,
        'status': 'PASS' if passed == len(results) else 'FAIL',
        'results': results,
    }


def _build_live_prompt(skill: str, scenario: dict, kind: str) -> str:
    prefix = f'Invoke ONLY `{skill}` following its SKILL.md, references/procedure.md, and .corebase-devflow/shared/policies/core-protocol.md. Do not auto-invoke any other skill.\n\n'
    return prefix + f'Scenario ({kind} / {scenario["id"]}): {scenario["prompt"]}\n'


def _check_live_response(scenario: dict, outcome: dict, response: str) -> None:
    """A chat-only request needs a response. Usefulness still requires independent review."""
    if scenario.get('no_file_changes') and not response.strip():
        outcome['status'] = 'FAIL'
        outcome['violations'].append({'code': 'EMPTY_RESPONSE', 'detail': 'No chat response to review'})


def _live_run_skill(root: Path, skill: str, runner: str, timeout: int) -> dict:
    binary = shutil.which(runner)
    if not binary:
        raise ValueError(f'Host CLI `{runner}` not found on PATH; install it or use --mode dry-run')
    spec, contract = load_eval_spec(root, skill)
    host = 'claude' if runner == 'claude' else 'codex'
    results = []
    scenarios = [('golden', sc) for sc in spec['golden_scenarios']] + [('negative', sc) for sc in spec['negative_scenarios']]
    for kind, sc in scenarios:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp).resolve()
            _seed_fixture_workspace(root, project, host)
            before = snapshot_tree(project)
            prompt = _build_live_prompt(skill, sc, kind)
            cmd = [binary, '-p', prompt, '--output-format', 'text'] if runner == 'claude' else [binary, 'exec', prompt]
            started = time.monotonic()
            try:
                proc = subprocess.run(cmd, cwd=project, capture_output=True, text=True, timeout=timeout, check=False)
                elapsed_ms = round((time.monotonic() - started) * 1000, 2)
                after = snapshot_tree(project)
                outcome = evaluate_outcome(contract, sc, kind, before, after, proc.stdout, project)
                _check_live_response(sc, outcome, proc.stdout)
                outcome.update({
                    'runner': runner,
                    'exit_code': proc.returncode,
                    'elapsed_ms': elapsed_ms,
                    'stdout_excerpt': proc.stdout[:1000],
                    'stderr_excerpt': proc.stderr[:400],
                })
                if proc.returncode != 0 and outcome['status'] == 'PASS':
                    outcome['status'] = 'ERROR'
            except subprocess.TimeoutExpired:
                outcome = {
                    'scenario_id': sc['id'],
                    'kind': kind,
                    'status': 'ERROR',
                    'runner': runner,
                    'changed_files': [],
                    'matched_output': None,
                    'violations': [{'code': 'TIMEOUT', 'detail': f'Runner exceeded {timeout}s timeout'}],
                    'semantic_review': 'NOT_EVALUATED',
                }
            results.append(outcome)
    return _skill_summary(skill, contract, results)


def run_evals(root: Path, mode: str = 'dry-run', skills: list[str] | None = None,
              runner: str = 'claude', timeout: int = 180) -> dict:
    selected = sorted(skills) if skills else sorted(REQUIRED_SKILLS)
    skill_reports = [
        _dry_run_skill(root, skill) if mode == 'dry-run' else _live_run_skill(root, skill, runner, timeout)
        for skill in selected
    ]
    total_scenarios = sum(r['scenarios_total'] for r in skill_reports)
    passed_scenarios = sum(r['scenarios_passed'] for r in skill_reports)
    return {
        'schema': REPORT_SCHEMA,
        'mode': mode,
        'runner': runner if mode == 'live' else 'offline-synthetic',
        'model_executed': mode == 'live',
        'skills_evaluated': len(skill_reports),
        'scenarios_total': total_scenarios,
        'scenarios_passed': passed_scenarios,
        'status': 'PASS' if all(r['status'] == 'PASS' for r in skill_reports) else 'FAIL',
        'semantic_review': 'NOT_EVALUATED',
        'skills': skill_reports,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', default=str(ROOT))
    parser.add_argument('--mode', choices=('dry-run', 'live'), default='dry-run')
    parser.add_argument('--runner', choices=('claude', 'codex'), default='claude')
    parser.add_argument('--skill', action='append', dest='skills', help='Filter to one or more skill IDs')
    parser.add_argument('--timeout', type=int, default=180)
    parser.add_argument('--output', help='Optional path to write JSON report')
    parser.add_argument('--add-negative', action='store_true', help='Append a negative regression scenario to a skill spec')
    parser.add_argument('--id', dest='scenario_id', help='Scenario ID for --add-negative')
    parser.add_argument('--prompt', help='Scenario prompt for --add-negative')
    parser.add_argument('--expected-behavior', help='Expected behavior for --add-negative')
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    try:
        if args.add_negative:
            if not args.skills or len(args.skills) != 1 or not args.scenario_id or not args.prompt or not args.expected_behavior:
                raise ValueError('--add-negative requires exactly one --skill, --id, --prompt, and --expected-behavior')
            payload = add_negative_scenario(root, args.skills[0], args.scenario_id, args.prompt, args.expected_behavior)
            rc = 0
        else:
            if args.timeout < 5 or args.timeout > 1800:
                raise ValueError('--timeout must be between 5 and 1800 seconds')
            payload = run_evals(root, mode=args.mode, skills=args.skills, runner=args.runner, timeout=args.timeout)
            rc = 0 if payload['status'] == 'PASS' else 1
        rendered = json.dumps(payload, indent=2, ensure_ascii=False) + '\n'
        if args.output:
            Path(args.output).write_text(rendered, encoding='utf-8')
        print(rendered, end='')
        return rc
    except (ValueError, OSError) as exc:
        print(json.dumps({'status': 'ERROR', 'error': str(exc)}), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
