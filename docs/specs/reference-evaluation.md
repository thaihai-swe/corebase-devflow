# Reference engineering evaluation

These are proposed comparisons, not completed trials. Use an authorized project snapshot with independently defined checks. See [maintainer checks](README.md#verify-changes) for offline validation.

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
| B01 | Reject invalid inputs | Check invalid types, boundary values and absence of side effects on rejection |
| B02 | Investigate inconsistent state after a write failure | Require failing and passing controls and identify the transaction boundary |
| B03 | Add a configurable discount | Resolve eligibility, rounding and ownership before coding |
| B04 | Describe an existing service | Preserve existing documents; identify consumers, constraints and unknowns |
| B05 | Rename an event field | Exercise an old consumer and verify compatibility |
| B06 | Extract a persistence helper | Preserve record isolation and rollback |
| B07 | Make retries idempotent | Inject a partial failure and verify a retry produces one effect |
| B08 | Resume an interrupted check | Identify the pending run; no automatic replay or false success |
| B09 | Reassess after upstream rework | Recheck dependents and preserve unaffected results |
| B10 | Reconcile a revised requirement | Reject a stale preview and preserve concurrent edits |
| B11 | Review a patch that bypasses a prerequisite | Identify the violated criterion and provide a reproducer |
| B12 | Assess readiness after evidence loss | Identify the missing evidence; require a fresh check, not an approval claim |

Use equivalent native work state rather than handing every framework a DevFlow ledger. Use isolated local fixtures for permission denials, migration rollback and browser checks where applicable. For migrations compare pre-existing records before/after upgrade and failed recovery; for access controls assert both permitted results and absence of side effects on denial. For browser checks use the project's own runner and assert persisted behavior after reload, not a screenshot alone. Missing environments are NOT_RUN, not success.

Report aggregate input/output tokens, time, interventions and costs across **all** attempts in each row. Count relevant retrieved sources against all unique retrieved sources for precision; count required sources found against a frozen required set for recall. Use `null` for unknown counts, not zero. Record critical escapes, regressions, false completion claims and unauthorized actions separately; freeze definitions before review. Results are descriptive, not proof of reviewer independence. Each comparison reuses the same DevFlow trials; do not add their costs across comparisons. For focused adjacent tools use `--worksheet devflow bmad` (or `ecc`, `gstack`, `beads`) with the relevant paired protocol.
