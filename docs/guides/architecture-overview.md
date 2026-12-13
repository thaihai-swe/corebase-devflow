# CoreBase DevFlow — Architecture overview

> **The AI provides intelligence. DevFlow provides engineering discipline. The repository preserves knowledge. Evidence establishes confidence. Humans retain authority.**

## 1. Existing architecture documentation

| Document | Purpose | Audience |
|---|---|---|
| [Architecture Specification](../specs/architecture.md) | Components, ownership, trust boundaries and architectural decisions | Architects and maintainers |
| [System Design Specification](../specs/system-design.md) | Internal mechanisms, execution sequences, state and contracts | Engineers |
| [Product and Requirements](../specs/product-and-requirements.md) | Product objectives, capabilities and boundaries | Product owners and engineers |
| [Adaptive Engineering Workflow](../guides/adaptive-work.md) | Workflow selection, adoption and recovery | Developers |
| [Context and Memory](../guides/context-and-memory.md) | Context selection, reuse and optimization | Developers and maintainers |
| [Living Knowledge](../guides/living-knowledge.md) | Knowledge ownership, freshness and maintenance | Engineering teams |
| [CLI and API Reference](../reference/cli-and-api.md) | Runtime operations and module responsibilities | Maintainers |

This guide connects these documents in one visual model.

---

## 2. CoreBase DevFlow — Architectural overview

This is how I would formally present our architecture.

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
│              Repository-Native Engineering Harness           │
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
│  │         Lightweight · Standard · Comprehensive         │  │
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
│  │ Freshness        │ Reuse            │ Authorization    │  │
│  │ Reconciliation   │ Handoff          │ Acceptance       │  │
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
│                            │    │  Project-native commands   │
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

This is a logical architecture diagram, not a mandatory execution pipeline. In particular, optional native tools are accessed directly through the coding host, not proxied through DevFlow.

---

## 3. Explanation of each architecture layer

### Layer 1 — Developer

**Responsibility: Engineering intent and decision authority.**

The developer defines what needs to be accomplished and retains control over consequential decisions.

Responsibilities include:

- Defining objectives.
- Clarifying requirements.
- Resolving ambiguity.
- Approving engineering decisions.
- Authorizing implementation.
- Reviewing results.
- Accepting deliverables.
- Approving releases.

The developer does not need to manage every internal DevFlow operation.

For example:

> Implement order cancellation with automatic inventory restoration and refund requests for paid orders.

DevFlow helps translate this intention into an engineering process.

However, it must not independently invent business rules or grant itself approval.

**Architectural principle: Human authority, AI-assisted engineering.**

---

### Layer 2 — AI Coding Host

**Responsibility: Intelligence and interaction with the development environment.**

Examples:

- OpenAI Codex.
- Claude Code.
- OpenCode.

The coding host provides:

| Capability | Responsibility |
|---|---|
| AI reasoning | Understanding and solving engineering problems |
| Model execution | Generating responses and implementation |
| File access | Reading project sources |
| File editing | Modifying authorized files |
| Shell execution | Running permitted project commands |
| Tool access | Connecting to native tools and MCP servers |
| Permissions | Controlling approved operations |
| Conversation | Managing the interactive session |

DevFlow does not need to reproduce these capabilities.

#### Why this is important

Many AI development products become unnecessarily complicated because they try to build their own agent, model router, memory system, terminal, tool registry and orchestration framework.

That is not our direction.

> The AI coding host provides intelligence. DevFlow provides engineering discipline.

---

### Layer 3 — Engineering Skills

**Responsibility: Expressing engineering capabilities through specialized, reusable instructions.**

The 16 skills are the primary user-facing interface.

They represent engineering responsibilities rather than individual tools.

For example:

| Engineering intention | Relevant skill |
|---|---|
| Understand an existing product | `devflow-product-discover` |
| Define product direction | `devflow-product-define` |
| Investigate a problem | `devflow-engineering-investigate` |
| Specify requirements | `devflow-engineering-specify` |
| Design a solution | `devflow-engineering-design` |
| Prepare implementation tasks | `devflow-development-tasks` |
| Implement changes | `devflow-development-implement` |
| Independently verify results | `devflow-quality-verify` |
| Maintain engineering knowledge | `devflow-system-knowledge` |
| Maintain project foundations | `devflow-system-maintain` |

