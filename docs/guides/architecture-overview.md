# CoreBase DevFlow — Architecture overview

DevFlow connects a developer’s request to repository changes and reviewable evidence. The coding host runs the model and controls tools. DevFlow supplies skill instructions and local checks. People decide what to authorize and accept.

## AI software factory architecture

The factory is the team, its tools and the way it delivers software. **DevFlow is the engineering harness inside that factory.** Start with one coding host, a Git repository, the installed kit and your existing tests. Connect CI and production records where available. Nothing here requires a central server or an agent scheduler.

```text
People decide scope, authorize work and review outcomes
                         │
           AI host + DevFlow instructions
                         │
          Repository + local runtime checks
                         │
            Project tools and CI evidence
                         │
          Authorized release and operations
                         │
       Observations → owner review → proposed change
```

The lines show how information travels, not permission to act. The five factory planes below group responsibilities across tools. They are not deployment units or additional DevFlow pillars.

| Factory plane | Components | Who owns the decision or record? |
|---|---|---|
| Control | Intent management, workflow, governance and security | People decide scope and approvals. DevFlow records work conditions. Hosts and infrastructure enforce access. |
| Intelligence | AI intelligence, engineering harness | The host runs the model and tools. DevFlow supplies skills, policies and checks. A generated plan is a proposal. |
| Knowledge | Knowledge management, context engineering | Project owners maintain requirements and decisions. DevFlow retrieves relevant sources and flags gaps. A session cache is disposable. |
| Execution | Execution environment, delivery management | Project tools run checks. CI builds artifacts. The delivery platform controls deployment and rollback. DevFlow does not hold production credentials. |
| Assurance and feedback | Engineering assurance, observability, learning and optimization | Reviewers assess evidence. Operators supply observations. Owners decide whether findings change specifications, tests or conventions. |

Follow the [governed factory design](governed-factory.md) from a refund request to independent verification and a reviewed regression. It distinguishes current advisory planning from proposed host execution.

Use [the team adoption guide](team-adoption.md) to connect an existing pipeline and review a change. For instance, a passing test on one revision does not establish the behavior of a different deployed build.

## How the parts fit together

```text
┌──────────────────────────────────────────────────────────────┐
│                         DEVELOPER                            │
│                                                              │
│       Intent · Requirements · Decisions · Authorization       │
│                    Review · Acceptance                       │
└──────────────────────────────┬───────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────┐
│                       AI CODING HOST                         │
│                                                              │
│             Codex · Claude Code · OpenCode                   │
│                                                              │
│    Model · Reasoning · Tools · Editing · Shell · Permissions  │
└──────────────────────────────┬───────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────┐
│                     COREBASE DEVFLOW                         │
│             Repository-Native AI Engineering Harness             │
│                                                              │
│  ┌────────────────────────────────────────────────────────┐  │
│  │                 16 ENGINEERING SKILLS                  │  │
│  │                                                        │  │
│  │   Product · Engineering · Development · Quality        │  │
│  │             Delivery · System Knowledge                │  │
│  └───────────────────────────┬────────────────────────────┘  │
│                              │                               │
│  ┌───────────────────────────▼────────────────────────────┐  │
│  │              ADAPTIVE ENGINEERING WORKFLOW             │  │
│  │                                                        │  │
│  │         Intent · Scope · Risks and safeguards          │  │
│  │         Impact · Scope · Dependencies · Readiness      │  │
│  └───────────────────────────┬────────────────────────────┘  │
│                              │                               │
│  ┌──────────────────┬────────▼─────────┬──────────────────┐  │
│  │                  │                  │                  │  │
│  │      LIVING      │     CONTEXT      │   ENGINEERING    │  │
│  │    KNOWLEDGE     │   ENGINEERING    │    ASSURANCE     │  │
│  │                  │                  │                  │  │
│  │ Requirements     │ Selection        │ Verification     │  │
│  │ Architecture     │ Retrieval        │ Traceability     │  │
│  │ Decisions        │ Budgeting        │ Evidence         │  │
│  │ Conventions      │ Deduplication    │ Quality Gates    │  │
│  │ Freshness        │ Reuse            │ Approval checks  │  │
│  │ Reconciliation   │ Handoff          │ Readiness        │  │
│  │                  │                  │                  │  │
│  └──────────────────┴──────────────────┴──────────────────┘  │
│                                                              │
│  ┌────────────────────────────────────────────────────────┐  │
│  │                  RELIABLE EXECUTION                    │  │
│  │                                                        │  │
│  │  Task Lifecycle · Dependencies · State · Concurrency   │  │
│  │  Recovery · Evidence Integrity · Validation · Safety   │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                              │
└──────────────────────────────┬───────────────────────────────┘
                               │
              ┌────────────────┴─────────────────┐
              ▼                                  ▼
┌────────────────────────────┐    ┌────────────────────────────┐
│   OPTIONAL NATIVE TOOLS    │    │     PROJECT TOOLCHAIN      │
│                            │    │                            │
│  Context Mode              │    │  Build · Tests · Lint      │
│  GitNexus MCP              │    │  Formatting · Types · CI   │
│  OpenCodeReview            │    │  Project-native commands   │
│  Host-managed integrations │    │  Language-specific tools   │
└────────────────────────────┘    └────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│                 REPOSITORY-OWNED KNOWLEDGE                   │
│                     Source of Truth                          │
│                                                              │
│   Requirements · Architecture · Decisions · Conventions     │
│   Source Code · Tests · Tasks · Evidence · Documentation    │
│                    Git · Change History                      │
└──────────────────────────────────────────────────────────────┘
```

