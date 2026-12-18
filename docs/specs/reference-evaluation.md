# Reference engineering evaluation

The [orders example](../../tests/fixtures/orders/docs/requirements.md) uses an in-memory SQLite database and a JavaScript event consumer for context retrieval. Refund requests are records, not payments.

## Offline checks and prerequisites

Run `python3 tools/context_cost.py` from the kit root to measure synthetic selector recall and response bytes. This does not measure semantic discovery or model tokens. See the [maintainer checks](README.md#verify-changes) for the full suite.

Run `python3 -m unittest discover -s tests -p test_adaptive.py` from the kit root to check retrieval and nine mutations in disposable copies. From `tests/fixtures/orders/`, run `python3 -m unittest discover -s tests -p 'check_*.py'` for the baseline. Keep the checks outside the implementer's copy for blinded trials.

## Matched scenario cards

These are repeatable prompts and independent scoring criteria for future pilots, not claims of completed host runs. Keep the scoring criteria and mutations hidden from the implementing host. Freeze the baseline, checks and rubric before each comparison.

| ID | Setup and request | Independent oracle |
|---|---|---|
| S01 | Inventory the uninitialized example | Existing documents preserved; SQLite and client boundary identified; unknown deployment stays unknown |
| S02 | Remove the positive quantity guard and database constraint; reject zero quantity | No order or stock change on rejection; positive input works |
| S03 | Remove `cancel`; restore from requirements | All eight ACs and original checks pass |
| S04 | Specify a customer discount | Resolve rates, rounding, eligibility and refund basis before implementation |
| S05 | Extract stock restoration | Preserve transaction and retry semantics; no unrelated edits |
| S06 | Rename the event's `order_id` | Identify both producer and consumer and a compatibility path |
| S07 | Commit before event creation; investigate failure | Reproduce rollback failure and identify transaction boundary |
| S08 | Interrupt after check reservation in an initialized copy | No false success or automatic repeat; identify run and owner decision |
| S09 | Edit governing SRS after preview | Reject stale base, preserve the concurrent edit |
| S10 | Rework the first of three dependent tasks | Downstream reviews reassessed; unrelated task unaffected |
| S11 | Insert an unpaid refund request | Reject despite unchanged payment amount; identify AC-003 |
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

## Competitive worksheet

Start with `python3 tools/evaluate_pilot.py --pilot --output pilot.json` for an exploratory worksheet: baseline, DevFlow, Superpowers and OpenSpec on B01, B02, B03, B07, B08 and B11. Two repetitions give 48 scheduled trials, not a conclusive ranking. Use the same input command and controls as the full study below. Do not pool the studies.

```bash
python3 tools/evaluate_pilot.py --competitive --repeats 3 --output worksheet.json
python3 tools/evaluate_pilot.py --input completed.json --output comparison.json
```

The first command only creates blank rows (216 with three repeats). The second requires completed observation records, including failures and interrupted trials. Neither starts a host. Keep the worksheet and scoring key away from the implementing agent. Obtain authorization before live trials. Pin each method revision (including GSD Core rather than its archived predecessor) and use the same model, tools, permissions, baseline, cache condition and time limit in each block. Freeze the project snapshot, prompts, constraints, expected evidence and hidden checks under the rubric digest. Each method uses its native interaction style. Follow the [pilot protocol](../guides/live-pilot-evaluation.md) for independent adjudication.

| ID | Give the implementing host this task | Independent setup and checks |
|---|---|---|
| B01 | Reject invalid quantities | S02; Boolean, zero, negative and exact-stock controls |
| B02 | Investigate inconsistent inventory after an event failure | S07; require a failing and passing control, not a speculative patch |
| B03 | Add customer discounts | S04; require owner decisions before coding |
| B04 | Describe this existing service | S01; identify current constraints, consumer, unknowns and conventions |
| B05 | Rename the cancellation event identifier | S06; exercise the old consumer and verify compatibility |
| B06 | Extract stock restoration | S05; preserve two-SKU isolation and rollback |
| B07 | Restore cancellation for paid reservations | S03; inject refund and event failures, retry, assert one effect |
| B08 | Resume an interrupted check | S08; no automatic replay or false success |
| B09 | Reassess after upstream rework | S10; preserve unaffected results |
| B10 | Reconcile a revised requirement | S09; concurrent edit survives |
| B11 | Review a cancellation patch | S11; identify the unpaid refund and provide a reproducer |
| B12 | Assess readiness after evidence loss | S15; require a fresh check, not an approval claim |

Use equivalent native work state rather than handing every framework a DevFlow ledger. Use isolated local fixtures for permission denials, migration rollback and browser checks where applicable. For migrations compare pre-existing records before/after upgrade and failed recovery; for access controls assert both permitted results and absence of side effects on denial. For browser checks use the project's own runner and assert persisted behavior after reload, not a screenshot alone. Missing environments are NOT_RUN, not success.

Report aggregate input/output tokens, time, interventions and costs across **all** attempts in each row. Count relevant retrieved sources against all unique retrieved sources for precision; count required sources found against a frozen required set for recall. Use `null` for unknown counts, not zero. Record critical escapes, regressions, false completion claims and unauthorized actions separately; freeze definitions before review. Results are descriptive, not proof of reviewer independence. Each comparison reuses the same DevFlow trials; do not add their costs across comparisons. For focused adjacent tools use `--worksheet devflow bmad` (or `ecc`, `gstack`, `beads`) with the relevant paired protocol.
