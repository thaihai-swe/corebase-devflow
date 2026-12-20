"""Maintainer-only skill inventory and installed E2E feature fixture (zero dependencies)."""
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
from devflow_runtime.context.formatters import present
from devflow_runtime.tasks.projections import mutation_summary


# Fixture-only (bytes, optional tokenizer tokens); never truncate production output to fit.
SLIM_BUDGETS = {
    'start': (512, 150), 'progress': (512, 150), 'check': (768, 250),
    'finish': (640, 200), 'verify': (768, 250), 'handoff': (512, 150),
    'assemble': (2048, 600), 'verification_assembly': (4096, 1000), 'stale_summary': (1536, 400),
}


def _json_line(value):
    return (json.dumps(value, ensure_ascii=False, separators=(',', ':')) + '\n').encode()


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
    return {'schema': 'devflow-skill-inventory', 'skills': result, 'actual_host_loading': 'NOT_MEASURED'}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class InstalledFeature:
    def __init__(self, kit: Path, project: Path, host: str, encoder=None):
        self.kit = kit
        self.project = project
        self.env = dict(os.environ, PYTHON=sys.executable, PYTHONDONTWRITEBYTECODE='1')
        self.cli = str(project / '.corebase-devflow/bin/corebase-devflow')
        self.encoder = encoder
        self.cli_transport = {}
        self.context_transport = {}
        self.response_costs = []
        self.comparison_transport = {}
        self.expected = None
        self.scenario = 'standard'
        subprocess.run(['bash', str(kit / 'install.sh'), '--target', str(project), '--host', host, '--apply'],
                       capture_output=True, check=True, timeout=30, env=self.env)
        self.invoke('doctor')
        work, _ = self.invoke('workflow', 'init-work', '--type', 'FEAT', '--slug', 'example')
        self.work_id = work['work_id']
        self.work = project / work['workspace']
        self.relative = work['workspace']
        self.evidence = self.work / 'evidence'
        self.evidence.mkdir()

    def record_output(self, stdout, comparison=False):
        tokens = len(self.encoder.encode_ordinary(stdout.decode('utf-8'))) if self.encoder else None
        for totals in ([self.cli_transport, self.comparison_transport] if comparison else [self.cli_transport]):
            row = totals.setdefault(self.scenario, {'calls': 0, 'stdout_bytes': 0,
                                                    'stdout_tokens': 0 if self.encoder else 'NOT_MEASURED'})
            row['calls'] += 1
            row['stdout_bytes'] += len(stdout)
            if tokens is not None:
                row['stdout_tokens'] += tokens

    def compare_response(self, operation, full, slim):
        # Same observation in both formats, never repeat a mutation for measurement.
        row = {'operation': operation, 'full_bytes': len(full), 'slim_bytes': len(slim)}
        if self.encoder:
            row.update(full_tokens=len(self.encoder.encode_ordinary(full.decode())),
                       slim_tokens=len(self.encoder.encode_ordinary(slim.decode())))
        kind = 'verification_assembly' if operation.endswith('quality-verify:assemble') else operation.split(':')[-1]
        byte_limit, token_limit = SLIM_BUDGETS[kind]
        if (len(slim) >= len(full) or len(slim) > byte_limit or
                (self.encoder and row['slim_tokens'] > token_limit)):
            raise ValueError(f'Slim response regression: {row}; budget={SLIM_BUDGETS[kind]}')
        self.response_costs.append(row)

    def invoke(self, *args, expected_exit: int = 0, comparison=False):
        # The fixture validates full records, independently of the agent-facing slim default.
        machine = (args[0] in ('context', 'check') or
                   args[0] == 'task' and args[1] in ('show', 'start', 'progress', 'check', 'finish', 'verify'))
        index = 1 if args[0] == 'check' else 2
        command = (*args[:index], '--format', 'json', *args[index:]) if machine and '--format' not in args else args
        run = subprocess.run([self.cli, *command], cwd=self.project, env=self.env, capture_output=True, timeout=30)
        if run.returncode != expected_exit:
            diag = (run.stderr or run.stdout).decode('utf-8', errors='replace')
            raise ValueError(f'Fixture command {args}: exit {run.returncode}, expected {expected_exit}: {diag}')
        self.record_output(run.stdout, comparison)
        if args[0] == 'context':
            key = self.scenario + ':' + args[1]
            item = self.context_transport.setdefault(key, {'calls': 0, 'stdout_bytes': 0})
            item['calls'] += 1
            item['stdout_bytes'] += len(run.stdout)
        result = json.loads(run.stdout)
        if args[:2] in (('context', 'assemble'), ('context', 'handoff')) and '--format' not in args:
            text = present(result, fmt='slim', short_hash=True)[1]
            skill = args[args.index('--skill') + 1]
            self.compare_response(self.scenario + ':' + skill + ':' + args[1], run.stdout, (text + '\n').encode())
        return result, len(run.stdout)

    def handoff(self, skill: str) -> None:
        result, _ = self.invoke('context', 'handoff', '--create', '--skill', skill, '--work-id', self.work_id)
        if result['approval'] != 'NOT_INFERRED' or result['next_skill_auto_invoked']:
            raise ValueError('Fixture handoff crossed the approval or invocation boundary')

    def assemble(self, skill: str, previous: str | None, *args, expected_exit: int = 0, comparison=False):
        source = ('--from-skill', previous) if previous else ()
        result, size = self.invoke('context', 'assemble', '--skill', skill, '--work-id', self.work_id,
                                   *source, *args, expected_exit=expected_exit, comparison=comparison)
        status = 'STRUCTURALLY_READY' if expected_exit == 0 else 'REVIEW_REQUIRED'
        if result['work_id'] != self.work_id or result['status'] != status:
            raise ValueError('Unexpected fixture assembly readiness')
        return result, size

    def change_task(self, action: str, auth: str | None, *args):
        task = () if action == 'approve' else ('T001',)
        auth_args = ('--authorization', auth) if auth else ()
        result, _ = self.invoke('task', action, *task, '--work-id', self.work_id,
                                '--expected', self.expected, *auth_args, *args)
        self.expected = result['expected']
        if task:
            slim = mutation_summary(result['task'], action, result.get('check'))
            self.compare_response('task:' + action, _json_line(result), _json_line(slim))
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


