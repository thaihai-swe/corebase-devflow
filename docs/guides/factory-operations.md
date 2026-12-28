# Factory operations

For the reasoning behind these commands, see the [governed factory walkthrough](governed-factory.md). It follows one refund request and explains why a plan never grants permission.

## Inspect the current workload

From an installed project, take a local snapshot before a review. Use a new HTML filename each time. The commands do not run skills, change work records or grant approval.

```bash
corebase-devflow workflow status
corebase-devflow workflow status --format json
corebase-devflow trace view --workspace --html workspace.html
```

In the [sample dashboard](../../website/src/public/examples/workspace.html), open **Attention**. Expand a signal and look up its work ID in **Workspace**. A work item can need both input and approval, so do not add the signal counts together. `review_required` counts continuation flags, not all signals. Check `inconsistent` records before interpreting totals. The report is private: it can contain project details.

| Observation | Scope and interpretation |
|---|---|
| Active work | Current canonical work folders, excluding archives. An unreadable ledger or a work item without one supplies no task counts. |
| Verified tasks | Current passing task verifications divided by all tasks in readable ledgers. Pending and stale tasks are not passes. |
| Verified mapped criteria | Count a criterion once per work item, only if **every** task mapped to it has fresh passing verification. Two tasks covering one criterion contribute one criterion, not two. Unmapped requirements are outside this denominator. |
| Attention | Missing inputs, document and plan reviews, interrupted writes, unsafe or incomplete evidence scans, blocked tasks, verification gaps and human decisions. An empty list is not clearance to execute. |

A dash means no denominator. Use `corebase-devflow workflow status --work-id FEAT-001 --engineering` with a real ID to inspect unmapped criteria and declared test links. To reproduce the snapshot, retain the JSON with the reviewed source revision and any uncommitted inputs; rerun against the same records. It is not an atomic snapshot of concurrent edits.

## Measure outcomes separately

A current status cannot tell you how often work required rework. For a defined review window, track first-pass acceptances and returns for rework against work items receiving a first decision. Measure review duration from submission to that decision. For escaped defects, link confirmed incidents to deployed builds over a stated observation window. Until you have those observations, the snapshot reports `NOT_MEASURED`, never a fabricated zero. Use the [paired pilot protocol](live-pilot-evaluation.md) to compare revisions.

## Review improvement candidates

```bash
corebase-devflow workflow improvements --human
corebase-devflow workflow improvements --work-id FEAT-001 --human
```

This read-only review groups inconsistent work records, interrupted writes, unsafe or incomplete evidence scans, blocked tasks, failed verification and stale evidence. Exit `3` means there are proposals to review. Exit `0` means none of those signals was found, **not** that the project is ready. The workspace view covers active work, not incident history. Multiple references to stale evidence do not establish a common cause.

1. Check the referenced work and task IDs at the observed revision. Reproduce the failure with a passing control. Discard false positives; do not repair records just to clear a signal.
2. For a local rule, record the cue, evidence, scope, owner and review trigger in the existing [project knowledge](living-knowledge.md). Keep single incidents with the work. The command neither saves proposals nor changes policy.
3. For a reproducible kit defect, prepare a **sanitized** example in a separate source checkout. Do not export project paths, credentials or incident text. With maintainer permission, capture a [negative scenario](live-pilot-evaluation.md#executable-skill-behavioral-evals-tools-run-skill-evals-py) using `tools/run_skill_evals.py --add-negative` and add a failing executable check when possible. For example, stale evidence already has a negative scenario (`verify-neg-03`); reuse it instead of adding duplicates.
4. Run the same scenario on both revisions, retaining the controls and the change in observed behavior. Have the owner review before adoption. Recheck recurrence over a comparable window; absence of current alerts alone does not establish improvement.

### Compare NVIDIA static reports (source kit only)

Optional: use a separately installed, trusted NVIDIA SkillEvaluator 1.5.0 with its security scanners. Provisioning scanners can require downloads. Do not enable it in a restricted environment without permission. This is **not** part of the zero-dependency runtime or the default offline suite.

Run the following in each reviewed source checkout. Save each output directory with its source revision and dirty-tree information. Do not mix reports from different runs.

```bash
reports=$(mktemp -d) || exit 1
echo "$reports"
for skill in skills/devflow-*; do
  skillevaluator tier1 "$skill" --no-llm -r json -o "$reports/${skill##*/}" || exit 1
done
```

Set `BEFORE` and `AFTER` to the two retained directories. The comparison itself runs locally and does not execute the scanner.

```bash
python3 tools/skill_reports.py "$AFTER" --baseline "$BEFORE"
python3 tools/run_skill_evals.py --mode dry-run
```

The comparator expects all 16 skill directories, each with `skillevaluator-tier1.json`. Exit `2` indicates missing, invalid, incomplete or incompatible data. Exit `3` calls for review of failed candidate checks, high/critical findings, a lower score or increased findings at any severity. Exit `0` means no such regression was detected. Compare the actual findings too: counts can hide a new issue replacing an old one. These unsigned reports do not establish provenance, permission or live agent effectiveness. Use [matched trials](live-pilot-evaluation.md) for observed behavior.

## Plan without starting work

```bash
# New work: compare a localized fix with a change that affects billing.
corebase-devflow workflow plan --intent fix --signal localized --human
corebase-devflow workflow plan --intent fix --signal localized --risk billing --human

# Existing work: use a real active ID, including after interruptions.
corebase-devflow workflow plan --work-id FEAT-001 --risk billing --human
```

`workflow route` suggests one entry point. `workflow plan` explains a sequence of possible activities. The first example proposes a regression check, scope review, bounded implementation and independent review without requiring a new task ledger. The billing example adds risk review and asks whether design, a test plan and a ledger apply. Neither creates records or declares an omission. Risk flags are supplied by the caller or implied by the selected intent, not inferred from the code.

For an existing item, follow these checks before selecting an activity:

1. Inspect `attention` and `delivery_status`. A recovery issue can leave only a reconciliation step. Use `workflow resume --work-id FEAT-001` to examine the underlying evidence. Never repeat a write based on the plan.
2. Read `activities` as a proposal, not a queue. `after` names the preceding activity. `PRESENT` is not acceptance. Resolve `UNRESOLVED` applicability and `REVIEW_REQUIRED` decisions with the owner. Only sourced omissions enter `omitted`. When a higher-risk route intersects recorded omissions, `reassess_omissions` requires owner review and suppresses implementation advice.
3. Inspect `task_dependencies` for the actual ledger edges. For example, `"T002": ["T001"]` means T002 depends on T001. Use `task graph --work-id FEAT-001` for task state and `task parallel-ready --work-id FEAT-001` for potential overlaps. Neither reserves a workspace.
4. Select each skill explicitly and obtain any required separate authorization. Regenerate the plan after changes, providing the same applicable risks. Fresh verification does not authorize release.

The plan is disposable. The [execution boundary](../specs/factory-execution.md) describes why there is no automatic dispatch, worker mode or execution flag.