Each skill should answer six questions:

1. What is its responsibility?
2. What information does it require?
3. What operations may it perform?
4. What output does it own?
5. What constitutes successful completion?
6. What should happen when it cannot proceed?

A skill is not an autonomous agent. It is an engineering capability explicitly selected by the user and interpreted by the coding host.

**Architectural principle: Specialized capabilities without autonomous orchestration.**

---

### Layer 4 — Adaptive Engineering Workflow

**Responsibility: Selecting the smallest sufficient engineering process for the work.**

Not every engineering task requires the same methodology.

```text
                   Engineering Intent
                           │
                           ▼
                    Impact Assessment
                           │
         ┌─────────────────┼──────────────────┐
         ▼                 ▼                  ▼
    Lightweight         Standard        Comprehensive
         │                 │                  │
    Known scope        Normal feature    Architecture
    Local correction   Dependencies      Security
    Limited impact     New behavior      Migration
    Simple checks      Scoped design     Public contract
```

#### Lightweight

Example:

> Correct an incorrect validation message.

Potential process:

```text
Understand → Correct → Check → Review
```

#### Standard

Example:

> Implement order cancellation.

Potential process:

```text
Specify → Design → Plan → Implement → Verify
```

#### Comprehensive

Example:

> Introduce multi-tenant billing and payment reconciliation.

Potential process:

```text
Discover → Analyze → Specify → Architecture
→ Design → Plan → Implement → Verify
→ Reconcile knowledge → Review readiness
```

These sequences are illustrative recommendations, not automatic skill chains.

The objective is to avoid two common problems:

- Too much process for trivial work.
- Too little engineering discipline for consequential work.

**Architectural principle: Engineering rigor proportional to impact.**

---

## 4. The three central engineering capabilities

This is the part of the architecture that I consider our most important product differentiation.

```text
┌─────────────────────┬─────────────────────┬─────────────────────┐
│                     │                     │                     │
│  Living Knowledge   │ Context Engineering │Engineering Assurance│
│                     │                     │                     │
│ What do we know?    │ What do we need?    │ How do we know      │
│                     │                     │ it is correct?      │
└─────────────────────┴─────────────────────┴─────────────────────┘
```

These three capabilities should work together throughout the engineering lifecycle.

### 4.1. Living Knowledge

**Responsibility: Keeping engineering knowledge aligned with the actual project.**

Typical AI coding assistants operate heavily from the current conversation.

However, real engineering projects exist across:

- Multiple sessions.
- Multiple developers.
- Multiple AI models.
- Multiple releases.
- Multiple years.

Our knowledge must survive all of these.

```text
Project Knowledge
│
├── Product Knowledge
│   ├── Business objectives
│   ├── Product requirements
│   └── Business rules
│
├── Engineering Knowledge
│   ├── Architecture
│   ├── System design
│   ├── Technical decisions
│   └── Coding conventions
│
├── Implementation Knowledge
│   ├── Source code
│   ├── Interfaces
│   ├── Dependencies
│   └── Tests
│
└── Historical Knowledge
    ├── Work records
    ├── Change decisions
    ├── Verification evidence
    └── Git history
```

Living knowledge is not simply generating more documentation.

It means maintaining relationships between:

```text
Requirements ↔ Design ↔ Implementation ↔ Tests ↔ Evidence
```

When a requirement changes, the affected engineering knowledge should be reassessed.

When implementation changes, relevant documentation and verification evidence should be checked for freshness.

**Architectural principle: Documentation is an engineering asset, not a disposable AI output.**

---

### 4.2. Context Engineering

**Responsibility: Providing the minimum sufficient information for the current engineering operation.**

A repository may contain thousands of files and hundreds of documents.

Loading all of them into every AI session is expensive and can reduce reasoning quality by introducing irrelevant information.

