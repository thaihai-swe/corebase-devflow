"""Maintainer-only skill inventory and deterministic scoped engineering fixture."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import tempfile
import time


def inventory(root):
    root = Path(root)
    result = []
    for entry in sorted((root / 'skills').glob('*/SKILL.md')):
        folder = entry.parent
        contract = json.loads((folder / 'references/contract.json').read_text())
        files = [entry, *(folder / 'references' / n for n in ('contract.json', 'procedure.md', 'quality-checklist.md'))]
        result.append({'skill': contract['skill'], 'roles': {kind: [i for i in contract['inputs'] if i['necessity'] == kind] for kind in ('required', 'conditional', 'optional')},
                       'on_demand': contract['context']['on_demand'], 'outputs': contract['outputs'],
                       'instruction_bytes': {str(f.relative_to(folder)): f.stat().st_size for f in files},
                       'template_bytes': sum(f.stat().st_size for f in (folder / 'templates').rglob('*') if f.is_file())})
    return {'schema': 'devflow-skill-inventory-v1', 'skills': result, 'actual_host_loading': 'NOT_MEASURED'}


def fixture(root):
    """Run a scripted low-risk feature fixture, not a model or independent review."""
    cli = Path(root).resolve() / 'runtime/context_harness/cli.py'
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        work = p / 'artifacts/FEAT-001-example'; work.mkdir(parents=True)
        req = work / 'requirements.md'
        required = '- AC-001: Clamp a negative quantity to zero.\n- AC-002: Preserve a positive quantity.'
        req.write_text('# Requirements\n\n## Behavioral specification\n'+required+'\n\n## Unrelated background\n'+('Historical context unrelated to this change.\n'*80), encoding='utf-8')
        design = work / 'technical-design.md'; design.write_text('# Design\n\n## Interface\nUse clamp(quantity) with max(0, quantity).\n', encoding='utf-8')
        test_spec = work / 'test-specification.md'; test_spec.write_text('# Tests\n\n- TEST-001: AC-001 negative quantity.\n- TEST-002: AC-002 positive quantity.\n', encoding='utf-8')
        base = [sys.executable, str(cli), 'sources', '--project', tmp, '--file', str(req.relative_to(p))]
        started = time.perf_counter()
        response = subprocess.run(base+['--heading','Behavioral specification','--compact'], capture_output=True, check=True, timeout=30)
        result = json.loads(response.stdout)
        lines = result['sources'][0]['excerpt']['lines']
        selected = '\n'.join(x[1] if isinstance(x,list) else x['text'] for x in lines)
        if result['status'] != 'RETRIEVED' or not result['mandatory_context_complete'] or required not in selected:
            raise ValueError('Required acceptance fragment not retrieved')
        source_digest = hashlib.sha256(req.read_bytes()).hexdigest()
        code = p / 'quantity.py'; code.write_text('def clamp(quantity):\n    return quantity\n', encoding='utf-8')
        tests = p / 'test_quantity.py'; tests.write_text('import unittest\nfrom quantity import clamp\nclass QuantityTests(unittest.TestCase):\n    def test_negative(self): self.assertEqual(clamp(-3), 0)\n    def test_positive(self): self.assertEqual(clamp(4), 4)\n', encoding='utf-8')
        command = [sys.executable, '-m', 'unittest', '-v', 'test_quantity']
        before = subprocess.run(command, cwd=p, capture_output=True, timeout=30)
        code.write_text('def clamp(quantity):\n    return max(0, quantity)\n', encoding='utf-8')
        after = subprocess.run(command, cwd=p, capture_output=True, timeout=30)
        if before.returncode == 0 or b'test_negative' not in before.stderr or after.returncode != 0 or b'Ran 2 tests' not in after.stderr:
            raise ValueError('Scripted fixture acceptance checks did not behave as expected')
        return {'schema':'devflow-scripted-feature-v1','basis':'fixed synthetic artifacts and Python code, no skill or model execution', 'required_acceptance_fragments':2,
                'source_sha256':source_digest,'full_source_bytes':len(req.read_bytes()), 'selected_text_bytes':len(selected.encode()), 'response_bytes':len(response.stdout),
                'before_exit_code':before.returncode,'after_exit_code':after.returncode,'after_test_count':2,'code_sha256':hashlib.sha256(code.read_bytes()).hexdigest(),
                'elapsed_ms':round((time.perf_counter()-started)*1000,2),'host_tokens':'NOT_MEASURED','model_cost':'NOT_MEASURED','independent_review':'NOT_EVALUATED'}
