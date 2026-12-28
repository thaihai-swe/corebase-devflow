# Governed AI software factory

> “Let customers cancel an order and receive a refund. A retry must never refund them twice.”

A coding agent can implement a cancellation endpoint. The harder questions are **what counts as the same refund, who may change the payment flow, and how a reviewer can tell that money moved only once**. The factory is the team, its tools and the way it answers those questions repeatedly. CoreBase DevFlow connects the answers to the work in the repository.

This is the design behind **Option B: governed orchestration with continuous improvement**. It sits between a checklist that leaves all coordination to the developer and an autonomous system that selects and executes its own work.

**Available today:** inspect work, review improvement candidates and generate advisory plans. People still select every skill explicitly. **Proposed:** a trusted host could coordinate a bounded set of authorized activities, and later isolate parallel workers. Neither execution mode is enabled. The [product requirements](../specs/product-and-requirements.md), especially `DF-CON-04` and `DF-SEC-01`, govern current behavior.

## Follow one change from request to evidence

In an installed project, preview the refund request without starting work:

```bash
corebase-devflow workflow plan --intent feature --signal cross-module --risk billing --human
```

The caller supplies the billing risk. DevFlow returns an `assured` plan with a safeguard for transaction integrity, retries and idempotency. The result says `ADVISORY`, `authorization: NOT_EVALUATED` and `next_skill_auto_invoked: false`. It does not create the feature or contact a payment service.

Here is how a team could use that plan. The decisions and identifiers below are illustrative, not evidence from a real payment system.

| Activity | What the team needs to establish |
|---|---|
| Review risk | If the provider accepts a refund but the caller times out, what identifies a retry? Ask the payment owner how to distinguish it from a legitimate second partial refund. |
| Specify behavior | Suppose the owner chooses a stable cancellation ID. `AC-001`: retrying the same cancellation after a timeout returns the original refund reference and creates no second refund. |
| Assess design and test needs | Trace the order service, payment adapter and provider. Decide how to recover an unknown outcome. Plan a test that observes the provider-side effect, not just the HTTP response. |
| Review and authorize | Agree on affected paths, exclusions, checks and stop conditions. Approving a task plan does not authorize a specific implementation attempt. |
| Implement and check | In an isolated fixture, simulate a timeout **after** the provider records the refund. Retry with the same ID. Save the command, revision, exit status and observed refund records. |
| Verify independently | A separate reviewer checks the original criterion and diff. Confirm one refund for the retry and use a distinct eligible cancellation as a control. A system that rejects every request must not pass. |
| Accept and learn | The owner decides whether to accept the change. Release is a separate decision. If a later incident exposes a missing case, link the observation to the deployed build before proposing a new regression test. |

The control matters. Two successful responses can conceal two refunds. A test that checks only response codes cannot establish `AC-001`, even when every test is green.

## Three systems, one set of records

```mermaid
flowchart TD
    H[People define scope and decisions] --> C[Coordination: what applies and what blocks it?]
    R[(Repository records)] --> C
    C --> P[Advisory plan]
    P --> S[Person selects a skill and confirms authority]
    S --> E[Engineering: host runs the selected work]
    E --> V[Independent review of change and evidence]
    V --> A[Owner decides acceptance]
    E --> R
    V --> R
    R --> I[Improvement: investigate a failure]
    I --> T[Reproduce and compare a proposed change]
    T --> D[Owner reviews the proposal]
    D -->|Only adopted changes| R
```

The arrows show how information and decisions flow. They do not trigger skills.

- **Engineering** uses the [16 skills](../reference/skills.md) to investigate, specify, design, implement, verify and maintain knowledge. The host supplies the model, tools and permissions.
- **Coordination** reads current requirements, applicability, dependencies, approval records and evidence. DevFlow explains which activities apply, what blocks them and what needs a decision. Today the person coordinates execution.
- **Improvement** turns an observation into a question the team can test. A reviewed lesson can change how the next task is specified or checked. An agent cannot promote its own suggestion into policy.