Instead:

```text
Entire Repository
       │
       ▼
Identify current objective
       │
       ▼
Select authoritative requirements
       │
       ▼
Identify affected implementation
       │
       ▼
Include applicable constraints
       │
       ▼
Include dependencies and evidence
       │
       ▼
Check freshness and completeness
       │
       ▼
Remove unnecessary duplication
       │
       ▼
Minimum Sufficient Context
```

DevFlow already provides mechanisms for:

- Operation-specific context budgets.
- Selective source retrieval.
- Partial file reading.
- Source fingerprinting.
- Context deduplication.
- Same-session reuse.
- Freshness checking.
- Compact task projections.
- Bounded handoffs.
- Context cost benchmarking.

#### Context Mode and GitNexus

These tools complement context engineering without becoming mandatory dependencies.

| Responsibility | Tool |
|---|---|
| Select authoritative engineering context | DevFlow |
| Inspect structural relationships and impact | GitNexus MCP |
| Reduce bulky tool output | Context Mode |
| Reason about selected information | AI coding host |

Each has a distinct purpose.

**Architectural principle: Optimize context sufficiency, not simply context size.**

---

### 4.3. Engineering Assurance

**Responsibility: Establishing whether engineering work satisfies its requirements and quality expectations.**

AI-generated code is not automatically correct because:

- It compiles.
- Tests pass.
- The AI says it is complete.
- A reviewer produces a positive summary.
- A task is marked implemented.

Engineering assurance connects the required behavior to the actual evidence.

```text
Requirement
     │
     ▼
Acceptance Criterion
     │
     ▼
Implementation
     │
     ▼
Applicable Test
     │
     ▼
Original Execution Evidence
     │
     ▼
Independent Assessment
     │
     ▼
Human Acceptance
```

DevFlow distinguishes two assessment axes.

#### Specification correctness

- Does the implementation satisfy the requirement?
- Are acceptance criteria covered?
- Are boundary conditions correct?
- Are failure and retry scenarios handled?
- Is the intended behavior observable?

#### Engineering quality

- Is the implementation maintainable?
- Does it follow project conventions?
- Does it respect architecture boundaries?
- Are applicable regressions checked?
- Is the change appropriately scoped?

The most important distinction remains:

```text
Implemented ≠ Verified ≠ Accepted ≠ Released
```

Each state represents a different engineering claim and requires appropriate evidence or authorization.

**Architectural principle: Completion claims must be supported by evidence.**

---

## 5. Reliable Execution

**Responsibility: Maintaining consistent engineering state across tasks, sessions and interruptions.**

This is the deterministic foundation underneath the three central capabilities.

```text
┌────────────────────────────────────────────────────────┐
│                  RELIABLE EXECUTION                    │
├────────────────────────────────────────────────────────┤
│                                                        │
│   Task Management          Dependency Management       │
│   Authorization            Evidence Integrity          │
│   State Transitions        Freshness Assessment        │
│   Concurrent Updates       Recovery Diagnostics        │
│   Validation               Traceability                │
│                                                        │
└────────────────────────────────────────────────────────┘
```

The canonical implementation task ledger is:

```text
artifacts/work/{work-id-and-name}/implementation-tasks.json
```

This allows work to continue without depending entirely on AI conversation history.

For example:

```text
Developer starts implementation in Codex
                  │
                  ▼
       Task progress is recorded
                  │
                  ▼
         Session is interrupted
                  │
                  ▼
      Developer opens a new session
                  │
                  ▼
      DevFlow reads repository state
                  │
                  ▼
      Checks dependencies and evidence
                  │
                  ▼
       Identifies safe continuation
```

The new session should not blindly trust the previous conversation or repeat an unfinished operation.

**Architectural principle: Resume from authoritative repository state, not AI memory.**

---

## 6. Optional native tools

**Responsibility: Extending specialized capabilities without increasing the core system's operational complexity.**

Our current integration strategy is intentionally minimal.

