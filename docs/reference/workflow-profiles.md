# Workflow profiles

Use `workflow route --intent feature` with actual scope and risk signals. A profile describes suggested depth, not a mandatory sequence. Inspect the first skill and rationale before proceeding.

| Profile | Suitable case | Check before proceeding |
|---|---|---|
| `debug` | Unexplained regression | Reproduce and isolate the cause before selecting a fix. |
| `quick` | Confirmed local change | Check that data, security and public contracts are unaffected. |
| `standard` | Cross-module behavior | Agree on interface, independent tests and task boundaries. |
| `high-risk` | Migration, sensitive operation or external contract | Confirm approval, recovery and consumer evidence. |
| `full` | Broad product lifecycle | Reuse accepted discovery and architecture instead of recreating them. |

For existing work, [resume](../guides/session-management.md) instead of rerouting. See [intent inputs](../guides/adaptive-work.md#start-with-intent) and the [router source](../../runtime/devflow_runtime/workflow/router.py).
