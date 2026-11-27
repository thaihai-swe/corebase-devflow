"""Maintainer-only skill inventory and v2 installed E2E feature fixture (zero dependencies)."""
from __future__ import annotations

import copy
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'runtime'))
from devflow_runtime.validators.contracts import SKILL_INSTRUCTIONS, load_contract, shared_policy_paths


def inventory(root: Path | str) -> dict:
    root = Path(root)
    result = []
    for entry in sorted((root / 'skills').glob('*/SKILL.md')):
        folder = entry.parent
        contract = load_contract(root, folder.name)
        files = (*SKILL_INSTRUCTIONS, 'references/contract.json')
        result.append({
            'skill': contract['skill'],
            'tool_profile': contract.get('tool_profile'),
            'roles': {kind: [i for i in contract['inputs'] if i['necessity'] == kind]
                      for kind in ('required', 'conditional', 'optional')},
            'on_demand': contract['context']['on_demand'],
            'outputs': contract['outputs'],
            'instruction_bytes': {name: (folder / name).stat().st_size for name in files},
            'shared_policy_bytes': {name: (root / name).stat().st_size for name in shared_policy_paths(folder)},
            'template_bytes': sum(f.stat().st_size for f in (folder / 'templates').rglob('*') if f.is_file()),
        })
    return {'schema': 'devflow-skill-inventory-v2', 'skills': result, 'actual_host_loading': 'NOT_MEASURED'}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class InstalledFeature:
    def __init__(self, kit: Path, project: Path, host: str):
        self.kit = kit
        self.project = project
        self.env = dict(os.environ, PYTHON=sys.executable, PYTHONDONTWRITEBYTECODE='1')
        self.cli = str(project / '.corebase-devflow/bin/corebase-devflow')
        self.work_id = 'FEAT-001'
        self.work = project / 'artifacts/FEAT-001-example'
        self.evidence = self.work / 'evidence'
        self.relative = self.work.relative_to(project).as_posix()
        self.cli_calls = 0
        subprocess.run(['bash', str(kit / 'install.sh'), '--target', str(project), '--host', host, '--apply'],
                       capture_output=True, check=True, timeout=30, env=self.env)
        self.evidence.mkdir(parents=True)

    def invoke(self, *args, expected_exit: int = 0):
        self.cli_calls += 1
        run = subprocess.run([self.cli, *args], cwd=self.project, env=self.env, capture_output=True, timeout=30)
        if run.returncode != expected_exit:
            diag = (run.stderr or run.stdout).decode('utf-8', errors='replace')
            raise ValueError(f'Fixture command {args}: exit {run.returncode}, expected {expected_exit}: {diag}')
        return json.loads(run.stdout), len(run.stdout)

    def handoff(self, skill: str) -> None:
        result, _ = self.invoke('context', 'handoff', '--create', '--skill', skill, '--work-id', self.work_id)
        if result['approval'] != 'NOT_INFERRED' or result['next_skill_auto_invoked']:
            raise ValueError('Fixture handoff crossed the approval or invocation boundary')

    def assemble(self, skill: str, previous: str | None, *args, expected_exit: int = 0):
        source = ('--from-skill', previous) if previous else ()
        result, size = self.invoke('context', 'assemble', '--skill', skill, '--work-id', self.work_id,
                                   *source, *args, expected_exit=expected_exit)
        status = 'STRUCTURALLY_READY' if expected_exit == 0 else 'REVIEW_REQUIRED'
        if result['work_id'] != self.work_id or result['status'] != status:
            raise ValueError('Unexpected fixture assembly readiness')
        return result, size

    def write_receipt(self, name: str, data: dict) -> str:
        path = self.evidence / (name + '.json')
        path.write_text(json.dumps(data), encoding='utf-8')
        return path.relative_to(self.project).as_posix()

    def authorization(self, skill: str, actor: str, tasks: list[str], operations: list[str]) -> str:
        decision = self.evidence / 'fixture-decision.txt'
        decision.write_text('Synthetic decisions for this temporary fixture.\n', encoding='utf-8')
        return self.write_receipt(actor, dict(
            work_id=self.work_id, plan_revision=1, skill=skill, actor=actor, tasks=tasks,
            operations=operations, authority='Synthetic fixture decision',
            evidence=decision.relative_to(self.project).as_posix()))

    def change_task(self, action: str, auth: str | None, *args):
        task = () if action == 'approve' else ('T001',)
        current, _ = self.invoke('task', 'validate', '--work-id', self.work_id)
        auth_args = ('--authorization', auth) if auth else ()
        result, _ = self.invoke('task', action, *task, '--work-id', self.work_id,
                                '--expected', current['expected'], *auth_args, *args)
        return result


