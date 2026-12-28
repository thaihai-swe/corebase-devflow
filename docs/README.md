# CoreBase DevFlow — Documentation

**Repository-Native AI Engineering Harness**

## Start here

[Quickstart](../QUICKSTART.md) — install once, then select one skill. For a disposable exercise, [specify your first change](guides/first-workflow.md).

| Goal | Guide |
|---|---|
| Understand the product | [Introduction](guides/introduction.md) · [Architecture](guides/architecture-overview.md) · [Full architecture, design and workflow](guides/full-architecture.md) |
| Set up a host | [Compatibility](guides/hosts/README.md) · [Installation](guides/installation-and-setup.md) · [Troubleshooting](guides/troubleshooting.md) |
| Adopt DevFlow without replacing existing conventions | [Inspect an existing repository](guides/onboarding.md#start-with-an-existing-repository) · [Living knowledge](guides/living-knowledge.md) · [Context](guides/context-and-memory.md) |
| Resolve ambiguity or assess a design without edits | [Review-only prompts](guides/writing-effective-inputs.md#ask-for-a-review-before-writing) |
| Find blocked work or resume after an interruption | [Workspace health](guides/session-management.md#check-workspace-health) · [Session handoff](guides/session-management.md) |
| Define a change | [Write a request](guides/writing-effective-inputs.md) · [Specification](guides/specification-driven-development.md) · [Decide what applies](guides/adaptive-work.md) |
| Implement and check | [Execution](guides/reliable-execution.md) · [Verification](guides/engineering-assurance.md) · [Recovery](guides/session-management.md) |
| Find an example | [Engineering cookbook](examples/README.md) · [Playbook](guides/workflows.md) · [Workshop](guides/workshop.md) |
| Introduce DevFlow to a team | [Onboarding](guides/onboarding.md) · [Build an AI software factory](guides/team-adoption.md) · [Governed factory design](guides/governed-factory.md) · [Factory operations](guides/factory-operations.md) |
| Evaluate results | [Comparison](guides/what-makes-devflow-different.md) · [Pilot scenarios](specs/reference-evaluation.md) · [Live pilot](guides/live-pilot-evaluation.md) |

Kit documentation is not installed into adopter projects.

## Reference

[Evaluation methodology and benchmark catalog](evaluation/README.md)


- [Routing](reference/workflow-routing.md) · [Diagnostics and lifecycle](reference/diagnostics.md) · [Configuration](guides/installation-and-setup.md#configuration-and-ownership) · [Glossary](reference/repository-layout.md#glossary)
- [Contributor engineering and release](engineering/README.md)


- [Skills catalog](reference/skills.md) — all 16 `devflow-*` skills, inputs, outputs, and tool profiles.
- [CLI & Python API](reference/cli-and-api.md) — `corebase-devflow` command groups, flags, and exit codes.
- [Skill update matrix](reference/skill-update-matrix.md) — find the responsible writer for a file.
- [Engineering traceability](specs/engineering-traceability.md) — generate an offline HTML view and understand coverage limits.
- [Skill reading matrix](../shared/policies/skill-document-matrix.md) — choose relevant sources for one skill.
- [Target project structure](reference/target-project-structure.md) — installed files, earlier paths and on-demand documents.
- [Artifact catalog](reference/artifacts.md) — artifact ownership and schemas.
- [Kit repository layout & glossary](reference/repository-layout.md) — kit source map and shared terminology.

## Maintainer specifications

Use the [maintainer guide](specs/README.md) to work on the kit itself:

- [Product & requirements specification](specs/product-and-requirements.md) and [traceability matrix](specs/requirements-traceability.json)
- [Architecture specification](specs/architecture.md)
- [System design specification](specs/system-design.md)

## Authority map and reconciliation rules

Keep universal guidance in `AGENTS.md`. Link to the rule owner rather than redefining policy in examples; keep safety checks visible at the point of action.

The hierarchy below defines *scope and responsibility*, not automatic approval precedence. See [artifact-contracts.md](../shared/policies/artifact-contracts.md#source-of-truth-precedence-and-conflict-handling).

| Question | Canonical owner | Explanation / navigation |
|---|---|---|
| Which foundation file is installed, where, and by whom maintained? | `runtime/devflow_runtime/common.py` → `PROJECT_DOCUMENTS` | [System design](specs/system-design.md), [Target project structure](reference/target-project-structure.md) |
| What may a selected skill consume and produce? | That skill's `references/contract.json` and `procedure.md` | [System design](specs/system-design.md), [Skills catalog](reference/skills.md) |
| Which cross-skill integrity and handoff policies apply? | `shared/policies/` and `shared/schemas/` | [Workflow playbook](guides/workflows.md) |
| Who owns current project facts, acceptance and decisions? | Applicable current project-owned `docs/` and `artifacts/` records, with authorized review | [Target project structure](reference/target-project-structure.md) |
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
