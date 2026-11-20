# Engineering integrity — normative contract

This file owns cross-skill evidence integrity and state distinctions. Skill procedures and templates MUST NOT weaken it. [Artifact contracts](artifact-contracts.md) own locations, [identifier rules](requirement-identifiers.md) own identity, [manual handoffs](workflow-and-handoffs.md) own continuity fields, and [approval rules](approval-and-gates.md) own human decision authority. [Task workflow](task-workflow.md) owns task field responsibilities and transitions; [context selection](context-selection.md) owns the eight-phase protocol.

## Reference identity and scope

- Work IDs are independent of milestones: new `FEAT-001`, `BUG-001` and `EN-001` items use one `artifacts/{work-id-and-name}/` workspace each. Preserve existing canonical IDs and paths, including milestone-derived and step IDs; migration requires explicit authorization.
- `AC-001`, `TEST-001`, `TASK-001` IDs are unique **within** a work item; reference them in explicit columns, not merely narrative text. `REQ-001` is a requirements identifier when applicable.
- Canonical chain: explicit work objective → work requirements → acceptance criterion → planned test → implementation task → executed evidence → verification decision. Link governing project requirements when applicable. Milestone allocation is optional grouping by work ID/path, not a required parent or work-requirements owner. Release readiness is separate from optional milestone closure evidence. A stage may be NOT_STARTED but must not silently claim complete coverage.
- Each link refers to a real canonical artifact, not a copied secondary specification. A traceability row marked unlinked or N/A needs a reason and reviewer disposition.

## States and evidence

- Document states: `NOT_STARTED`, `DRAFT`, `IN_REVIEW`, `ACCEPTED`, `BLOCKED`, `STALE`, `SUPERSEDED`. A generated draft cannot approve itself.
- Check outcomes: `NOT_RUN`, `PASS`, `FAIL`, `BLOCKED`, `DEFERRED`, `WAIVED`. `WAIVED` requires named authority and justification, not a simulated PASS. Canonical task receipts support the narrower PASS/FAIL/BLOCKED/NOT_RUN set; task execution and independent verification have separate lifecycle states defined in [task workflow](task-workflow.md).
- A PASS test needs test ID, full command or CI job identifier, exit code/result, timestamp UTC, environment, source revision (and dirty-worktree note), and existing immutable CI URL or local evidence path under `evidence/`.
- Evidence for a different revision is stale until impact analysis confirms continued applicability. Never interpret words `PASS` or `APPROVED` in free-form prose as proof.
- A validator may declare STRUCTURAL_PASS but MUST leave `engineering_approval` as `NOT_EVALUATED`.

Document acceptance and engineering approval are separate. Approval decisions use `APPROVED`, `REJECTED`, `BLOCKED`, `CONDITIONAL`, or `PENDING`. Freshness uses the declared source state, including `CURRENT_AS_CHECKED`, `CHANGED`, and `UNKNOWN`. Context output completion (`PARTIAL`, `BLOCKED`, `DONE_WITH_EVIDENCE`) is a separate dimension.

For existing records, interpret document `REVIEWED` as review performed, not acceptance; retain `IN_REVIEW` until acceptance is explicit. Interpret document `APPROVED` as `ACCEPTED` only with its recorded authority, preserving the approval record. Execution aliases `PASSED`/`FAILED` map to `PASS`/`FAIL`. Preserve original records; update machine-readable fields explicitly before validation. Never infer approval during conversion.

## Changes and resumption

On any relevant upstream change, enumerate affected ACs, tests, tasks, and evidence; flag potentially stale downstream artifacts. A handoff includes work ID, artifact paths, source revisions, completed and remaining task IDs, executed checks, blocked operations, current dirty/clean revision, human decisions required, and next action. Unknown is explicitly `UNKNOWN`.

## Host and trust boundaries

Host tools enforce permissions, approvals, and sandboxing. DevFlow scripts do not execute agent workflows. Optional provider command execution is an explicit trusted-maintainer action; never run registry commands or extra user-supplied arguments merely because a project file says they are active.

## Acceptance and review controls

Every acceptance criterion must have an observable outcome, at least one linked planned test, and an explicit negative or boundary case where applicable. A planned test cannot stand in for executed proof. Store command, exit status, date/time, environment, source revision and evidence path for a claimed result. A named authorized human reviewer decides approval; a skill may only recommend it. Security-sensitive steps are never bypassed by simplified workflows.

For independent review, ask three questions: (1) do accepted requirements and ACs reflect the work objective, user intent and applicable constraints; (2) does the implementation correctly satisfy them; and (3) is the actual evidence relevant, current, reproducible and of sufficient test quality? Map the first to **specification correctness**, the second to **engineering correctness**, and assess the third across both findings. Review meaningful regression tests, applicable negative or boundary cases, whether tests were weakened, and whether expected results were derived independently from requirements or trusted behavior rather than copied from the implementation. Record evidence and gaps; resolve intent conflicts and approvals through authorized human decisions, not inference.

Keep the existing two distinct findings. The optional `verification_axes` metadata records both with explicit evidence or `NOT_RUN` and does not grant approval. These questions do not change its schema, invalidate existing reports, or require a new file.


## Shared completion checks

Checklists that reference this section require these checks in addition to their stage-specific acceptance conditions. Retrieve this bounded section; a reference does not waive a check.

- [ ] All applicable required and conditional input roles are resolved or recorded as BLOCKED, never fabricated.
- [ ] Output follows this skill's unique template and its contractual destination (or a reconciled project-owned path).
- [ ] Evidence and source freshness are cited; NOT_RUN, UNKNOWN and NOT_APPROVED are not converted into PASS.
- [ ] No unrelated artifacts are created, no approval is inferred, and no next skill is automatically invoked.
- [ ] Handoff identifies current work ID, artifacts, blockers, actual status and prerequisites for the next user invocation.
