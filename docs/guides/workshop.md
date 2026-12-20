# Workshop: specify a safe retry

## 1. Rehearse a change offline

Run from the kit root in Bash with Python 3.9+. This creates a disposable project with a single example requirement, not an application or a benchmark.

```bash
lab=$(mktemp -d) || exit 1
mkdir "$lab/docs"
echo 'REQ-001: Retrying a paid cancellation must not create a second refund or restore stock twice.' > "$lab/docs/requirements.md"
bash install.sh --target "$lab" --host codex --non-interactive
(
  cd "$lab" || exit 1
  ./.corebase-devflow/bin/corebase-devflow workflow inventory
)
```

Confirm the inventory lists `docs/requirements.md`. The original requirement should remain unchanged. Open `$lab` to [practice writing a specification](first-workflow.md).

## 2. Challenge the acceptance criteria

On paper, compare two retries that both return success. One records a single refund; the other records two. Which assertion distinguishes them? Ask a reviewer to check both refund count and stock changes. A successful response alone proves neither.

Record unresolved questions about partial failure, unpaid orders and shipped orders. Do not infer business rules from the example. For real evaluation, use [the pilot protocol](live-pilot-evaluation.md).