These responsibilities connect the existing five [product pillars](../specs/product-and-requirements.md#product-identity-and-positioning). **Living Knowledge** preserves the refund rule. **Adaptive Workflow** identifies the billing review. **Context Engineering** retrieves the relevant contract and callers. **Reliable Execution** ties the change to an authorized scope. **Engineering Assurance** tests the actual refund outcome. Coordination and learning run across all five.

### Separate intelligence from authority

| Question | Who answers it? | What must not be inferred? |
|---|---|---|
| What might fail? | The agent and engineers inspect sources and propose alternatives. | A plausible explanation is not a confirmed cause. |
| What is ready? | The local runtime checks recorded prerequisites, dependencies and freshness. | A ready task is not permission to start. |
| What can run or change? | The authorized owner grants scope. The host or CI enforces access to tools, files and services. | A typed name, repository flag or generated plan cannot authenticate an approver. |
| Did it work? | An independent reviewer checks behavior at the relevant revision. | Changing skill names alone does not create independence. |
| Can it ship? | Authorized people and the delivery system control acceptance, deployment and rollback. | A verification pass is not release approval. |

### Why the plan is disposable

Requirements own intended behavior. The task ledger, when needed, owns task dependencies and execution records. Verification reports and original evidence support review. Decisions and reviewed lessons belong in project documents. The plan and dashboard are views of those records, not a second task database.

If the payment adapter changes after verification, recompute readiness and check evidence freshness. Do not edit a dashboard to make it green. A new plan can be generated without a background service or an always-running model. The trade-off is that a saved plan can go out of date between observations.

See [system design](../specs/system-design.md) for the runtime components and [engineering traceability](../specs/engineering-traceability.md) for the links between records.

## Choose the smallest sufficient workflow

| Request | Appropriate starting point | What changes the plan? |
|---|---|---|
| Correct a documentation link | Confirm scope, correct the link and validate the destination. | No feature roadmap or task ledger is needed just for the correction. |
| Fix a localized defect with a known cause | Reuse the existing requirement, reproduce the defect and preserve a regression check. | Broader impact or missing tests can invalidate the quick route. |
| Investigate duplicate refunds with an unknown cause | Reproduce the symptom and compare competing explanations without editing application code. | A confirmed cause informs a separately authorized fix. |
| Add cancellation across services | Review payment risk, consumers, applicable design, tests and task boundaries. | Ambiguous identity, missing ownership or stale evidence stops the affected work. |

For existing work, the repository takes precedence over a generic starting sequence. `activities[].after` describes the proposed order of activities. `task_dependencies` describes actual ledger dependencies. A recorded omission is not permission to ignore newly discovered risk. Rerun the plan with the applicable risks after a change or interruption. See [factory operations](factory-operations.md#plan-without-starting-work) for the commands and exit codes.

## Four ways to coordinate work

These are operating models, not four selectable CLI settings.

| Model | What the developer asks for | Boundary | Availability |
|---|---|---|---|
| Manual | “Investigate this timeout without changing code.” | The developer explicitly selects one skill. | Current default |
| Assisted | “Show the work, dependencies and decisions needed for refunds.” | DevFlow proposes a plan. Each skill still requires selection. | Available today |
| Supervised | “Prepare requirements, design and tests. Stop before implementation.” | A trusted host would enforce a reviewed grant for those activities only. | Proposed, phase 4 |
| Delegated | “Run the approved independent tasks in isolated workspaces.” | A host would enforce worker limits, isolation and a separate integration review. | Proposed, phase 5 |

### What a supervised grant would mean

For the refund example, a reviewer might permit writes to three named planning documents for one work item at a specific revision, for up to 30 minutes. Application code, outbound network calls and deployment would remain outside scope. If the team discovers that partial refunds need a product decision, the activity stops even if time remains.

The authorizing system would have to verify the actor, approved scope, revision, limits and revocation status before each activity. The grant would not transfer to a different work item or silently expand after replanning. If the host cannot enforce a restriction, the activity stays manual. This example describes a possible grant, not a configuration file or approval.

### Why parallel work needs a separate review

```mermaid
flowchart TD
    B[Reviewed common revision] --> A[Isolated worker: payment adapter]
    B --> U[Isolated worker: cancellation UI]
    A --> C{Compatible changes?}
    U --> C
    C -->|No or unknown| S[Stop and reconcile with owners]
    C -->|Yes| M[Integrate into a reviewed workspace]
    M --> T[Test the combined revision]
    T --> V[Independent verification]
    V --> H[Human acceptance decision]
```

The UI and adapter might touch different files but disagree on how to represent a pending refund. `task parallel-ready` can flag overlapping declared targets today. It cannot reserve files, isolate workers or prove that two tasks agree on a shared contract. Under the proposed design, uncertain independence means serial execution. Passing worker tests never substitutes for testing the combined revision.

### Recover without repeating side effects

**An interruption tells you that the result is unknown. It does not tell you that nothing happened.** The same principle applies to a refund timeout and a coding agent that stops after editing files.

| Observation | Safe response |
|---|---|
| The session ended before a task update was saved. | Inspect `workflow resume`, the actual diff and evidence. Reconcile what completed before retrying. |
| A requirement or source changed after review. | Recheck applicability, approval scope and affected evidence against the new revision. |
| A check failed repeatedly or reached a budget limit. | Stop, preserve the attempts and report the blocker. Do not discard failed evidence. |
| A future worker loses authorization or collides with another worker. | Stop affected dispatch, preserve each diff and return to explicit review. Never reset a contributor's work to recover. |

The [execution boundary](../specs/factory-execution.md) explains the required policy decision, host tests and fallback for phases 4 and 5. No host has been selected here for automatic dispatch.

## Learn from a failure without teaching the wrong lesson

Suppose the team later finds that two retries arriving **at the same time** can still create duplicate refunds. The earlier test covered sequential retries. It did not test concurrency.

```mermaid
flowchart TD
    O[Observed duplicate refund] --> R[Reproduce with concurrent requests and a control]
    R --> F{What does the evidence support?}
    F -->|One incident| W[Keep evidence in the work record]
    F -->|Recurring domain issue| L[Propose a scoped project lesson]
    F -->|General skill gap| G[Create a sanitized regression scenario]
    L --> E[Compare before and after]
    G --> E
    E --> D{Owner review}
    D -->|Revise or reject| W
    D -->|Adopt| M[Measure recurrence under comparable conditions]
```

A useful **project lesson** might identify how this payment provider treats simultaneous calls for the same cancellation. Keep the source, revision, scope, owner and review trigger in the project. A potential **DevFlow improvement** is more general: ask test authors to distinguish sequential retries from concurrent duplicates where idempotency matters. Reproduce that gap with a synthetic fixture before proposing a change to a shared skill. Do not copy customer logs or private code into the source kit.

`workflow improvements` groups current signals and suggests investigations. It does not infer a common root cause, read production telemetry or rewrite skills. In this example a missing concurrency case might surface only through independent review or an incident report. That observation must come from the team.

### Decide whether an improvement helped

| Evidence | What it can establish |
|---|---|
| Package contracts and context budgets | The change preserves required structure and instruction limits. |
| NVIDIA Tier 1 comparison | Static scores or reported findings changed under comparable checks. |
| Behavioral regressions | A specific failure can be reproduced and an executable check distinguishes the original and revised behavior. A synthetic dry run alone cannot prove model behavior. |
| Semantic review | Instructions overlap, conflict or leave a decision unclear. |
| Matched live trials | With the same task, starting revision, host settings and rubric, did agents identify the missing concurrency case more often? |
| Engineering outcomes | Across comparable changes, did defects escape less often without shifting unreasonable work to reviewers? |

A score increase does not outweigh a missed refund defect. Count recurring failures against opportunities for recurrence. Record review time, rework, first-pass acceptance and escaped defects with a defined population and observation window. If no suitable observations exist, report `NOT_MEASURED`. The [evaluation guide](../evaluation/README.md) and [paired pilot protocol](live-pilot-evaluation.md) explain how to collect evidence.

## Delivery phases and decision gates

| Phase | Current boundary | What to verify before expanding |
|---|---|---|
| 1. Observe | Workspace status and the [offline dashboard](../../website/src/public/examples/workspace.html) group active work and evidence gaps. | Reconcile counts with source records. Missing or stale evidence cannot count as a fresh pass. |
| 2. Improve | Local review proposals, regression capture and saved NVIDIA report comparison are available. | Reproduce the problem and compare the proposed change. Owners decide adoption. |
| 3. Assist | Plans adapt to declared risks, existing work and interruptions. | Verify omissions, blockers and dependencies. Planning must not invoke skills or grant approval. |
| 4. Supervise | **Proposed.** Requires a reviewed exception to `DF-CON-04` and an enforcement-capable host. | Demonstrate actual denial of unauthorized actions, cancellation and recovery after a partial write. |
| 5. Coordinate parallel workers | **Proposed.** Depends on supervised recovery and separately reviewed isolation. | Test conflicts and integrated behavior. Compare against a serial pilot before expanding concurrency. |

The first three phases are useful without enabling either proposed mode. A team can keep manual execution, inspect [one real change](team-adoption.md#review-one-change) and determine whether better evidence and planning reduce rework before considering additional automation.
