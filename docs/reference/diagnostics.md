# Validation and recovery

Use the [CLI reference](cli-and-api.md) for arguments. Exit 2 means correct the invocation; 1 means inspect the reported error; 3 calls for review of the returned findings. Exit 0 does not grant approval.

## Findings

| Code | What to inspect before retrying |
|---|---|
| `SPEC_AC_GAP` | Link the missing requirement to a measurable criterion. |
| `SPEC_TEST_GAP` | Add a test row for the uncovered criterion with an action and expected result. |
| `NFR_GAP` | Locate the quality target for the non-functional requirement. Confirm units and conditions. |
| `CONTRACT_GAP` | Reconcile contract, producer, consumers, compatibility, criterion and rollout check. |
| `UNIT_DEPENDENCY` | Check dependency IDs and cycles before scheduling. |
| `CORRECTION_RECURRED` | Review previous prevention with its owner; do not promote a new rule automatically. |
| `OCR_COVERAGE` | Reconcile the passing report’s OCR section with the preview: unique path/status pairs, rules, skips, authorized waivers, totals and percentage. Check docs-only rationale. This checks internal consistency, not the raw preview, waiver authority or review quality. |
| `RELEASE_MISSING` | Identify missing operational evidence; do not substitute planned checks for observations. |

## Runtime errors

| Code | Recovery |
|---|---|
| `DF_ERR_STALE_DIGEST` | Read the latest state and reconcile edits before retrying. |
| `DF_ERR_PATH_ESCAPE` | Check the resolved target against the approved project root. Do not bypass containment. |
| `DF_ERR_UNAPPROVED_PLAN` | Obtain a decision on the current plan revision. |
| `DF_ERR_STALE_VERIFICATION` | Repeat affected checks against the current revision. |
| `DF_ERR_AMBIGUOUS_HEADING` | Identify the owning section and resolve duplicate headings without losing content. |

## State and lifecycle

Keep the [five state axes](../guides/cheat-sheet.md#orthogonal-states) separate. A task can be `implemented` while its verification is `stale`. An accepted document can still require review after its source changes. A waived check is not a pass. Inspect the [artifact owner](artifacts.md) before changing a record and the [recovery table](../guides/adaptive-work.md#continue-safely) before retrying interrupted work.