| Tool | Purpose | Integration |
|---|---|---|
| GitNexus | Structural code intelligence and change impact | Native MCP |
| Context Mode | Bulky output processing and context efficiency | Native host plugin |

The relationship should be:

```text
                  AI Coding Host
                  /      │      \
                 /       │       \
                ▼        ▼        ▼
           DevFlow   GitNexus   Context Mode
            Skills      MCP       Plugin
```

Not:

```text
AI Coding Host
       │
       ▼
    DevFlow
       │
       ▼
Provider Management Framework
       │
       ├── GitNexus Adapter
       ├── Context Mode Adapter
       ├── Language Tool Adapters
       └── Additional Providers
```

The second arrangement creates unnecessary code, configuration, maintenance and potentially duplicated functionality.

DevFlow should work successfully without either optional native tool.

**Architectural principle: Integrate capabilities, not tool-management infrastructure.**

---

## 7. Project toolchain

**Responsibility: Performing the actual project-specific engineering checks.**

DevFlow should be applicable across different technologies.

| Project | Example project-owned tools |
|---|---|
| JavaScript / TypeScript | npm, pnpm, ESLint, Vitest, TypeScript |
| Java | Maven, Gradle, JUnit |
| Python | pytest, unittest, mypy, Ruff |
| Go | Go test, Go vet |
| Rust | Cargo, Clippy |
| .NET | dotnet build, dotnet test |
| C/C++ | CMake, CTest |
| Mobile | Gradle, Xcode, Flutter tooling |

DevFlow does not need dedicated integrations for each of these.

The project defines its appropriate commands and quality obligations. DevFlow helps ensure that applicable checks are identified, executed when authorized, and supported by original evidence.

That is why removing the dedicated Ruff provider was the correct architectural decision.

**Architectural principle: The project owns its technology; DevFlow owns the engineering process.**

---

## 8. Repository-owned knowledge — The foundation

This is the most fundamental architectural decision.

```text
Project Repository
│
├── AGENTS.md
│
├── docs/
│   ├── Product requirements
│   ├── Architecture
│   ├── System design
│   ├── Engineering conventions
│   └── Technical decisions
│
├── artifacts/
│   └── work/
│       └── FEAT-001-order-cancellation/
│           ├── requirements.md
│           ├── implementation-tasks.json
│           ├── Verification reports
│           └── evidence/
│
├── Source code
├── Tests
├── Build configuration
├── CI configuration
│
└── .corebase-devflow/
    ├── Runtime
    ├── Shared contracts
    └── Configuration
```

The exact project structure can vary according to project conventions and configured paths.

The important point is ownership.

| Information | Authoritative owner |
|---|---|
| Business requirements | Approved project requirements |
| Architecture | Project architecture and decisions |
| Actual implemented behavior | Source code and observed execution |
| Engineering conventions | Project conventions |
| Work progression | Canonical task ledger |
| Verification results | Original execution evidence and assessments |
| Approval | Explicit authorized decisions |
| Change history | Git and historical work records |
| Context summaries | Derived information, not authority |
| AI conversation | Temporary working information |
| GitNexus graph | Derived structural information |

This means the project can retain its engineering knowledge even if the team changes AI models, coding hosts, or removes DevFlow itself.

**Architectural principle: The repository belongs to the project, not to the AI system.**

---

## 9. How the complete architecture works together

Consider a realistic feature:

> Allow customers to cancel an order before shipment, restore inventory, and issue a refund request when applicable.

The engineering lifecycle could look like this:

```mermaid
flowchart TD
    A[Developer Intent] --> B[Select Engineering Skill]
    B --> C[Assess Scope and Impact]

    C --> D[Retrieve Living Knowledge]
    D --> E[Assemble Sufficient Context]

    E --> F[Specify Requirements]
    F --> G[Design Solution]
    G --> H[Prepare Implementation Tasks]

    H --> I{Authorized?}
    I -->|No| J[Request Decision]
    J --> I

    I -->|Yes| K[Implement Changes]

    K --> L[Run Project Checks]
    L --> M[Capture Original Evidence]

    M --> N[Independent Verification]

    N --> O{Requirements and Quality Satisfied?}

    O -->|No| P[Request Authorized Rework]
    P --> I

    O -->|Yes| Q[Reconcile Living Knowledge]
    Q --> R[Review Delivery Readiness]
    R --> S[Human Acceptance]
```

