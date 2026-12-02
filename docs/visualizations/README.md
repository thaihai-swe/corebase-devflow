# CoreBase DevFlow visualization index

This directory reorganizes the 29 existing PNGs into 22 primary references and seven archived alternatives. The proposed 23rd primary visualization, release readiness, has no dedicated original and is listed as pending. Original PNG bytes are preserved; the notes below are revision requirements, not claims that the pixels have been corrected.

Documentation reading order is not a skill execution sequence. Skill contracts and shared policies remain authoritative.

## Primary visualizations

### 01-product

- [Product Overview](01-product/01-product-overview.png) — Simplify introduction; distinguish harness from autonomous orchestration. [Source](../specs/product-and-requirements.md).
- [Product Positioning](01-product/02-product-positioning.png) — Preserve positioning; distinguish documented capabilities from verified outcomes. [Source](../specs/product-and-requirements.md).
- [Engineering Benefits](01-product/03-engineering-benefits.png) — Describe intended benefits, not guaranteed improvements. [Source](../specs/product-and-requirements.md).
### 02-architecture

- [Harness Architecture](02-architecture/04-harness-architecture.png) — Distinguish host execution from internal runtime responsibilities. [Source](../specs/architecture.md).
- [Host Trust Boundaries](02-architecture/05-host-trust-boundaries.png) — Host controls model, tool access and permissions. [Source](../specs/system-design.md).
- [Installation And Ownership](02-architecture/06-installation-and-ownership.png) — Reconcile installer modes and managed versus adopter-owned assets. [Source](../guides/installation-and-setup.md).
### 03-skills

- [Skill Catalog](03-skills/07-skill-catalog.png) — Use exact 16 skill names; seven proposed editorial domains are not a runtime taxonomy. [Source](../reference/skills.md).
- [Skill Input Output Contracts](03-skills/08-skill-input-output-contracts.png) — Use each selected skill contract and owned outputs. [Source](../reference/skills.md).
- [Manual Invocation And Handoff](03-skills/09-manual-invocation-and-handoff.png) — Every skill requires separate explicit invocation. [Source](../reference/skills.md).
- [Harness Execution Sequence](03-skills/10-harness-execution-sequence.png) — Show execution within one invocation, not an automatic chain. [Source](../specs/system-design.md).
### 04-workflows

- [Sdlc Reference](04-workflows/11-sdlc-reference.png) — Show optional stages and risk-based entry paths. [Source](../guides/workflows.md).
- [Risk Based Engineering Workflow](04-workflows/12-risk-based-engineering-workflow.png) — Distinguish quick, debug, standard and high-risk routes. [Source](../reference/skills.md).
- [Optional Milestone Workflow](04-workflows/13-optional-milestone-workflow.png) — Independent work paths; milestone optional. [Source](../guides/workflows.md).
- [End To End Engineering Example](04-workflows/14-end-to-end-engineering-example.png) — Label the sequence as an example, not mandatory orchestration. [Source](../guides/workflows.md).
### 05-context-and-knowledge

- [Context Engineering Pipeline](05-context-and-knowledge/15-context-engineering-pipeline.png) — Verify phase and CLI terminology against current runtime. [Source](../guides/context-and-memory.md).
- [Context Source Selection](05-context-and-knowledge/16-context-source-selection.png) — Required and applicable conditional context must not be silently omitted. [Source](../guides/context-and-memory.md).
- [Knowledge Memory Lifecycle](05-context-and-knowledge/17-knowledge-memory-lifecycle.png) — Preserve provenance, freshness and supersession. [Source](../guides/context-and-memory.md).
### 06-artifacts-and-traceability

- [Artifact Ownership](06-artifacts-and-traceability/18-artifact-ownership.png) — Separate project ownership, task plan, execution and verification fields. [Source](../reference/artifacts.md).
- [Requirements Verification Traceability](06-artifacts-and-traceability/19-requirements-verification-traceability.png) — Separate planned checks from executed evidence and coverage gaps. [Source](../reference/artifacts.md).
- [Change Impact Analysis](06-artifacts-and-traceability/20-change-impact-analysis.png) — Distinguish impact analyze from task refresh and authorized changes. [Source](../reference/skills.md).
### 07-quality-and-governance

- [Evidence And Quality Gates](07-quality-and-governance/21-evidence-and-quality-gates.png) — Distinguish verification, structural checks and human approval. [Source](../guides/workflows.md).
- [Lifecycle And Approval States](07-quality-and-governance/22-lifecycle-and-approval-states.png) — Reconcile state families and approval transitions. [Source](../guides/workflows.md).

- **23 Release readiness (pending):** No dedicated original. [Source](../reference/artifacts.md).

## Archived alternatives

- Skills that deserve the most investment.png — Noncanonical investment ranking.
- CoreBase DevFlow SDLC Infographic.png — Overlaps SDLC reference.
- CoreBase DevFlow Engineering Harness Infographic.png — Overlaps architecture and product overview.
- Skill invocation and handoff.png — Duplicate invocation topic.
- CoreBase DevFlow_ Full SDLC Harness.png — Alternate product cover.
- CoreBase DevFlow Workflow Overview.png — Overlaps workflow and invocation.
- Context Engineering & Assurance Workflow.png — Overlaps context pipeline.

## Integration

Replace the existing `docs/visualizations/` directory with this directory after backing it up. Update the parent `docs/README.md` diagram paragraph and any old image links; this archive intentionally contains only `docs/visualizations/`. See `manifest.json` for exact old-to-new paths and checksums.
