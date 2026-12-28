# Build an AI software factory with your team

An AI software factory is a repeatable way to turn a request into a reviewed change and learn from its behavior in production. DevFlow supplies the engineering rules and checks, not a hosted platform. Your AI host controls tools; your team authorizes changes, accepts results and controls delivery.

Pilot one reversible change in a service with known owners. Have one developer propose the criteria and a second independently predict failure cases. Compare elapsed review time, missed cases and rework with a comparable recent task before expanding use.

## Choose who performs the work

Start with one host and explicitly selected skills. Where independent verification is required, use a reviewer who can inspect the original criteria, diff and evidence without relying on the implementer’s verdict. Switching skill names alone does not establish independence.

If multiple agents work in parallel, give each a separate workspace, an explicit scope and a common baseline. Review the combined diff and rerun affected checks on the integrated revision. Keep scheduling and sandbox permissions with the host or CI platform. See [factory architecture](architecture-overview.md#ai-software-factory-architecture) for ownership boundaries.

## Connect the tools you already use

```text
Owner decision → requirement → acceptance criterion → test
                      ↑                               ↓
              reviewed lesson                evidence at a revision
                      ↑                               ↓
           production observation ← release ← human acceptance
```

These are evidence relationships, not automatic steps. Select one of the 16 skills explicitly. A small fix can reuse an existing requirement and regression check without creating a task ledger. A missing mandatory input blocks the dependent activity.

| Engineering question | What to inspect |
|---|---|
| Living Knowledge: which rule applies? | The governing requirement, owner decision and [source freshness](living-knowledge.md). |
| Adaptive Workflow: what needs authorization? | The [agreed scope](adaptive-work.md) and unresolved decisions. Routing is advisory only. |
| Context Engineering: what must the agent read? | [Required sources](context-and-memory.md) and the affected code. Reload after compaction or a handoff. |
| Reliable Execution: what changed? | The [actual diff and check records](reliable-execution.md) for the selected revision. |
| Engineering Assurance: what did we establish? | Independent [behavioral review](engineering-assurance.md), separate from acceptance and release. |

## Review one change

Suppose `REQ-001` requires safe retries. Link `AC-001` (a retry creates no second charge) to `TEST-001` (repeat the request and count persisted charges). In a tracked work item, record the pair on the same line of the governing test specification. For ledger-free work, use the executed-evidence row in the verification report. Never invent a result to complete the link.

```bash
./.corebase-devflow/bin/corebase-devflow impact analyze --work-id FEAT-001 --changed-id AC-001
```

Use your actual IDs. Review `criteria_without_test_links`, unmapped references and other [impact boundaries](../reference/cli-and-api.md). A linked test can still be unrun, stale or checking the wrong effect. Inspect original evidence at the relevant revision.

## Add a CI check without granting deployment access

For a repository that tracks the installed runtime, this optional GitHub Actions job checks documentation and declared knowledge sources. Adapt it to your existing pipeline; keep application tests and independent review separate. Run pull requests on isolated runners without deployment secrets or write permissions.

```yaml
name: Project knowledge
on: pull_request
permissions:
  contents: read
jobs:
  knowledge:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          persist-credentials: false
      - run: ./.corebase-devflow/bin/corebase-devflow check --docs --knowledge-map
```

Exit 3 means review is required. Do not convert it to success. Link the CI run, tested revision, command, outcome and retained logs in the existing review record. If the revision differs or logs are missing, obtain current evidence. A green job is neither acceptance nor deployment permission.

## Learn from delivery

Follow one retry rule through existing records. These identifiers are illustrative, not evidence or a new required template.

| Question | Where to look | What would prevent a conclusion? |
|---|---|---|
| Was `AC-001` exercised? | Inspect `TEST-001` and the persisted charge count in the CI run for revision A. | The test checked only the response code. |
| Did that build reach production? | Match the artifact digest from the build of A to the deployment record and environment. | Production runs a different digest. |
| Did retries cause duplicate charges? | Compare duplicate charges with total retries for that version and observation window. | Missing telemetry, mixed versions or no retries. |

If a duplicate appears, preserve a sanitized incident reference and ask the owner to compare the failure with the original rule. If the rule already prohibits duplicates, propose a regression case rather than weakening the requirement. If the rule is ambiguous, seek a decision before changing it. Never promote an observation into an approved instruction automatically.

For a [measured pilot](live-pilot-evaluation.md), compare total AI, execution, retry and human review costs across all attempts per independently accepted outcome. Report no accepted outcomes explicitly rather than dividing by zero. Track escaped defects and rework alongside cost. No telemetry service is required.

## Assess factory readiness

Start with the [factory snapshot](factory-operations.md) to locate missing inputs, pending reviews and stale evidence before selecting a change.

Choose one real change and ask someone outside the implementation to follow it without relying on chat history. Record the source and revision for each answer in the existing review. Mark gaps unknown rather than assigning a maturity score.

| Plane | Evidence to inspect |
|---|---|
| Control | Can the reviewer distinguish approved intent, authorized changes and the separate acceptance decision? |
| Intelligence | Can a fresh host locate the relevant sources, identify a missing prerequisite and stop without inventing permission? |
| Knowledge | Can the reviewer trace a rule to one current declaration, the applicable decision and affected consumers? |
| Execution | Can another engineer recover the exact change, reproduce the check and distinguish local results from CI? |
| Assurance and feedback | Can the reviewer connect independent results to the deployed artifact and an observation, then locate the reviewed follow-up? |

A local kit can support these activities without proving they happened. If the change has not shipped, report deployment and production learning as not assessed. Compare repeat work, escaped defects and review effort before expanding automation.

## Customization

Discover root instructions and module conventions separately. Record an observed pattern as an observation, not a mandatory standard. For example, a service test runner need not apply to every package. Ask the team owner to review scope, exceptions and the canonical source. Keep machine-specific settings local; follow [configuration and ownership](installation-and-setup.md#configuration-and-ownership).

For changes spanning repositories, identify producer and consumer owners, revisions, local checks and release order. Keep evidence in each owning repository; link it rather than copying approval. If a consumer is unavailable, mark compatibility unresolved. Review recurring corrections with the owner before changing shared guidance.