def fixture(root: Path | str, host: str = 'codex', *, encoder=None) -> dict:
    with tempfile.TemporaryDirectory() as folder:
        started = time.perf_counter()
        flow = InstalledFeature(Path(root).resolve(), Path(folder).resolve(), host, encoder)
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
        fresh, fresh_bytes = flow.assemble(design, None, *design_selectors, '--format', 'json')
        fresh_elapsed = (time.perf_counter() - t0) * 1000
        t0 = time.perf_counter()
        backed, backed_bytes = flow.assemble(design, specify, *design_selectors, '--format', 'json', comparison=True)
        backed_elapsed = (time.perf_counter() - t0) * 1000

        def coverage(result):
            return (
                [(s['path'], s['sha256'], s['excerpt'], s['status']) for s in result['retrieval']['sources']],
                result['reuse_plan']['blockers'], result.get('assembly_blockers', []),
            )

        if coverage(fresh) != coverage(backed):
            raise ValueError('Fresh and receipt-backed content, digests, or blockers differ')
        for assembly in (fresh, backed):
            assembled = '\n'.join(line['text'] for item in assembly['retrieval']['sources'] for line in item['excerpt']['lines'])
            if required not in assembled:
                raise ValueError('Assembly omitted required acceptance criteria')
        unresolved = design_selectors[:-2]
        fresh_blocked, _ = flow.assemble(design, None, *unresolved, '--format', 'json', expected_exit=3, comparison=True)
        backed_blocked, _ = flow.assemble(design, specify, *unresolved, '--format', 'json', expected_exit=3, comparison=True)
        if coverage(fresh_blocked) != coverage(backed_blocked):
            raise ValueError('Fresh and receipt-backed assembly disagree on unresolved scope')
        result, response_bytes = flow.invoke('context', 'get', '--file', flow.relative + '/requirements.md',
                                             '--heading', 'Behavioral specification', '--format', 'json', comparison=True)
        selected = '\n'.join(line['text'] for line in result['sources'][0]['excerpt']['lines'])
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
        initial, _ = flow.invoke('task', 'show', 'T001', '--work-id', flow.work_id)
        flow.expected = initial['expected']
        execution = flow.invoke('task', 'authorize', '--work-id', flow.work_id, '--task-id', 'T001',
                                '--skill', implement, '--actor', 'fixture-implementer', '--note', 'Fixture scope')[0]['authorization_path']
        review = flow.invoke('task', 'authorize', '--work-id', flow.work_id, '--task-id', 'T001',
                             '--skill', verify, '--actor', 'fixture-evaluator', '--note', 'Fixture verification')[0]['authorization_path']
        # Use new direct approve shorthand (5.6)
        flow.change_task('approve', None, '--actor', 'fixture-plan-reviewer', '--note', 'Approved fixture plan')
        flow.handoff(plan)
        selection = ('--task-id', 'T001', '--objective', 'Implement clamp behavior',
                     '--source', 'relevant_design=' + design_path, '--not-applicable', 'quality_gates')
        projected, json_bytes = flow.assemble(implement, plan, *selection, comparison=True)
        slim = subprocess.check_output([flow.cli, 'context', 'assemble', '--skill', implement,
                                        '--from-skill', plan, '--work-id', flow.work_id, *selection],
                                       cwd=flow.project, env=flow.env, timeout=30)
        flow.record_output(slim)
        task_line = next(line for line in slim.decode().splitlines() if line.startswith('# task='))
        summary = json.loads(task_line[len('# task='):])
        detail, detail_bytes = flow.invoke('task', 'show', 'T001', '--work-id', flow.work_id, comparison=True)
        if (summary['expected'] != detail['expected'] or summary['expected'] != flow.expected
                or summary['task_id'] != 'T001'
                or summary['spec'] != {k: v for k, v in detail['spec'].items() if v != []}
                or b'Unrelated fixture task' in slim or len(slim) > 1100 or len(slim) >= json_bytes):
            raise ValueError('Slim implementation context lost scope, digest or size advantage')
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
        flow.expected = verification['task_context']['expected']
        if verification['task_context']['spec']['ac'] != criteria:
            raise ValueError('Verification projection lost acceptance IDs')
        report = flow.work / 'verification-report.md'
        check = after_res['check']
        report.write_text(
            f'---\nwork_id: {flow.work_id}\ntask_id: T001\n---\nVerdict: passed\n'
            '- Specification assessment: PASS\n- Engineering assessment: PASS\n'
            + ''.join(f'| {ac} | expected quantity | TEST-{i:03} | PASS | none |\n'
                      f'| TEST-{i:03} | {ac} | PASS | {check["command"]} | 0 | {check["timestamp"]} | '
                      f'{check["environment"]} | {revision} | {check["evidence"]} |\n'
                      for i, ac in enumerate(criteria, 1)), encoding='utf-8')
        # Use new `task verify --from-report` (5.2)
        verified = flow.change_task('verify', review, '--from-report', '--result', 'passed',
                                    '--evidence', after_res['check']['evidence'],
                                    '--findings', 'Independent verification confirms AC-001 and AC-002.')
        if verified['task']['verification']['status'] != 'passed':
            raise ValueError('Verification did not produce a passed fixture state')
        flow.handoff(verify)
        code_sha256 = digest(code)
        code.write_text('def clamp(quantity):\n    return 0\n', encoding='utf-8')
        flow.scenario = 'stale_recheck'
        stale, _ = flow.assemble(verify, verify, *verify_args, expected_exit=3)
        if stale['task_context']['verification']['status'] != 'stale' or not stale['task_context']['verification'].get('stale_reasons'):
            raise ValueError('Changed implementation did not report stale verification with stale_reasons')

        stale_task = stale['task_context']
        summary = present(stale_task, fmt='slim', short_hash=True)[1]
        if 'quantity.py' not in summary or '# stale=' not in summary or 'REVIEW_REQUIRED' not in summary:
            raise ValueError('Stale summary must identify the changed source and preserve review status')
        flow.compare_response('stale_recheck:stale_summary', _json_line(stale_task), (summary + '\n').encode())

        flow.scenario = 'lightweight'
        bug, _ = flow.invoke('workflow', 'init-work', '--type', 'BUG', '--slug', 'empty-label')
        bug_dir = flow.project / bug['workspace']
        (bug_dir / 'evidence').mkdir()
        bug_req = bug['workspace'] + '/requirements.md'
        (flow.project / bug_req).write_text(
            '# Requirements\n\n## Bounded fix\n\nAC-001: An empty label displays as Unknown.\n'
            'Regression: check an empty label. Scope: label.py. Stop if display contracts change.\n\n## Applicability\n',
            encoding='utf-8',
        )
        label = flow.project / 'label.py'
        label.write_text('def display(value):\n    return value\n', encoding='utf-8')
        for stage in ('technical-design.md', 'test-specification.md', 'implementation-tasks.json'):
            flow.invoke('workflow', 'set-omission', '--work-id', bug['work_id'], '--stage', stage,
                        '--reason', 'Existing scoped regression decision', '--source-ref', bug_req)
        flow.invoke('context', 'assemble', '--work-id', bug['work_id'], '--skill', implement, '--format', 'json',
                    '--objective', 'Fix the empty label', '--not-applicable', 'relevant_design',
                    '--source', 'implementation_tasks=' + bug_req, '--source', 'planned_tests=' + bug_req,
                    '--heading', 'implementation_tasks=Bounded fix', '--heading', 'planned_tests=Bounded fix',
                    '--not-applicable', 'quality_gates')
        command = [sys.executable, '-c', 'from label import display; assert display("") == "Unknown"']
        before = subprocess.run(command, cwd=flow.project, env=flow.env, capture_output=True, timeout=10)
        label.write_text('def display(value):\n    return value or "Unknown"\n', encoding='utf-8')
        after = subprocess.run(command, cwd=flow.project, env=flow.env, capture_output=True, timeout=10)
        if (before.returncode, after.returncode) != (1, 0):
            raise ValueError('Ledger-free regression did not fail before and pass after the edit')
        log = bug['workspace'] + '/evidence/regression.log'
        (flow.project / log).write_text(
            json.dumps({'command': command, 'before_exit': before.returncode, 'after_exit': after.returncode,
                        'source_sha256': digest(label)}) + '\n' + before.stderr.decode('utf-8'),
            encoding='utf-8',
        )
        flow.invoke('context', 'assemble', '--work-id', bug['work_id'], '--skill', verify, '--format', 'json',
                    '--source', 'implemented_change=label.py', '--source', 'actual_execution_evidence=' + log,
                    '--heading', 'acceptance_criteria=Bounded fix',
                    '--not-applicable', 'implementation_tasks', '--not-applicable', 'quality_gates')

        (bug_dir / 'verification-report.md').write_text(
            f'---\nwork_id: {bug["work_id"]}\nstatus: DRAFT\n---\n# Scripted bug verification\n\n'
            '## Verification scope\n\nAC-001 and label.py.\n\n'
            '## Executed evidence\n\n'
            f'Regression exited {before.returncode} before the edit and {after.returncode} after it. '
            'See [regression log](evidence/regression.log).\n\n'
            '## Independent assessment\n\nScripted fixture. Live review was not evaluated.\n\n'
            '## Portable handoff\n\nReview the recorded source digest and regression output.\n',
            encoding='utf-8',
        )
        flow.invoke('check', '--work-id', bug['work_id'])

        return {
            'schema': 'devflow-scripted-feature',
            'context_invoke_transport': flow.context_transport,
            'response_costs': flow.response_costs,
            'comparison_only_subset': flow.comparison_transport,
            'context_totals': {scenario: {metric: sum(v[metric] for k, v in flow.context_transport.items()
                                                      if k.startswith(scenario + ':'))
                                          for metric in ('calls', 'stdout_bytes')}
                               for scenario in ('standard', 'lightweight', 'stale_recheck')},
            'basis': 'installed CLI with scripted edit and synthetic approval/evaluation',
            'installed_host_layout': host, 'work_id': flow.work_id, 'cli_transport': flow.cli_transport,
            'cli_calls': sum(row['calls'] for row in flow.cli_transport.values()),
            'required_acceptance_fragments': len(criteria), 'source_sha256': digest(req),
            'full_source_bytes': req.stat().st_size, 'selected_text_bytes': len(selected.encode()),
            'response_bytes': response_bytes, 'before_exit_code': before_code,
            'after_exit_code': after_code, 'after_test_count': 2, 'code_sha256': code_sha256,
            'implementation_stdout_bytes': {'json': json_bytes, 'slim': len(slim), 'task_show': detail_bytes},
            'assembly_comparison': {
                'equivalent_selected_content_and_blockers': True, 'cli_calls_per_assembly': 1,
                'fresh_stdout_bytes': fresh_bytes, 'receipt_stdout_bytes': backed_bytes,
                'fresh_elapsed_ms': round(fresh_elapsed, 2), 'receipt_elapsed_ms': round(backed_elapsed, 2),
            },
            'fixture_verification_after_source_change': 'stale',
            'ledger_free_regression': {'before_exit_code': before.returncode, 'after_exit_code': after.returncode},
            'elapsed_ms': round((time.perf_counter() - started) * 1000, 2),
            'host_tokens': 'NOT_MEASURED', 'model_cost': 'NOT_MEASURED', 'independent_review': 'NOT_EVALUATED',
        }


