# CoreBase DevFlow — Current architecture

**Status:** CURRENT.

## Components and trust boundaries
1. **Host (external):** model, context budget, filesystem tools, shell permissions, chat state, optional MCP integration. It does not inherit permission from a skill.
2. **Skill catalog:** 16 explicitly user-invoked `skills/devflow-*/SKILL.md` instructions and stage-specific `references/` and `templates/`. Each skill has `references/contract.json` (inputs, progressive context, stage-owned outputs and manual next-step suggestions), reads project sources selectively and writes only its owned work product.
3. **Shared contracts:** `shared/` defines naming, source lineage, input/context rules, source authority vs instruction trust, review states, acceptance evidence and resumption-ready handoffs. Rules are advisory until verified through project tooling and authorized review.
4. **Installer:** `install.sh` delegates to `tools/install_skills.py`; creates package-owned host files plus non-overwriting project scaffolds. The `.corebase-devflow/manifest.json` manifest tracks *installed kit assets only*.
5. **Validation runtime:** `runtime/devflow_runtime/validators/contracts.py` checks distributed files; `runtime/devflow_runtime/validators/artifacts.py` checks metadata and references in generated artifacts when invoked. Neither executes application tests nor grants approval.
6. **Optional providers:** `runtime/devflow_runtime/providers.py` works from an explicit local registry; `corebase-devflow providers` is a compatibility entry point. Provider availability and permission are separate from correctness and trust.
7. **Adopter repository:** canonical `docs/`, `artifacts/`, source tree, test suite, Git and CI are project-owned. Canonical work records and task YAML reside in the project. The runtime resolves work-item identity consistently across context handoff, task state and artifact validation.
8. **Deterministic utilities:** `runtime/devflow_runtime/tasks/` owns canonical YAML task state. `runtime/devflow_runtime/context/` assembles bounded current-skill context and checks source freshness. Derived receipts contribute provenance after input selection. The external host controls prompt composition and model execution. Separate impact, quality and assurance modules inspect declared relationships and observed evidence. The [runtime reference](../reference/runtime-interface.md) defines module ownership and public interfaces; these utilities never invoke skills or grant human approval.

The project documentation/template kit connects these components. Eleven source templates under `workspace-assets/project-foundation/` provide stable project foundations. The fixed mapping in `runtime/devflow_runtime/common.py` aligns installer output, template validation and lifecycle diagnostics. Project-owned indexes route applicable knowledge to the Context Harness without making every document mandatory. No document database, extra task ledger or persistent context store is introduced.

## Ownership model
| Asset | Owner | On install | On uninstall |
|---|---|---|---|
| `<host>/skills/`, `.corebase-devflow/` | Package | Managed with SHA-256 manifest | Remove only unchanged owned files; conflicts block |
| `.corebase-devflow/manifest.json` | Package | Generated | Removed only when the last managed host is uninstalled |
| `docs/`, `artifacts/`, `AGENTS.md` | Project | Create missing scaffolds only | Preserved |
| Source code/tests and CI | Project | Not touched | Not touched |

## Data and sequence
User explicitly invokes one selected skill → host reads that skill's contract and required project sources, expanding on demand → skill produces or updates its owned project artifact within authorized scope → host runs permitted checks → reviewer evaluates actual evidence → user separately invokes any subsequent skill. Skills never invoke or chain other skills automatically. Separately, explicitly authorized task and quality commands *do* persist bounded lifecycle/evidence updates in canonical project-owned YAML; this is not autonomous stage orchestration.

## Failure cases and recovery
- Missing, stale or conflicting required/conditional source: record authority and revision uncertainty; mark UNKNOWN or BLOCKED, never fabricate completion.
- Untrusted or contradictory sources: prefer user-approved canonical project documents, flag conflicts and ask for resolution when material.
- Upstream change: follow [`change-impact-rules`](../../shared/change-impact-rules.md); evidence remains historical but is not current until revalidated.
- Installer conflicts: abort before writes; preserve modified or unowned files; reject symlink escape and unsafe host path components.
- Host unavailable: documentation can be prepared, but execution/verification must remain NOT_RUN.

## Diagrams
See the rendered architecture diagrams under `docs/visualization/` (`02-product-architecture.png`, `16-host-integration-and-trust-boundaries.png`, `18-skills-first-system-architecture.png`, `CoreBase DevFlow Architecture.png`) and [technical design](../design/skill-system-design.md).

## Enforcement and execution boundaries

| Capability | Owner | Actually enforced by kit | Outside kit authority |
|---|---|---|---|
| Skill selection and next-stage handoff | User plus coding host | Skill contracts and diagnostics can detect inconsistent declarations | Host must load skill; user must explicitly invoke each stage |
| Model inference, filesystem and shell permissions | Coding host | No permission enforcement by skill text | Host/user security boundary |
| Managed installer files | Installer | Safe-path checks, manifest digests, conflict handling | Cannot govern arbitrary project-owned code |
| Task state and evidence freshness | `runtime/devflow_runtime/tasks/` | Schema, transition, revision and evidence constraints on utility writes | Does not prove observed behavior or reviewer identity |
| Context selection | `runtime/devflow_runtime/context/` | Bounded read-only inspection and declared freshness | Relevance and semantic sufficiency require judgment |
| Impact analysis | `runtime/impact.py` | Read-only declared graph traversal | Undeclared dependencies may be missed |
| Quality and provider commands | `runtime/quality.py`, `runtime/devflow_runtime/providers.py` | Explicit opt-in/trust, supported schema and evidence checks | Host execution approval and external tool correctness |
| Architecture acceptance and release | Humans and project CI | Reports findings and can reject unsupported state claims | No human approval or release authorization |

**State distinction:** project document review labels, canonical task execution states, check outcomes, independent verification and human approval are distinct. No one dimension implies another. The operative contracts remain [engineering integrity](../../shared/engineering-integrity.md), [task workflow](../../shared/task-workflow.md), and [quality gates](../../shared/quality-gates.md).

## Evolution of the four logical capabilities

Engineering workflow guidance recommends adaptive manual routes; the context harness composes selected reuse and scoped retrieval; the knowledge system supports proposal-to-current-baseline reconciliation in existing documents; the assurance runtime checks declared artifacts, impact and evidence without granting approval. These are logical responsibilities within the same package, not independently deployed services. Host adapters remain installation mappings, not provider prompt APIs. See [component architecture](component-architecture.md) and [workflow design](../design/workflow-design.md).
