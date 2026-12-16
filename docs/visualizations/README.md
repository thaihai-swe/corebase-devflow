# CoreBase DevFlow visualization index

Visualizations in this directory are organized into seven topic folders (`01-product` through `07-quality-and-governance`) and numbered sequentially `01` through `33`. These diagrams are explanatory references only; skill contracts (`skills/*/references/contract.json`), procedures, and `shared/policies/` remain authoritative.

Documentation reading order is not a skill execution sequence.

### 01-product

- [01 Product Overview](01-product/01-product-overview.png) — Repository-native specification-driven engineering: humans choose the work and the host runs each skill. [Source](../specs/product-and-requirements.md).
- [02 Product Positioning](01-product/02-product-positioning.png) — Living knowledge, adaptive workflow, context engineering, reliable execution and engineering assurance. [Source](../specs/product-and-requirements.md).
- [03 Full SDLC Harness](01-product/03-full-sdlc-harness.png) — From intent through verification to separate pre-release decisions and post-release observations. [Source](../specs/product-and-requirements.md).

### 02-architecture

- [04 Harness Architecture](02-architecture/04-harness-architecture.png) — The host controls model access; local checks examine repository records without granting approval. [Source](../specs/architecture.md).
- [05 Host Trust Boundaries](02-architecture/05-host-trust-boundaries.png) — Host-controlled model, tool access, and permissions. [Source](../specs/system-design.md).
- [06 Installation and Ownership](02-architecture/06-installation-and-ownership.png) — Installer modes and managed vs. adopter-owned assets. [Source](../guides/installation-and-setup.md).
- [07 Project Structure](02-architecture/07-project-structure.png) — Installed adopter workspace structure. [Source](../reference/artifacts.md).
- [08 Kit Source Structure](02-architecture/08-kit-source-structure.png) — Source kit repository layout. [Source](../reference/repository-layout.md).

### 03-skills

- [09 Skill Catalog](03-skills/09-skill-catalog.png) — Canonical 16 `devflow-*` skills. [Source](../reference/skills.md).
- [10 Skill Artifact Mapping](03-skills/10-skill-artifact-mapping.png) — Skill-to-artifact ownership mapping. [Source](../reference/artifacts.md).
- [11 Internal Runtime Capability Map](03-skills/11-internal-runtime-capability-map.png) — Inventory and route a change, check its specification, review task overlap and inspect release evidence. [Source](../reference/cli-and-api.md).
- [12 Skill Input-Output Contracts](03-skills/12-skill-input-output-contracts.png) — Contract-defined inputs and owned outputs per skill. [Source](../reference/skills.md).
- [13 Manual Invocation and Handoff](03-skills/13-manual-invocation-and-handoff.png) — Explicit manual invocation and portable handoffs. [Source](../reference/skills.md).
- [14 Harness Execution Sequence](03-skills/14-harness-execution-sequence.png) — Execution flow within a single skill invocation. [Source](../specs/system-design.md).

### 04-workflows

- [15 SDLC Reference](04-workflows/15-sdlc-reference.png) — Optional stages and risk-based entry paths. [Source](../guides/workflows.md).
- [16 Risk-Based Engineering Workflow](04-workflows/16-risk-based-engineering-workflow.png) — Choose depth from scope and risk. Unknown causes call for investigation first. [Source](../reference/skills.md).
- [17 Bug Investigation and Root-Cause Analysis](04-workflows/17-bug-investigation-and-root-cause-analysis.png) — Hypothesis-driven reproduction and root-cause workflow. [Source](../guides/workflows.md).
- [18 Skill Selection Decision Tree](04-workflows/18-skill-selection-decision-tree.png) — The advisor suggests a first skill from declared intent. It does not inspect the repository. [Source](../guides/workflows.md).
- [19 Optional Milestone Workflow](04-workflows/19-optional-milestone-workflow.png) — Independent work paths with optional milestone coordination. [Source](../guides/workflows.md).
- [20 End-to-End Engineering Example](04-workflows/20-end-to-end-engineering-example.png) — Example feature lifecycle (not mandatory orchestration). [Source](../guides/workflows.md).

### 05-context-and-knowledge

- [21 Context Engineering Pipeline](05-context-and-knowledge/21-context-engineering-pipeline.png) — Eight-phase bounded context retrieval pipeline. [Source](../guides/context-and-memory.md).
- [22 Progressive Context Disclosure](05-context-and-knowledge/22-progressive-context-disclosure.png) — Level 1–3 bounded retrieval and slim transport. [Source](../guides/context-and-memory.md).
- [23 Context Source Selection](05-context-and-knowledge/23-context-source-selection.png) — Priority selection for required and conditional inputs. [Source](../guides/context-and-memory.md).
- [24 Source of Truth and Authority](05-context-and-knowledge/24-source-of-truth-and-authority.png) — Instruction trust vs. engineering truth axes. [Source](../../shared/policies/core-protocol.md).
- [25 Knowledge Memory Lifecycle](05-context-and-knowledge/25-knowledge-memory-lifecycle.png) — Connect a correction to its source, review prevention with the owner and check for recurrence. [Source](../guides/context-and-memory.md).

### 06-artifacts-and-traceability

- [26 Artifact Ownership](06-artifacts-and-traceability/26-artifact-ownership.png) — Separation of project ownership, task plan, execution, and verification fields. [Source](../reference/artifacts.md).
- [27 Task Dependencies and Execution Authorization](06-artifacts-and-traceability/27-task-dependencies-and-execution-authorization.png) — Check dependencies and shared write targets. Eligibility does not reserve a file or authorize work. [Source](../reference/artifacts.md).
- [28 Requirements Verification Traceability](06-artifacts-and-traceability/28-requirements-verification-traceability.png) — Trace source to criterion, quality target or contract, planned test, task and evidence. [Source](../reference/artifacts.md).
- [29 Change Impact Analysis](06-artifacts-and-traceability/29-change-impact-analysis.png) — `impact analyze`, `task refresh`, and authorized changes. [Source](../reference/skills.md).

### 07-quality-and-governance

- [30 Evidence and Quality Gates](07-quality-and-governance/30-evidence-and-quality-gates.png) — Assess specification quality independently of implementation results. [Source](../guides/workflows.md).
- [31 Kit Testing and Evaluation](07-quality-and-governance/31-kit-testing-and-evaluation.png) — Separate offline fixture results from matched live studies and independent review. [Source](../specs/system-design.md).
- [32 Lifecycle and Approval States](07-quality-and-governance/32-lifecycle-and-approval-states.png) — Separate document, task, check, verification, and approval state machines. [Source](../guides/workflows.md).
- [33 Release Readiness](07-quality-and-governance/33-release-readiness.png) — Review rollback and monitoring before deployment, then inspect actual observations afterward. [Source](../reference/artifacts.md).
