# Choose the smallest safe workflow

Start with a single intention. Invoke one skill in your host; the suggestions below are **not** a chain or a grant of authority. Most users never need to run a CLI.

| I want to… | Start here | Example request |
|---|---|---|
| Understand an existing repository | `devflow-product-discover` | Find the order boundary, current checks and undocumented decisions. Propose changes only. |
| Investigate a symptom | `devflow-engineering-investigate` | Reproduce the duplicate inventory release and isolate the cause. |
| Specify a known change | `devflow-engineering-specify` | Define cancellation behavior for reserved and shipped orders. |
| Design a solution | `devflow-engineering-design` | Compare ways to make stock updates atomic with refunds. |
| Plan a change | `devflow-development-tasks` | Map tests, targets and prerequisite tasks to the approved criteria. |
| Implement or resume | `devflow-development-implement` | Inspect FEAT-001 and resume only the currently authorized task. |
| Verify | `devflow-quality-verify` | Independently challenge retries and failure paths using original evidence. |
| Maintain knowledge | `devflow-system-knowledge` | Identify conventions affected by the cancellation change. |

See the [complete skill catalog](../reference/skills.md) or follow the [order cancellation walkthrough](architecture-overview.md#from-request-to-review).

## Decide what applies

- Confirm scope. For a localized correction, reproduce and check the behavior. Justify any omitted artifact with current sources.
- Investigate unknown causes. Trace dependencies across modules and identify gaps in tests before deciding design and task boundaries.
- Add safeguards for each risk, even for one-line changes. Review ownership, contracts and recovery where relevant.

The host supplies the signals after reading evidence. By default `route` reads no repository files. [Optional inspection](../reference/workflow-routing.md#inspect-relevant-sources) can surface leads, not establish complete impact. Reassess when scope expands. A route is not permission to generate every possible artifact.

### One reason can cover several decisions

If existing tests already define the expected behavior and a design change is unnecessary, cite that evidence once. For example, during specification:

```bash
corebase-devflow workflow set-omission --work-id BUG-001 \
  --stage technical-design.md --stage test-specification.md \
  --reason "Only correct the displayed label; existing tests cover it and the interface is unchanged" \
  --source-ref tests/labels.py
```

Use real paths and review the updated requirements. This replaces neither approval nor verification. If the reasons differ, record them separately. A missing document is an open question, not an omission. An existing task plan still governs execution.

## Adopt without replacing local conventions

1. Inspect existing instructions, index, architecture, manifests, CI and tests. `workflow inventory` checks known root markers and configured docs paths; it does not execute project commands or recursively classify every package. Inspect additional module roots manually.
2. Distinguish observed facts (source), declarations (documents), approved decisions (owner evidence), inferences, conflicts and unknowns. These are review categories, not new persisted approval states. Missing markers are not proof of absence.
3. Confirm the actual build/test commands and service boundaries. Ask the owner about conflicts. Propose only necessary additions to the existing profile and link canonical documents. Never treat a starter as an approved fact.
4. Inspect `check --docs --knowledge-map` for source drift and differing recorded revisions. A mismatch can reflect intentional history; don't silently update hashes. See [living knowledge](living-knowledge.md).

## Continue safely

Ask for the current work ID and an explicit task when multiple scopes are possible. The agent can use `workflow resume --work-id FEAT-001 --format slim` before assembling fresh task context. Inspect the current branch and actual diff; a Git revision does not identify the original branch. `UNKNOWN` is not clean. Status counts are recorded outcomes, not a new execution or an approval.

| Finding | Action |
|---|---|
| Missing or mismatched start receipt | Reconfirm current actor, plan revision and approval. Obtain explicit scoped authorization. |
| Stale ancestor or changed baseline | Reinspect upstream work first, then independently reassess dependent tasks. Rework requires explicit permission. |
| `INTERRUPTED_WRITE`, `UNFINISHED_CHECK` | Confirm no writer is active. Preserve the temporary file/log and compare the ledger, original evidence and source. Resolve with the owner; never replay side effects. Use a new run ID for an authorized retry. |
| `UNLINKED_EVIDENCE` | Check independent evidence, receipts and history. Direct ledger links are only a heuristic. Do not delete or adopt the file automatically. |
| `UNSAFE_EVIDENCE` or `SCAN_LIMIT` | Stop and inspect the directory or scope with the owner. A partial scan cannot establish closure. |
| `PREVIEW_ONLY`, `STALE_BASE` or `REVIEW_REQUIRED` delta | Inspect added, modified and removed requirement IDs, unchanged constraints and affected references. Rebase where necessary. Reconcile against the reviewed target with review references before closure. |
| Lost session, compaction or changed checkout | Reload required sources without delta reuse. Never assume that a chat summary or previous command succeeded. |

For a new conversation, `workflow resume --work-id FEAT-001 --prompt` prepares a short request to inspect the work again. It does not restore model memory.

After reconciliation run `workflow close-check --work-id ID`. A successful check means ready for human review, not accepted or released. No command in this guide automatically repairs evidence or approves work.

## Start with intent

`workflow route --intent feature` adds a first skill, routing signals and an editable prompt. Supported intents: `feature`, `fix`, `investigate`, `refactor`, `api`, `migration`, `new-product`. Supply actual scope with `--signal` and repeat `--risk` for each material constraint. A known defect is not automatically localized. API changes and migrations imply safeguards. Investigation comes first for an unknown cause. Use `workflow resume` for existing work instead of starting over.

The website advisor renders a subset of these CLI choices at build time using Python 3.9+. It does not inspect your project. Replace placeholders and disclose additional constraints before invoking a skill.

For a nested service, run `workflow inventory` at the root and `workflow inventory --module services/orders` for the service. Compare the local contract, test and practice markers with root instructions. Trace one path from request to consumer and test. Label observed patterns separately from owner-approved conventions. Inventory lists known markers only, never executes project commands or establishes that a practice is required.


## Verify lightweight work without a ledger

After independently checking behavior, record the executed rows in `verification-report.md`. Run `corebase-devflow workflow baseline --work-id BUG-001 --implementation src/app.py --implementation tests/check.py` with **every** reviewed project-relative file. Compare the observations with the tested revision and evidence. Insert the returned `block` verbatim once on its own lines in the report. The command is read-only, not approval or a test. It observes local files only (128 implementation and 128 evidence paths maximum, 32 MiB aggregate, bounded per file). Remote-only evidence or removed files need review; never regenerate a baseline to silence drift. Historical reports without a binding require fresh verification. `next`, `resume` and `close-check` use the same lightweight gate.

To export source observations, repeat the fresh `context assemble` selection with `--source-plan-only` before editing. Save successful JSON only in a new private temporary file and pass it to `context handoff --create --source-plan FILE` for the same work and skill. This optional second observation contains roles, paths and digests, not excerpts or the objective. It is not proof of delivery; compare it to the reviewed inputs. Changed sources require review, not a silently refreshed receipt.


## Reassess when scope changes

For explanation only, avoid creating a work package. Use project-native review and checks for non-behavioral maintenance where project policy allows. For behavior changes, choose an entry point: understand and plan (discover, define, roadmap, milestone); design and decide (architecture design/decision, investigate, specify, engineering design/tests); build and verify (tasks, implement, verify, release); maintain (knowledge, maintain).

Repeat `workflow route --intent fix --signal localized --risk authorization` with **all** current signals and risks after discovering a new dependency, broader scope or changed contract. Scope and assurance are independent. Routing is stateless and does not grant authorization. An omission candidate still needs an explicit applicability decision. Use `workflow resume --work-id ID --format slim` to see progress, blockers and the next manual choice.


## Review impact and durable knowledge

`impact` distinguishes direct neighbors, possible downstream effects and unmapped starting IDs in `impact_summary`. Ledger-free work links same-line requirements and ACs, executed tests, verification, and current baseline files. These are declared relationships, not semantic proof or an exhaustive code graph. Review `unknown_boundaries` even if nothing is mapped.

Use `workflow close-check --engineering --work-id ID` or `workflow status --engineering --work-id ID` to see project-wide knowledge reconciliation. Inspect pending owners and conflicting baselines; invoke `devflow-system-knowledge` manually when needed. `UNKNOWN` is not a clean bill of health. Unrelated project findings do not confer or withdraw work approval.
