"""Reproduce the offline dashboard examples from synthetic work."""
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'runtime'))
from devflow_runtime.workflow.trace import collect, render
from devflow_runtime.dashboard.workspace import workspace_page


def example():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        work = root / 'artifacts/work/FEAT-042-payment-retry'
        work.mkdir(parents=True)
        (root / 'docs').mkdir()
        (root / 'docs/product.md').write_text('''# Payment guarantees
Trace: OBJ-01 | Reduce duplicate payment charges
Trace: BR-01 | Charge once per payment key | OBJ-01
''')
        (work / 'requirements.md').write_text('''# Retry a payment
Trace: REQ-042 | Replay the stored payment result | BR-01
Trace: AC-01 | Same key returns the original receipt | REQ-042
Trace: AC-02 | Concurrent requests create one charge | REQ-042
''')
        (work / 'technical-design.md').write_text('''# Persist the first result
Trace: ADR-07 | Durable idempotency keys | REQ-042
Trace: DESIGN-01 | Payment handler and receipt store | ADR-07
Trace: IMPL-01 | Payment handler change at revision A | DESIGN-01
''')
        (work / 'verification-report.md').write_text('''# Retry checks
| TEST-04 | AC-01 | PASS | check replay | 0 | 2026-01-01T00:00:00Z | example | A | evidence/replay.log |
| TEST-05 | AC-02 | NOT_RUN | - | - | - | - | - | - |
''')
        (root / 'docs/delivery.md').write_text('''# Delivery notes
Trace: BUILD-01 | Build B from revision A, digest D | IMPL-01
Trace: OBS-01 | Retry observed, deployed version unknown
''')
        graph = collect(root, 'FEAT-042', ['docs/product.md', 'docs/delivery.md'])
        return render('FEAT-042', dict(revision='Synthetic payment retry', working_tree='Demo'), graph, example=True)


def workspace_example():
    sys.path.insert(0, str(ROOT / 'tests'))
    from task_support import SAMPLE_LEDGER
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        names = ('FEAT-042-payment-retry', 'BUG-017-duplicate-receipts', 'EN-008-checkout-telemetry',
                 'FEAT-043-refund-history', 'EN-009-reconcile-transactions')
        for index, name in enumerate(names):
            work = root / 'artifacts/work' / name
            work.mkdir(parents=True)
            if index >= 3:
                continue
            (work / 'requirements.md').write_text('REQ-001: AC-001\nAC-001: Validate.\nTEST-001: AC-001\n')
            ledger = dict(SAMPLE_LEDGER, work_id='-'.join(name.split('-')[:2]))
            (work / 'implementation-tasks.json').write_text(json.dumps(ledger))
        plan = root / 'artifacts/milestones/M1-checkout/milestone-plan.md'
        plan.parent.mkdir(parents=True)
        plan.write_text('\n'.join(f'- `artifacts/work/{name}`' for name in names[:3]))
        release = root / 'artifacts/releases/R1-payments/release-readiness.md'
        release.parent.mkdir(parents=True)
        release.write_text('## Operational evidence\n')
        return workspace_page(root, dict(revision='Synthetic checkout project', working_tree='Demo'), example=True)


if __name__ == '__main__':
    output = ROOT / 'website/src/public/examples/payment-retry.html'
    output.parent.mkdir(exist_ok=True)
    output.write_bytes(example())
    output.with_name('workspace.html').write_bytes(workspace_example())
