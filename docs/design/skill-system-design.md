# Skill-system design

**Authority:** architecture-independent specification for skill packaging and behavior. The actual instructions are canonical in [`skills/`](../../skills/).

## Package contract

Each of sixteen folders has exactly one manually invoked `SKILL.md` with matching frontmatter `name`, `references/procedure.md`, `references/quality-checklist.md`, stage-specific templates (`.md`, `.yaml` or `.json`) and `references/contract.json` validated against [`shared/skill-contract.schema.json`](../../shared/skill-contract.schema.json). The entry file is intentionally concise: **when to use, not to use, responsibility, entry/context, execution, deliverable/review and manual handoff**. Stage-specific decisions belong in `references/procedure.md` and their acceptance criteria in `references/quality-checklist.md`, not in repeated entry-file boilerplate. The optional context `source_roles` and `assurance` fields make context selection and checks inspectable without an autonomous skill runner. A manually invoked skill may call installed `.corebase-devflow/bin/corebase-devflow context` for bounded `plan`, `inspect`, `symbol`, `assure`, `resume`, `handoff`, or `metrics` operations, and `.corebase-devflow/bin/corebase-devflow validate artifacts` for structural validation. The task command validates field ownership and lifecycle updates against recorded authorization; it does not establish reviewer identity. No Python helper selects a skill, executes another skill, or grants an approval. The supported contract fields are `schema_version`, `skill`, `invocation`, `inputs`, `context`, `outputs`, `handoff` and `checks`. The Python stdlib checker implements a documented subset of JSON Schema, not complete JSON Schema draft 2020-12 validation.

Inputs are classified as `required`, `conditional` (human-readable applicability condition) or `optional`; an applicable conditional input must be resolved or blocked. The stage owns each declared output (`owner` equals the skill ID), while `default_path` is advisory when the adopter already has canonical locations. Each context profile declares `bootstrap`, `required`, `on_demand`, `expand_when` and `stop_when`, with required context aligned to contract inputs. `handoff.suggested_next` references known skills but may never auto-invoke one. Contract `checks` require provenance, explicit completion criteria and no invented approval. These are structural constraints; free-text applicability and actual model compliance cannot be inferred by the validator.

Each output template includes stage-specific headings and traceability fields required by its procedure. Record common identity, source, status and evidence fields once; portable handoffs reference those fields and supply only missing continuity details. JSON contracts and YAML task state remain canonical structured data; Markdown remains canonical for narrative engineering decisions. Do not duplicate canonical records in another serialization. Contract checking verifies package structure, ownership and links. It does not execute skills or prove behavioral reliability.

Skill contracts can list applicable conventions, bounded-domain vocabulary and code exemplars as on-demand inputs; the selected skill loads them only when the user-invoked task and verified project stack warrant them. An unrelated index entry never forces context loading.

## Instruction loading and ownership

`SKILL.md` is the entry and scope boundary; `references/contract.json` defines inputs, outputs and ownership; `references/procedure.md` contains stage-specific work; templates and checklists are used at output and review. The shared workflow contract owns the common entry, handoff and reuse protocol. Read only the relevant section of shared rules, once per invocation where the host permits. Do not load other skills to discover their outputs or reconstruct a handoff. Use the selected contract and current artifact references instead. The six engineering stages share one handoff/assembly procedure rather than duplicating its command examples. Shared integrity rules apply even when a stage procedure does not repeat them. A required role names necessary information, not a mandatory new file; accepted scoped sources can satisfy it. The selected skill still resolves all applicable inputs and checks its own outputs. This is instruction organization, not an enforced model context budget or guaranteed provider cache hit.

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
| `development-tasks`, `development-implement` | Canonical YAML plan/specifications, then code and YAML execution fields with evidence receipts |
| `quality-verify`, `quality-release` | Evidence review and release-readiness recommendation |
| `system-knowledge`, `system-maintain` | Source-linked project memory; separately, DevFlow kit diagnostics |

The `devflow-system-maintain` skill owns **kit maintenance**, not unrequested edits to an adopter's app. There is no automatic invocation router. User/host must select and approve each step. See [skill catalog](../user-guide/skill-catalog.md).

Skill outcomes are covered by repository self-tests and separately by supervised model-behavior evaluations. A deterministic PASS means only that supplied checks succeeded; it cannot establish engineering correctness. Keep feedback in the current work record and let `devflow-system-maintain` propose changes upon manual invocation.

The maintainer inventory derives input roles and instruction footprints directly from contracts, without asserting host loading.

### Compact skill entry contract

Each `SKILL.md` is limited to 2,048 UTF-8 bytes by package validation. Keep selection, ownership, procedure and output routing local; delegate common invocation rules to the existing shared workflow protocol. This limit applies to the entry, not to the contract, procedure, or required engineering evidence. Read the shared operating section on each invocation and only relevant additional sections. Never omit a mandatory source to satisfy a budget.
