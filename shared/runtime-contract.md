# Local runtime contract

Skills remain usable as Markdown procedures. When a project uses the Python runtime, the rules below apply.

## Task policy

New work items use `strict_v1`. Existing records without that field keep their legacy policy. Strict tasks complete all six delivery skills. A lightweight profile is available only for legacy work.

| Skill | Entry state | Successful exit state | Required output |
|---|---|---|---|
| engineering-specify | SELECTED or SPECIFYING | SPEC_REVIEW | feature_specification |
| engineering-design | SPEC_APPROVED or DESIGNING | DESIGN_REVIEW | technical_design |
| engineering-tests | DESIGN_APPROVED | TEST_PLANNED | test_specification |
| development-tasks | TEST_PLANNED | TASKS_READY | implementation_tasks |
| development-implement | TASKS_READY or IMPLEMENTING | VERIFYING | implementation_record |
| quality-verify | VERIFYING | VERIFYING | verification_report |

Use full `devflow-` skill names with the CLI. Specification needs a registered request source. Design needs the reviewed specification. Later stages need their upstream artifacts. A PRD or milestone is required only when the selected scope needs it.

`skill-begin` checks inputs and records an invocation. `skill-finish --status READY` checks output files, required headings, ownership, and handoff. These checks establish structure, not engineering quality. Failed operations do not advance the workflow. Use `DRAFT`, `BLOCKED`, or `FAILED` to close an invocation without advancing it. Continue a bounded implementation task in the same invocation; checkpoints preserve progress.

Register output artifacts with unique artifact IDs and `--work-item`. The work item determines the default feature directory. Use `--path` for existing project documents. Document text remains authoritative.

## Reviews and acceptance

After specification or design exits, record a review with `approve --artifact`. The review names the work item, stage, actor, role, rationale, and exact artifacts. Then use `transition` to enter `SPEC_APPROVED` or `DESIGN_APPROVED`.

A review snapshots the current required sources and named artifacts. Changed files or declarations require a new review. An artifact status alone does not prove review. Actor and role are local declarations. The host owns identity and authorization.

Completed stages retain their input and output digests. Changed upstream inputs require those stages to run again. Verification also binds the reviewed check records; a new check run requires a new verification invocation.

Both `accept` and `transition --to ACCEPTED` apply the same acceptance policy. Strict tasks need all six completed stages, current outputs, current specification and design reviews, accepted prerequisites, and current passing checks. `gate` reports reasons without accepting the task. Missing coverage links are advisory and never change this gate.

## Executed evidence

Configure each local check with `confirm-check --input PATTERN` and its exact command. Repeat `--input` for each input set. Use `--exclude-input` for generated outputs. Configure task provider inputs with `provider-inputs`.

Strict checks require declared inputs. Patterns must be relative to the project and match files. Git internals and DevFlow operational state cannot be inputs. Capture code, tests, and relevant configuration. Inputs need not be Git tracked.

The runner compares file inventories, content digests, required sources, and command configuration before and after execution. Added or removed matching files also invalidate evidence. Changes outside declared inputs do not invalidate it. An accurate input declaration remains the project owner's responsibility.

Execution records have stable run IDs. Older records remain in history. `evidence` records external claims; it cannot manufacture verified results. Check execution uses caller permissions and is not sandboxed. The Git revision is diagnostic information, not proof of a clean worktree.

## Context and conversation continuity

`context`, `compile`, `context-explain`, and `delta` use one compiler. Budgets default to bytes. Use `--budget-unit characters` for character counts. Legacy `*_chars` fields remain compatibility aliases; use the explicit usage fields for new integrations. Token counts are estimates and do not limit the host's model window.

The compiler selects registered sources and available foundation files under fixed channel and total budgets. Missing, stale, or oversized required sources return `CONTEXT_INCOMPLETE`. The host reads other relevant files directly. The compiler does not provide project-configured section selection or search roots. Retrieved content cannot override host or user instructions.

Without `--conversation`, the runtime returns full selected context. With a conversation ID, it returns changed sections and a pack ID. Call `context-ack` only after the host has received that pack. Compilation does not acknowledge delivery. Start a new conversation ID for each new chat. Use `--reset-context` after compaction or loss of context. Durable fingerprints do not prove the live chat still contains the source.

`session-checkpoint` records the objective, progress, blockers, decisions, and next action. Session records do not become authoritative project documents.

## Knowledge and coverage

Knowledge can declare tags and applicable work items. Compilation selects current applicable findings under the optional budget. Stale findings are reported and omitted. Findings cite source files and do not replace requirements.

Use `trace-register` to register requirements, acceptance criteria, implementation tasks, and test cases. Its anchor names an existing Markdown heading. Preserve project IDs. Refresh the same registration after reviewing a changed definition; do not reassign its identity.

Use `link` in upstream-to-downstream order: requirement to criterion, criterion to implementation task, and criterion to test case. A test case names a declared check. Multiple links are permitted. `coverage --id` reports gaps and stale evidence. Use `--format markdown` for a readable report. Verification and audit include advisory coverage findings.