def plan_fixture(flow: InstalledFeature, criteria: list[str], skill: str) -> None:
    data = json.loads((flow.kit / 'skills' / skill / 'templates/implementation-tasks.json').read_text(encoding='utf-8'))
    data['plan']['sources'].update(design='technical-design.md', tests='test-specification.md')
    task = data['tasks'][0]
    task['title'] = 'Clamp quantity'
    task['spec'].update(objective='Clamp negatives and preserve positives', ac=criteria,
                        tests=['TEST-001', 'TEST-002'], targets=['quantity.py'])
    other = copy.deepcopy(task)
    other.update(id='T002', title='Unrelated fixture task')
    other['spec']['targets'] = ['unrelated.py']
    data['tasks'].append(other)
    (flow.work / 'implementation-tasks.json').write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')


def fixture(root: Path | str, host: str = 'codex') -> dict:
    with tempfile.TemporaryDirectory() as folder:
        started = time.perf_counter()
        flow = InstalledFeature(Path(root).resolve(), Path(folder).resolve(), host)
        specify, design, tests, plan, implement, verify = (
            'devflow-' + stage for stage in (
                'engineering-specify', 'engineering-design', 'engineering-tests',
                'development-tasks', 'development-implement', 'quality-verify',
            )
        )
        required = '- AC-001: Clamp a negative quantity to zero.\n- AC-002: Preserve a positive quantity.'
        criteria = ['AC-001', 'AC-002']
        req = flow.work / 'requirements.md'
        req.write_text('# Requirements\n\n## Behavioral specification\n' + required +
                       '\n\n## Unrelated background\n' + 'Historical context unrelated to this change.\n' * 80,
                       encoding='utf-8')
        flow.handoff(specify)
        ac_heading = ('--heading', 'acceptance_criteria=Behavioral specification')
        design_selectors = (*ac_heading, '--heading', 'work_requirements=Behavioral specification',
                            '--not-applicable', 'architecture_constraints', '--not-applicable', 'existing_code_and_tests')
        t0 = time.perf_counter()
        fresh, fresh_bytes = flow.assemble(design, None, *design_selectors, '--format', 'compact')
        fresh_elapsed = (time.perf_counter() - t0) * 1000
        t0 = time.perf_counter()
        backed, backed_bytes = flow.assemble(design, specify, *design_selectors, '--format', 'compact')
        backed_elapsed = (time.perf_counter() - t0) * 1000

        def coverage(result):
            return (
                [(s['path'], s['sha256'], s['excerpt'], s['status']) for s in result['retrieval']['sources']],
                result['reuse_plan']['blockers'], result.get('assembly_blockers', []),
            )

        if coverage(fresh) != coverage(backed):
            raise ValueError('Fresh and receipt-backed content, digests, or blockers differ')
        for assembly in (fresh, backed):
            assembled = '\n'.join(text for item in assembly['retrieval']['sources'] for _, text in item['excerpt']['lines'])
            if required not in assembled:
                raise ValueError('Assembly omitted required acceptance criteria')
        unresolved = design_selectors[:-2]
        fresh_blocked, _ = flow.assemble(design, None, *unresolved, '--format', 'compact', expected_exit=3)
        backed_blocked, _ = flow.assemble(design, specify, *unresolved, '--format', 'compact', expected_exit=3)
        if coverage(fresh_blocked) != coverage(backed_blocked):
            raise ValueError('Fresh and receipt-backed assembly disagree on unresolved scope')
        result, response_bytes = flow.invoke('context', 'get', '--file', flow.relative + '/requirements.md',
                                             '--heading', 'Behavioral specification', '--format', 'compact')
        selected = '\n'.join(text for _, text in result['sources'][0]['excerpt']['lines'])
        if result['status'] != 'RETRIEVED' or not result['mandatory_context_complete'] or required not in selected:
            raise ValueError('Required acceptance fragment not retrieved')

        design_path = flow.relative + '/technical-design.md'
        (flow.work / 'technical-design.md').write_text('# Quantity design\n\nUse max(0, quantity) for AC-001 and AC-002.\n', encoding='utf-8')
        flow.handoff(design)
        flow.assemble(tests, design, *ac_heading, '--source', 'work_design=' + design_path, '--not-applicable', 'test_conventions')
        (flow.work / 'test-specification.md').write_text(
            '# Tests\n\n- TEST-001: AC-001 negative quantity.\n- TEST-002: AC-002 positive quantity.\n', encoding='utf-8')
        flow.handoff(tests)
        flow.assemble(plan, tests, '--source', 'technical_design=' + design_path, '--not-applicable', 'existing_plan')
        plan_fixture(flow, criteria, plan)
        execution = flow.authorization(implement, 'fixture-implementer', ['T001'], ['start', 'progress', 'check', 'finish'])
        review = flow.authorization(verify, 'fixture-evaluator', ['T001'], ['verify'])
        # Use new direct approve shorthand (5.6)
        flow.change_task('approve', None, '--actor', 'fixture-plan-reviewer', '--note', 'Approved fixture plan')
        flow.handoff(plan)
        projected, _ = flow.assemble(implement, plan, '--task-id', 'T001', '--objective', 'Implement clamp behavior',
                                     '--source', 'relevant_design=' + design_path, '--not-applicable', 'quality_gates')
        if projected['task_context']['spec']['ac'] != criteria or 'Unrelated fixture task' in json.dumps(projected):
            raise ValueError('Task projection lost acceptance IDs or included unrelated task content')

        code = flow.project / 'quantity.py'
        code.write_text('def clamp(quantity):\n    return quantity\n', encoding='utf-8')
        (flow.project / 'test_quantity.py').write_text(
            'import unittest\nfrom quantity import clamp\nclass QuantityTests(unittest.TestCase):\n'
            '    def test_negative(self): self.assertEqual(clamp(-3), 0)\n'
            '    def test_positive(self): self.assertEqual(clamp(4), 4)\n', encoding='utf-8')
        flow.change_task('start', execution)
        # Use new one-shot `task check --run` (5.1)
        before_res = flow.change_task('check', execution, '--run', '--run-id', 'RUN-001', '--', sys.executable, '-m', 'unittest', '-v', 'test_quantity')
        code.write_text('def clamp(quantity):\n    return max(0, quantity)\n', encoding='utf-8')
        flow.change_task('progress', execution, '--changed-file', 'quantity.py')
        after_res = flow.change_task('check', execution, '--run', '--run-id', 'RUN-002', '--', sys.executable, '-m', 'unittest', '-v', 'test_quantity')
        before_code = before_res['check']['exit_code']
        after_code = after_res['check']['exit_code']
        revision = after_res['check']['revision']
        if before_code != 1 or after_code != 0:
            raise ValueError('Scripted fixture acceptance checks did not behave as expected')
        flow.change_task('finish', execution, '--revision', revision)
        flow.handoff(implement)
        # Verify auto-binding of implemented_change & actual_execution_evidence from task (5.4)!
        verify_args = ('--task-id', 'T001', *ac_heading, '--not-applicable', 'quality_gates')
        verification, _ = flow.assemble(verify, implement, *verify_args)
        if verification['task_context']['spec']['ac'] != criteria:
            raise ValueError('Verification projection lost acceptance IDs')
        report = flow.work / 'verification-report.md'
        report.write_text('# Synthetic verification\n\n- AC-001: PASS\n- AC-002: PASS\n', encoding='utf-8')
        # Use new `task verify --from-report` (5.2)
        verified = flow.change_task('verify', review, '--from-report', '--result', 'passed',
                                    '--evidence', after_res['check']['evidence'],
                                    '--findings', 'Independent verification confirms AC-001 and AC-002.')
        if verified['task']['verification']['status'] != 'passed':
            raise ValueError('Verification did not produce a passed fixture state')
        flow.handoff(verify)
        code_sha256 = digest(code)
        code.write_text('def clamp(quantity):\n    return 0\n', encoding='utf-8')
        stale, _ = flow.assemble(verify, verify, *verify_args, expected_exit=3)
        if stale['task_context']['verification']['status'] != 'stale' or not stale['task_context']['verification'].get('stale_reasons'):
            raise ValueError('Changed implementation did not report stale verification with stale_reasons')

        return {
            'schema': 'devflow-scripted-feature-v2',
            'basis': 'installed v2 CLI with scripted edit and synthetic approval/evaluation',
            'installed_host_layout': host, 'work_id': flow.work_id, 'cli_calls': flow.cli_calls,
            'required_acceptance_fragments': len(criteria), 'source_sha256': digest(req),
            'full_source_bytes': req.stat().st_size, 'selected_text_bytes': len(selected.encode()),
            'response_bytes': response_bytes, 'before_exit_code': before_code,
            'after_exit_code': after_code, 'after_test_count': 2, 'code_sha256': code_sha256,
            'assembly_comparison': {
                'equivalent_selected_content_and_blockers': True, 'cli_calls_per_assembly': 1,
                'fresh_stdout_bytes': fresh_bytes, 'receipt_stdout_bytes': backed_bytes,
                'fresh_elapsed_ms': round(fresh_elapsed, 2), 'receipt_elapsed_ms': round(backed_elapsed, 2),
            },
            'fixture_verification_after_source_change': 'stale',
            'elapsed_ms': round((time.perf_counter() - started) * 1000, 2),
            'host_tokens': 'NOT_MEASURED', 'model_cost': 'NOT_MEASURED', 'independent_review': 'NOT_EVALUATED',
        }