def prompt_layout(kit: Path | str, project: Path | str, skill: str, work_id: str) -> dict:
    """Maintainer-only diagnostic prompt-layer manifest (lives in tools/, not adopter runtime)."""
    from devflow_runtime.common import bounded_read, valid_identifier
    from devflow_runtime.context.reuse import SKILL
    from devflow_runtime.context.sources import safe_file
    from devflow_runtime.limits import DEFAULT_CONTEXT_LIMITS, MAX_SOURCE_BYTES

    def _fp(root: Path | str, path: str) -> str:
        src = safe_file(root, path)
        if src.stat().st_size > MAX_SOURCE_BYTES:
            raise ValueError('Prompt-layout source exceeds bounded size: ' + path)
        raw = bounded_read(src, MAX_SOURCE_BYTES + 1)
        if len(raw) > MAX_SOURCE_BYTES:
            raise ValueError('Prompt-layout source grew beyond bounded size: ' + path)
        return 'sha256:' + hashlib.sha256(raw).hexdigest()

    if not valid_identifier(work_id) or not SKILL.fullmatch(skill):
        raise ValueError('Invalid work/skill identifier')
    load_contract(kit, skill)
    installed = (Path(kit) / 'manifest.json').is_file()
    manifest = json.loads(safe_file(kit, 'manifest.json').read_text(encoding='utf-8')) if installed else None
    policies = []
    for name, load_hint in (('core-protocol.md', 'CORE_OPERATING_PROTOCOL'),
                            ('workflow-and-handoffs.md', 'RELEVANT_SECTIONS_ONLY'),
                            ('context-selection.md', 'RELEVANT_SECTIONS_ONLY')):
        relative = 'shared/policies/' + name
        file = safe_file(kit, relative)
        raw = file.read_bytes()
        file_digest = hashlib.sha256(raw).hexdigest()
        path = '.corebase-devflow/' + relative if installed else relative
        if installed and manifest['shared']['files'].get(path) != file_digest:
            raise ValueError('Managed shared policy changed: ' + path)
        policies.append({'kind': 'shared_policy', 'path': path, 'digest': 'sha256:' + file_digest,
                         'bytes': len(raw), 'load': load_hint})
    stable = []
    project_rules = Path(project).resolve() / 'AGENTS.md'
    if project_rules.is_file() and not project_rules.is_symlink():
        stable.append({'kind': 'project_rules', 'path': 'AGENTS.md',
                       'digest': _fp(project, 'AGENTS.md'), 'load': 'IF_APPLICABLE'})
    locations = []
    if installed:
        for host, host_data in sorted(manifest.get('hosts', {}).items()):
            host_locs = []
            for suffix, kind in [('references/contract.json', 'selected_skill_contract'), ('SKILL.md', 'selected_skill_entry')]:
                rel = host + '/skills/' + skill + '/' + suffix
                cand = safe_file(project, rel, False)
                if cand.is_file():
                    fp = _fp(project, rel)
                    if host_data.get('files', {}).get(rel) != fp.split(':', 1)[1]:
                        raise ValueError('Managed skill file changed: ' + rel)
                    host_locs.append((kind, rel, fp))
            if host_locs and len(host_locs) == 2:
                locations = host_locs
                break
    else:
        for suffix, kind in [('references/contract.json', 'selected_skill_contract'), ('SKILL.md', 'selected_skill_entry')]:
            rel = 'skills/' + skill + '/' + suffix
            f = Path(kit).resolve() / rel
            if f.is_file():
                locations.append((kind, rel, 'sha256:' + hashlib.sha256(f.read_bytes()).hexdigest()))
    if len(locations) != 2:
        raise ValueError('Complete validated selected-skill instructions required')
    stable.extend({'kind': k, 'path': p, 'digest': d, 'load': 'RUNTIME_ONLY' if k == 'selected_skill_contract'
                   else 'CURRENT_SKILL_ONLY'} for k, p, d in locations)
    return {
        'schema': 'devflow-prompt-layout', 'work_id': work_id, 'selected_skill': skill,
        'provider': 'HOST_MANAGED',
        'ordered_layers': [
            {'layer': 'host_and_tool_instructions', 'ownership': 'HOST', 'stability': 'HOST_DEFINED'},
            {'layer': 'project_rules_and_current_skill', 'ownership': 'DEVFLOW_HOST_INTEGRATION',
             'stability': 'UNTIL_FILE_OR_SKILL_CHANGE', 'references': stable,
             'shared_policy_references': policies,
             'prefix_segments': [
                 {'scope': 'PROJECT', 'references': [r for r in stable if r['kind'] == 'project_rules']},
                 {'scope': 'CURRENT_SKILL', 'references': [r for r in stable if r['load'] == 'CURRENT_SKILL_ONLY']},
             ]},
            {'layer': 'current_work_and_selected_sources', 'ownership': 'TASK',
             'stability': 'DYNAMIC', 'references': [{'work_id': work_id, 'skill': skill}]},
        ],
        'context_budget': {'unit': 'bytes', 'retrieval_defaults': dict(DEFAULT_CONTEXT_LIMITS),
                           'skill_entry_target': 2048, 'mandatory_context_may_be_dropped': False,
                           'host_tokens': 'NOT_MEASURED'},
        'reuse_previous_skill_instructions': False, 'cache_hit': 'NOT_OBSERVABLE',
    }