This is a logical architecture diagram, not a mandatory execution pipeline. In particular, optional native tools are accessed directly through the coding host, not proxied through DevFlow. See [host integration](installation-and-setup.md#optional-providers-and-host-integration) for setup and fallbacks.

## From request to review

Consider a change to cancel a paid order. Each step below is a decision point, not an automatic handoff.

1. **Living knowledge.** Locate the current cancellation rules, inventory code and tests. If the rules disagree with the implementation, record the conflict and ask the owner which behavior is intended. [Check source freshness](living-knowledge.md).
2. **Adaptive workflow.** A change to refund behavior affects billing, even if the patch is small. Review retries and transaction integrity and identify the decisions needed before implementation. [Decide what applies](adaptive-work.md#decide-what-applies).
3. **Context engineering.** Load the selected skill’s required inputs, then retrieve the cancellation handler and its consumers. After a session reset, reload mandatory sources rather than relying on a summary. [Select context](context-and-memory.md).
4. **Reliable execution.** For a structured plan, record dependencies in `implementation-tasks.json`. Check plan approval and task authorization separately. After interruption, inspect the ledger and evidence before repeating a check. [Resume safely](adaptive-work.md#continue-safely).
5. **Engineering assurance.** Independently check whether retries restore stock only once and whether a failed refund leaves consistent state. Link observations to acceptance criteria. A valid ledger cannot establish these outcomes. [Review the workflow](workflows.md).

## How the specification stays current

```text
Owner decision → Requirement → Acceptance criterion → Planned test
                                      │                    │
                                      └── Task and change ─┘
                                                │
                                   Independent verification
                                                │
                                    Release readiness review
                                                │
                                  External deployment, if approved
                                                │
                              Observations → Owner reassessment
```

These arrows describe evidence links, not automatic execution. For the cancellation example, a plan can cover every criterion while still missing the effect of a retry. The [retry workshop](workshop.md) shows how to challenge the criteria. If a retry defect recurs, record the correction and its scope for review. Change the governing specification only when the intended behavior changes.

## Where to look next

- [Skill catalog](../reference/skills.md): which skill owns each output.
- [Architecture specification](../specs/architecture.md): component boundaries, trust and design decisions.
- [System design](../specs/system-design.md): contracts, state transitions and validation.

## Follow one change through the five pillars

[Living Knowledge](living-knowledge.md) identifies the current refund policy. [Adaptive Workflow](adaptive-work.md) distinguishes investigation from a known change. [Context Engineering](context-and-memory.md) selects the policy, code and tests that matter. [Reliable Execution](reliable-execution.md) coordinates writes. [Engineering Assurance](engineering-assurance.md) challenges the result. See the [worked specification](specification-driven-development.md) and [team rollout](team-adoption.md).
