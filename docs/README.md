# CoreBase DevFlow — Documentation

**Repository-Native Specification-Driven Engineering Harness**

## Choose a path

- **First visit:** [Introduction](guides/introduction.md) → [Quickstart](../QUICKSTART.md) → [First workflow](guides/first-workflow.md).
- **Set up a host:** [Compatibility](guides/hosts/README.md) → [Installation](guides/installation-and-setup.md) → [Troubleshooting](guides/troubleshooting.md).
- **Daily work:** [Write a request](guides/writing-effective-inputs.md) → [Choose depth](guides/adaptive-work.md) → [Workflow playbook](guides/workflows.md).
- **Maintain or evaluate:** [Product principles](specs/product-and-requirements.md#purpose) → [Architecture](guides/architecture-overview.md) → [Pilot guide](guides/live-pilot-evaluation.md).

Kit documentation is not installed into adopter projects.

## Learn the method

[Engineering cookbook: 13 scenarios](examples/README.md)


[Specification-driven development](guides/specification-driven-development.md) · [Reliable execution](guides/reliable-execution.md) · [Session recovery](guides/session-management.md) · [Engineering assurance](guides/engineering-assurance.md) · [Team adoption](guides/team-adoption.md)

## Start here

| Audience | Entry point |
|---|---|
| Specification-driven development and comparative evaluation | [What makes DevFlow different?](guides/what-makes-devflow-different.md) |
| Hands-on training | [Workshop: prevent a duplicate refund](guides/workshop.md) |
| Choosing depth or resuming work | [Adaptive work](guides/adaptive-work.md) |
| How the host, skills and runtime work together | [Architecture overview](guides/architecture-overview.md) |
| Pilot scenarios and source comparisons | [Reference evaluation](specs/reference-evaluation.md) |
| New team member (skill-first 16-skill walkthrough) | [Onboarding guide](guides/onboarding.md) |
| 1-page printable reference card (skills, CLI, states) | [Cheat sheet](guides/cheat-sheet.md) |
| 5-minute install & first skill | [Quickstart](../QUICKSTART.md) |
| Host setup, configuration, native tools & troubleshooting | [Installation & setup](guides/installation-and-setup.md) |
| Daily workflows (feature, bug fix, greenfield, brownfield, milestone, recovery) | [Workflow playbook](guides/workflows.md) |
| Practical CLI recipes & examples | [CLI cookbook](guides/cli-cookbook.md) |
| Context retrieval, handoffs & knowledge freshness | [Context & memory](guides/context-and-memory.md) |
| Authors and reviewers maintaining source-backed rules | [Living knowledge](guides/living-knowledge.md) |
| Running live pilot evaluations | [Live pilot evaluation](guides/live-pilot-evaluation.md) |

## Reference

[Evaluation methodology and benchmark catalog](evaluation/README.md)


- [Profiles](reference/workflow-profiles.md) · [Diagnostics and lifecycle](reference/diagnostics.md) · [Configuration](guides/installation-and-setup.md#configuration-and-ownership) · [Glossary](reference/repository-layout.md#glossary)
- [Contributor engineering and release](engineering/README.md)


- [Skills catalog](reference/skills.md) — all 16 `devflow-*` skills, inputs, outputs, and tool profiles.
- [CLI & Python API](reference/cli-and-api.md) — `corebase-devflow` command groups, flags, and exit codes.
- [Artifacts & adopter layout](reference/artifacts.md) — artifact ownership, schemas, and target project structure.
- [Kit repository layout & glossary](reference/repository-layout.md) — kit source map and shared terminology.

## Maintainer specifications

Use the [maintainer guide](specs/README.md) to work on the kit itself:

- [Product & requirements specification](specs/product-and-requirements.md) and [traceability matrix](specs/requirements-traceability.json)
- [Architecture specification](specs/architecture.md)
- [System design specification](specs/system-design.md)

## Authority map and reconciliation rules

The hierarchy below defines *scope and responsibility*, not automatic approval precedence. See [artifact-contracts.md](../shared/policies/artifact-contracts.md#source-of-truth-precedence-and-conflict-handling).

| Question | Canonical owner | Explanation / navigation |
|---|---|---|
| Which foundation file is installed, where, and by whom maintained? | `runtime/devflow_runtime/common.py` → `PROJECT_DOCUMENTS` | [System design](specs/system-design.md), [Artifacts & adopter layout](reference/artifacts.md) |
| What may a selected skill consume and produce? | That skill's `references/contract.json` and `procedure.md` | [System design](specs/system-design.md), [Skills catalog](reference/skills.md) |
| Which cross-skill integrity and handoff policies apply? | `shared/policies/` and `shared/schemas/` | [Workflow playbook](guides/workflows.md) |
| Who owns current project facts, acceptance and decisions? | Applicable current project-owned `docs/` and `artifacts/` records, with authorized review | [Artifacts & adopter layout](reference/artifacts.md) |
| What actually passed verification or a runtime gate? | Executed evidence, canonical task state and runtime evaluation | [System design](specs/system-design.md) |
| What is only initial guidance or a sample? | `workspace-assets/` and skill templates | [System design](specs/system-design.md) |

**If two authorities conflict:** record the exact source/revision and owning workflow; treat the question as unresolved instead of silently copying a template or declaring approval.

## Document ownership & boundaries

- Runtime skill instructions live in [`../skills/`](../skills/); shared operational policies live in [`../shared/policies/`](../shared/policies/) and machine-readable schemas in [`../shared/schemas/`](../shared/schemas/). Do not re-declare their procedures inside `docs/`.
- Starter files copied to adopter projects live in [`../workspace-assets/`](../workspace-assets/). Those are **not** maintainer specifications.
- Claims use **implemented**, **documented**, or **not verified** precisely. Package checks do not prove AI behavior, host invocation, or human approval. See [architecture.md](specs/architecture.md), [system-design.md](specs/system-design.md), and [live-pilot-evaluation.md](guides/live-pilot-evaluation.md).

## Visualizations

Structured architecture, workflow, context, and governance diagrams live under [`visualizations/`](visualizations/README.md) (`01-product` through `07-quality-and-governance`). These explanatory diagrams do not override contracts in `skills/` and `shared/`, or constitute evidence that a workflow was executed.

## External methodology references

CoreBase DevFlow adapts selected engineering intelligence practices (anti-rationalization cues, source-driven grounding, test adequacy, and risk-based challenge) into its own architecture with zero runtime dependency on external repositories:

- [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) (reference commit `e997ac5b9a74eab332d5e9793bb38a38c8cfdd74`, MIT License, Copyright (c) 2025 Addy Osmani).
