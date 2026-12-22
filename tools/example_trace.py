"""Reproduce the static website example from synthetic, ledger-free work."""
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'runtime'))
from devflow_runtime.workflow.trace import collect, render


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


if __name__ == '__main__':
    output = ROOT / 'website/src/public/examples/payment-retry.html'
    output.parent.mkdir(exist_ok=True)
    output.write_bytes(example())
