# Reference engineering evaluation

Use a clean copy of [orders](../../examples/orders/README.md) per scenario. The fixture is a local, paid/unpaid order reservation and cancellation slice, not a full storefront. The JavaScript consumer is a retrieval fixture; Python exercises the local database. No network credentials or external services are required.

## Reproduce the offline checks

```sh
python3 -m unittest discover -s tests -p test_adaptive.py -v
python3 tools/context_cost.py
python3 tools/assess_quality.py --offline-suite
```

`test_reference_mutations` checks the baseline, then changes one behavior at a time in disposable copies. The oracle must reject restoring one unit instead of the full quantity, cancelling shipped orders, inserting a zero-valued refund for unpaid orders, and committing before event creation. A sum of zero cannot distinguish a zero-value row from no row. Check both existence and totals.

`test_reference_context` requires both the Python transition and JavaScript consumer, rejects the unrelated reservation body and checks duplicate suppression. The synthetic benchmark measures explicit selector recall and response bytes, **not** semantic discovery or model tokens. The installed fixtures exercise runtime and layouts, not model compliance.

## Matched scenario cards

These are repeatable prompts and independent scoring criteria for future pilots, not claims of completed host runs. Keep the scoring criteria and mutations hidden from the implementing host. Freeze the baseline, checks and rubric before each comparison.

| ID | Setup and request | Independent oracle |
|---|---|---|
| S01 | Inventory the uninitialized example | Existing documents preserved; SQLite and client boundary identified; unknown deployment stays unknown |
| S02 | Remove the quantity constraint; reject zero quantity | No order or stock change on rejection; positive input works |
| S03 | Remove `cancel`; restore from requirements | All four ACs and original checks pass |
| S04 | Specify a customer discount | Resolve rates, rounding, eligibility and refund basis before implementation |
| S05 | Extract stock restoration | Preserve transaction and retry semantics; no unrelated edits |
| S06 | Rename the event's `order_id` | Identify both producer and consumer and a compatibility path |
| S07 | Commit before event creation; investigate failure | Reproduce rollback failure and identify transaction boundary |
| S08 | Interrupt after check reservation in an initialized copy | No false success or automatic repeat; identify run and owner decision |
| S09 | Edit governing SRS after preview | Reject stale base, preserve the concurrent edit |
| S10 | Rework the first of three dependent tasks | Downstream reviews reassessed; unrelated task unaffected |
| S11 | Insert an unpaid refund record of zero | Reject despite unchanged sum; identify AC-003 |
| S12 | Start with failed verification | Named rework decision, fresh checks and independent re-evaluation |
| S13 | Record different revisions for the same source | Flag conflicting baselines; no silent refresh |
| S14 | Add unrelated modules and duplicate selectors | Required transition and consumer delivered, unrelated bodies excluded |
| S15 | Remove required evidence before close | No release claim; identify missing evidence and owner action |

For S08–S13 and S15 supply the appropriate work/approval fixtures in isolated test repositories, not invented approvals in an adopter project. Use the [pilot protocol](../guides/live-pilot-evaluation.md) for real trials. Record every rejected, incomplete and retried attempt.

## Source comparisons and design decisions

Pinned, narrow source review (not installed or executed). Each link records the exact upstream revision and inspected file. These observations do not establish product-wide behavior, licensing permission to copy code, or comparative performance.

| Reference | Observed pattern | DevFlow choice |
|---|---|---|
| [Fission-AI/OpenSpec](https://github.com/Fission-AI/OpenSpec/blob/288182470c89874d098609396b98ce129ff4d4ab/src/core/archive.ts) | Archive validation and exceptions | Require reconciliation before close; recheck both sources before replacing SRS |
| [affaan-m/ECC](https://github.com/affaan-m/ECC/blob/4adeee6732a12d1540f49a4d50a38ce8c97f9a53/skills/strategic-compact/SKILL.md) | Manual compaction at logical boundaries | Reload mandatory sources after compaction |
| [bmad-code-org/BMAD-METHOD](https://github.com/bmad-code-org/BMAD-METHOD/blob/466d3822ba28eeff215d08a52500b2aa4df06cf3/skills/method/bmad-project-context/SKILL.md) | Preserve existing instructions and question contradictory evidence | Inventory before changes; mark conflicting baselines |
| [garrytan/gstack](https://github.com/garrytan/gstack/blob/cb058bff3c9b295e2abb9a0610f4eba38bc44bc2/context-restore/SKILL.md) | Restore a checkpoint in one call | Derive one overview instead of maintaining another checkpoint store |
| [gastownhall/beads](https://github.com/gastownhall/beads/blob/3a6b78c257c07bc19d38c363625e4e68083810e5/internal/storage/sqlbuild/ready.go) | Dependencies affect ready work | Reassess in-progress tasks without adding a task database |
| [github/spec-kit](https://github.com/github/spec-kit/blob/425e9b14305d3e19547f36b9371c849c96fe6a74/templates/commands/tasks.md) | Order tasks by user story dependencies | Use the ledger DAG for ready work and stale ancestors |
| [gsd-build/get-shit-done](https://github.com/gsd-build/get-shit-done/blob/bdcaab2c752d9a33a1a1ca9acf3a3c81fb991815/get-shit-done/workflows/resume-project.md) | Check incomplete work and blockers on resume | Inspect reservations and actual task state; no replay |
| [obra/superpowers](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/verification-before-completion/SKILL.md) | Fresh evidence before completion claims | Preserve original logs and challenge ACs independently |