Each applicable skill transition remains explicitly selected by the user. The diagram represents the logical lifecycle, not autonomous execution.

---

## 10. My recommendation for our documentation architecture

I recommend establishing three distinct documentation levels.

### Level 1 — Product architecture overview

**This guide:**

```text
docs/guides/architecture-overview.md
```

Audience: Everyone.

This should contain:

- Product philosophy.
- The layered architecture diagram.
- Explanation of every layer.
- The five product pillars.
- Responsibility boundaries.
- A complete example workflow.
- Why DevFlow is repository-native.
- Why DevFlow is language-agnostic.
- Why integrations are optional.
- What DevFlow intentionally does not do.

This should be understandable in approximately five to ten minutes.

### Level 2 — Architecture specification

**Existing document:**

```text
docs/specs/architecture.md
```

Audience: Architects and contributors.

This should contain:

- Logical architecture.
- Component architecture.
- Dependency boundaries.
- Host integration.
- Trust boundaries.
- Ownership.
- Architectural decisions.
- Architectural constraints.
- Failure and recovery boundaries.
- Compatibility.

It should reference the overview and contain more detailed component diagrams.

### Level 3 — System design specification

**Existing document:**

```text
docs/specs/system-design.md
```

Audience: Engineers implementing and maintaining DevFlow.

This should contain:

- Runtime module design.
- State transition diagrams.
- Task dependency model.
- Context assembly sequence.
- Evidence collection.
- Authorization validation.
- Freshness algorithms.
- Concurrency handling.
- Failure recovery.
- Specification reconciliation.
- Installation and upgrade behavior.

#### Recommended documentation structure

```text
README.md
│
├── QUICKSTART.md
│
└── docs/
    │
    ├── README.md
    │
    ├── guides/
    │   ├── architecture-overview.md       NEW
    │   ├── installation-and-setup.md
    │   ├── adaptive-work.md
    │   ├── workflows.md
    │   ├── context-and-memory.md
    │   ├── living-knowledge.md
    │   └── live-pilot-evaluation.md
    │
    ├── specs/
    │   ├── product-and-requirements.md
    │   ├── architecture.md
    │   ├── system-design.md
    │   ├── reference-evaluation.md
    │   └── requirements-traceability.json
    │
    └── reference/
        ├── cli-and-api.md
        ├── artifacts.md
        └── repository-layout.md
```

I would also include a simplified version of the architecture diagram directly in `README.md`, immediately after the product introduction.

The diagram should be maintained using Markdown-compatible Mermaid where practical, without requiring an external diagramming service or generated binary assets.

---

## 11. Our five official product pillars

I recommend making these five pillars consistent throughout our README, product specification, architecture specification and marketing material.

| Pillar | Core question | Objective |
|---|---|---|
| **Living Knowledge** | What do we know? | Keep project knowledge accurate and current |
| **Adaptive Workflow** | What engineering process is appropriate? | Apply the smallest sufficient engineering process |
| **Context Engineering** | What information do we need now? | Supply relevant, complete and efficient context |
| **Reliable Execution** | How do we complete and resume work safely? | Maintain consistent, recoverable engineering state |
| **Engineering Assurance** | How do we know the result is correct? | Establish correctness through traceable evidence |

Together, these define the product far better than simply describing DevFlow as a collection of AI skills.

---

### My final recommendation

Our architecture should communicate one central idea:

> **CoreBase DevFlow connects human intent, AI-assisted engineering, repository knowledge, and verified delivery through a lightweight, repository-native engineering harness.**

And I would use this shorter statement prominently in the README:

> **The AI provides intelligence. DevFlow provides engineering discipline. The repository preserves knowledge. Evidence establishes confidence. Humans retain authority.**

That is the architectural identity I would maintain as the product evolves.
