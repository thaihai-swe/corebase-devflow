# Build an AI software factory with your team

An AI software factory is a repeatable way to turn a request into a reviewed change and learn from its behavior in production. DevFlow supplies the engineering rules and checks, not a hosted platform. Your AI host controls tools; your team authorizes changes, accepts results and controls delivery.

Pilot one reversible change in a service with known owners. Have one developer propose the criteria and a second independently predict failure cases. Compare elapsed review time, missed cases and rework with a comparable recent task before expanding use.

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

After an authorized release, compare a version-specific observation with the expected behavior. For example, check the duplicate-charge count over the agreed window. Missing data is unknown, not zero. Escalate discrepancies to the owner. Propose a scoped lesson or regression test for review; do not automatically rewrite requirements or agent instructions.

For a [measured pilot](live-pilot-evaluation.md), compare total AI, execution, retry and human review costs across all attempts per independently accepted outcome. Report no accepted outcomes explicitly rather than dividing by zero. Track escaped defects and rework alongside cost. No telemetry service is required.

## Customization

Discover root instructions and module conventions separately. Record an observed pattern as an observation, not a mandatory standard. For example, a service test runner need not apply to every package. Ask the team owner to review scope, exceptions and the canonical source. Keep machine-specific settings local; follow [configuration and ownership](installation-and-setup.md#configuration-and-ownership).

For changes spanning repositories, identify producer and consumer owners, revisions, local checks and release order. Keep evidence in each owning repository; link it rather than copying approval. If a consumer is unavailable, mark compatibility unresolved. Review recurring corrections with the owner before changing shared guidance.
