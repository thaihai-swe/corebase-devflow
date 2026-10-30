# Skill-system design

**Authority:** architecture-independent specification for skill packaging and behavior. The actual instructions are canonical in [`skills/`](../../skills/).

## Package contract

Each of sixteen folders has exactly one manually invoked `SKILL.md` with matching frontmatter `name`, `references/procedure.md`, `references/quality-checklist.md`, one `templates/*.md` and `references/contract.json` validated against [`shared/skill-contract.schema.json`](../../shared/skill-contract.schema.json). The entry file is intentionally concise: **when to use, not to use, responsibility, entry/context, execution, deliverable/review and manual handoff**. Stage-specific decisions belong in `references/procedure.md` and their acceptance criteria in `references/quality-checklist.md`, not in repeated entry-file boilerplate. The optional context `source_roles` and `assurance` fields make context selection and checks inspectable without an autonomous skill runner. A manually invoked skill may call installed `.corebase-devflow/bin/corebase-devflow context` for bounded `plan`, `inspect`, `symbol`, `assure`, `resume`, `handoff`, or `metrics` operations, and `.corebase-devflow/bin/corebase-devflow validate artifacts` for structural validation. No Python helper selects a skill, executes another skill, or grants an approval. The supported contract fields are `schema_version`, `skill`, `invocation`, `inputs`, `context`, `outputs`, `handoff` and `checks`. The Python stdlib checker implements a documented subset of JSON Schema, not complete JSON Schema draft 2020-12 validation.

Inputs are classified as `required`, `conditional` (human-readable applicability condition) or `optional`; an applicable conditional input must be resolved or blocked. The stage owns each declared output (`owner` equals the skill ID), while `default_path` is advisory when the adopter already has canonical locations. Each context profile declares `bootstrap`, `required`, `on_demand`, `expand_when` and `stop_when`, with required context aligned to contract inputs. `handoff.suggested_next` references known skills but may never auto-invoke one. Contract `checks` require provenance, explicit completion criteria and no invented approval. These are structural constraints; free-text applicability and actual model compliance cannot be inferred by the validator.

Each output template includes the headings and traceability evidence required by its own procedure; the static suite `tools/skill_quality_selftest.py` checks this 16-way alignment and mutation-detects invalid contracts. The scenario catalog `tools/skill_scenarios.json` defines positive, missing-input, conflict, wrong-owner and unverified-evidence cases for each skill, but **does not execute the model or prove behavioral reliability**.

Skill contracts can list applicable conventions, bounded-domain vocabulary and code exemplars as on-demand inputs; the selected skill loads them only when the user-invoked task and verified project stack warrant them. An unrelated index entry never forces context loading.

## Execution sequence

1. The user explicitly selects and invokes one skill; read its entry file and structured contract.
2. Inspect mandatory and applicable conditional sources before on-demand enrichment; record missing, stale or contradictory inputs and working-tree uncertainty.
3. Use `references/procedure.md` to complete only the selected skill's responsibility.
4. Write the owned artifact using the skill's template, preserving established project conventions and IDs.
5. Apply the stage checklist; report blockers and actual evidence status.
6. Handoff work ID, source revision, consumed and produced references, status, blockers and suggested **next manual** stage. Do not auto-invoke it.

## Skill responsibility partitions

| Skills | Outputs |
|---|---|
| `product-init`, `product-discover`, `product-define` | Foundation, observed baseline and product requirements |
| `architecture-design`, `architecture-decision` | System architecture and scoped architecture decisions |
| `planning-roadmap`, `planning-milestone` | Roadmap, milestone scope/dependencies |
| `engineering-specify`, `engineering-design`, `engineering-tests` | Feature spec, design, positive/negative test scenarios |
| `development-tasks`, `development-implement` | Implementation tasks and code/evidence record |
| `quality-verify`, `quality-release` | Evidence review and release-readiness recommendation |
| `system-knowledge`, `system-maintain` | Source-linked project memory; separately, DevFlow kit diagnostics |

The `devflow-system-maintain` skill owns **kit maintenance**, not unrequested edits to an adopter's app. There is no automatic invocation router. User/host must select and approve each step. See [skill catalog](../06-user-guide/skill-catalog.md).

Skill outcomes may be checked using deterministic output fixtures (`assurance evaluate`) and separately with supervised model-behavior evaluations. A deterministic PASS means only that supplied checks succeeded; it cannot establish engineering correctness. Keep feedback in the current work record and let `devflow-system-maintain` propose changes upon manual invocation.
