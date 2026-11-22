# Target repository layout and artifact ownership contract

**Normative:** Work requirements → design → tests → implementation tasks → implementation → verification. Milestones and releases group work; neither is a prerequisite for standalone work. DevFlow installs host skills and one `.corebase-devflow/` managed runtime. The adopter owns project documents, artifacts, source and tests. The installer never overwrites project-owned contents.

## Two project-owned documentation areas

- **`docs/`: stable project knowledge.** Project profile, product definition, project SRS when applicable, shared architecture/ADRs, engineering standards and roadmap. Project-wide requirements and decisions remain authoritative here.
- **`artifacts/`: work and delivery records.** Each work item has one canonical workspace at `artifacts/{work-id-and-name}/`. Optional milestone records live under `artifacts/milestones/`; release records live under `artifacts/releases/`. Milestone allocations do not belong in `docs/`.

## Ownership and default paths

| Record | Primary skill / owner | Default project location |
|---|---|---|
| Project profile and standards | `devflow-product-init` / project maintainers | `docs/project/` |
| Engineering standards / code conventions / terminology | Project maintainers; knowledge skill records source-backed findings | `docs/project/engineering-conventions.md`, `code-design.md`, `glossary.md` |
| Optional local provider configuration | Project maintainers | `docs/project/tool-providers.md` |
| Product discovery / definition | `devflow-product-discover` / `devflow-product-define` | `docs/product/` |
| Canonical project SRS, when explicitly requested and applicable | `devflow-product-define` drafts; authorized reviewer accepts | `docs/requirements/software-requirements.md` |
| Architecture / ADRs | Architecture skills | `docs/architecture/` |
| Shared component design index | Architecture/design maintainer | `docs/design/` |
| Milestone roadmap | `devflow-planning-roadmap` | `docs/delivery/milestone-roadmap.md` |
| Optional milestone plan | `devflow-planning-milestone` | `artifacts/milestones/{milestone-id-and-name}/milestone-plan.md` |
| Optional local milestone requirement allocations | `devflow-planning-milestone` | `artifacts/milestones/{milestone-id-and-name}/milestone-requirements.md` |
| Work identity, scope, FR/NFR and AC IDs | `devflow-engineering-specify` | `{work-root}/requirements.md` |
| Technical design | `devflow-engineering-design` | `{work-root}/technical-design.md` |
| Planned tests | `devflow-engineering-tests` | `{work-root}/test-specification.md` |
| Task plan/specification fields | `devflow-development-tasks` | `{work-root}/implementation-tasks.yaml` |
| Task execution fields | `devflow-development-implement` | `{work-root}/implementation-tasks.yaml` |
| Work verification | `devflow-quality-verify` | `{work-root}/verification-report.md` |
| Release-readiness advice | `devflow-quality-release` | `artifacts/releases/{release-id-and-name}/release-readiness.md` |
| Conditional milestone closure evidence/update | `devflow-quality-release` | `artifacts/milestones/{milestone-id-and-name}/milestone-verification.md` |
| Kit diagnostics (outside work delivery) | `devflow-system-maintain` | `docs/project/maintenance/{work_id}/skill-diagnostics.md` |
| Project memory | `devflow-system-knowledge` | `docs/project/memory/{work_id}.md` |

`{work-root}` means `artifacts/{work-id-and-name}`. Create only records needed by the explicitly invoked skill. Contract output `necessity` defaults to required when absent; `conditional` outputs require a nonempty `condition`. Record applicability; do not fabricate inapplicable outputs.

## Stable identifiers and optional grouping

- New work IDs are independent of milestones: `FEAT-001` for feature work, `BUG-001` for defects, and `EN-001` for enablers. Allocate unused IDs in each project-wide prefix namespace; preserve every existing canonical ID, including `M1-F01` and step IDs. Slug or milestone changes must not renumber work.
- All work types use the same workspace and lifecycle. A milestone may reference multiple work IDs and canonical paths; a work item may remain standalone or be referenced by multiple milestones without copying its requirements.
- `devflow-engineering-specify` can create standalone `requirements.md` from an explicit user objective. Applicable project requirements constrain it; a missing milestone, roadmap or inapplicable project SRS does not block entry. Record why parent requirements are not applicable; do not invent them.
- The milestone planner owns plans and optional local allocations only. It may propose future work allocation in its plan but MUST NOT create or own work requirements, reserve approved scope by writing placeholder work files, or silently change existing work scope.
- `REQ-*` remains authoritative in its governing source when applicable. Optional `MR-*` records allocation only. Work acceptance `AC-*` maps to planned `TEST-*`, implementation `TASK-*` and actual evidence. Links are not copied specifications.
- Release readiness is independent of milestone closure. Create or update the separate milestone verification record only when the selected release scope includes a named milestone closure assessment and its plan and integration evidence are available. Neither record grants approval.

## Ownership, safety and migration

- Installer-managed: selected host's skills, contracts, runtime, manifest and utilities. Project-owned: `docs/`, `artifacts/`, existing `milestones/`, `AGENTS.md` and application code/tests. Upgrade/uninstall must not overwrite them.
- Preserve existing canonical paths and IDs until migration is explicitly authorized. Inventory legacy milestone feature directories, `feature.md`, development steps and prior artifacts; reconcile scope, ownership, approvals and old→new pointers. Do not silently move, duplicate, renumber or reinterpret records. New default work requirements use `requirements.md`.
- Never follow symlinks or unsafe paths in validation. Preserve immutable CI links or digests when policy permits. A planned test is not an executed result. UNKNOWN/NOT_RUN is not PASS or approval.
- Read [traceability](traceability-rules.md), [engineering integrity](engineering-integrity.md) and [manual workflow](workflow-and-handoffs.md) for cross-skill rules.

## Explicit stage applicability

For a lightweight route, requirements.md may contain one fenced `devflow-stage-applicability-json` object. Keys are omitted planning filenames (`technical-design.md`, `test-specification.md`, `implementation-tasks.yaml`). Each value requires a nonempty `reason` and `source_refs`, a nonempty list of existing project-relative files containing the reused decisions. The validator suppresses missing-file warnings only for valid declarations. A declaration is validated atomically; duplicate JSON keys or any invalid entry invalidate the entire declaration. Workflow preflight uses the same parser and exposes declared omissions without asserting approval. It rejects unsafe or missing sources. Requirements, implementation evidence and verification cannot be omitted through this mechanism. Existing documents remain subject to normal checks. This declaration establishes structure, not semantic adequacy or approval.

```devflow-stage-applicability-json
{
  "technical-design.md": {
    "reason": "Existing interface decisions remain applicable to this bounded fix.",
    "source_refs": ["docs/architecture/architecture-overview.md"]
  }
}
```

The YAML is one shared artifact with field ownership: tasks owns plan/specifications, implement owns execution, verify owns verification, and the authorized reviewer owns approvals. See [task workflow](task-workflow.md).

## Documentation foundation and authority

The package's 11 project-document destinations and maintaining workflows are mapped in `runtime/common.py` (`PROJECT_DOCUMENTS`). Source templates live in `workspace-assets/project-foundation/`; root `AGENTS.md` is the instruction starter source. The source kit's own `docs/` and skill deliverable templates are separate inputs, not additional project baselines. Provider guide templates in the foundation's `providers/` subdirectory are retained in releases and copied only by a deliberate project action, not default installation.

Project identity belongs in the profile; product purpose in the product definition; project requirements in the applicable SRS; system structure in the architecture overview and ADRs; shared design navigation in the design overview. Work requirements, designs and tests reference these sources by path/section and existing IDs. Do not copy full requirements or decisions into indexes or downstream artifacts. Maintainers reconcile shared component designs and indexes; work engineering-design does not automatically own these files.

Every starter begins NOT_STARTED and NOT_APPROVED. Required sections identify review inputs; conditional sections need applicability reasons. Preserve UNKNOWN and its next decision/check. DRAFT records content, IN_REVIEW requests review, and ACCEPTED requires actual authorized review with scope and source revision. These document states do not change canonical task execution or verification state. File existence, structural PASS and retrieval success do not establish applicability, acceptance or implementation.

## Source-of-truth precedence and conflict handling

The target project owns its actual facts, approved decisions and history; the kit never converts an unreviewed starter into project authority. Apply the following boundaries, not a blanket rule that one document always overrides all others:

1. **Runtime/schema truth:** installed command behavior and machine-readable schemas determine what the deterministic utilities accept. `runtime/common.py` (`PROJECT_DOCUMENTS`) is the definitive package mapping of the 11 starter source names, installed destinations and maintaining workflows. Documentation describing paths must match it.
2. **Skill procedure:** `skills/<selected-skill>/references/contract.json` is authoritative for that skill's declared inputs, outputs, and conditional applicability; the same skill's `procedure.md` defines its working method. If they conflict, report a kit defect and reconcile both, rather than silently picking the convenient instruction.
3. **Shared cross-skill controls:** `shared/` owns artifact integrity, handoff, traceability, task workflow, gates and approval boundaries. Individual skill instructions must respect them.
4. **Project facts and decisions:** applicable current, authorized project records own product, requirement, architecture and design facts in their respective scopes. Work requirements own work acceptance criteria; canonical task YAML owns structured task state; actual independent evidence determines observed results. A summary, index, handoff, starter or retrieved excerpt cannot override these.
5. **Kit explanations:** `docs/` describes product, architecture and design and links canonical contracts; it is not an alternate executable contract. `workspace-assets/` contains installed starter contents, while `skills/*/templates/` contains on-demand skill deliverables. Neither is an approved project fact merely because a template exists.

On conflict, record the exact files, relevant section/IDs and observed revision; do not manufacture a hierarchy-based approval. For incompatible kit contract and runtime behavior, block an unsupported completion claim and route the discrepancy to explicit kit maintenance. For conflicting project decisions, request the authorized owner to reconcile without discarding history.

### Starter ownership versus project approval

The `Owner:` line in each foundation starter identifies its maintaining workflow as defined by `PROJECT_DOCUMENTS`; it does not transfer ownership of the project's document or approval decision to the AI skill. The project owns the content; project maintainers or authorized reviewers decide whether to accept it. Files created from starters remain `NOT_STARTED` and `NOT_APPROVED` until a real review workflow changes those states with evidence.

## Optional inline living requirement delta

In the work requirements' brownfield section, an applicable default SRS change may use one `devflow-requirement-delta-json` fence. Its object contains `schema: "devflow-requirement-delta-v1"`, `work_id`, `base_digest` (observed `sha256:` plus 64 lowercase hex characters of the current SRS), and `changes` (1–32 distinct REQ IDs). Each change contains `requirement_id`, `operation` (`add`, `modify`, `remove`), exact `before` and `after` Markdown lines, a nonempty `reason`, and `affected_refs` (existing project-relative files; unknown edges still require impact review). Use null before for add and null after for remove. Existing requirement IDs are preserved. Supported declarations are exact single-line REQ bullets or six-cell default SRS table rows; add requires the default Functional Requirements heading, and table additions require its default table. Do not invent a delta for a custom or absent SRS; document impact and reconcile manually. The SRS is not replaced by the work delta.

Run `workflow delta-preview` before reconciliation. Actual authorized review and independent verification are prerequisites to editing the project baseline; the preview only shows the proposed diff and digest. After reconciliation, optionally record `reconciliation: {"target_digest": "sha256:...", "review_refs": ["project-relative review or evidence path"]}` in the same fence (use observed digest and actual review references). The checker verifies declared lines and digest equality, not that a referenced review grants approval. Do not overwrite a newer SRS or rebase a historical change without explicit review. Existing records without this fence remain valid.

## Lean artifact representation

Use Markdown for engineering reasoning and observable contracts, JSON for strict machine contracts, receipts and optional structured deltas, and canonical YAML for task state. Reference existing identifiers and evidence rather than maintaining duplicate representations. Common metadata may be recorded once and referenced by the portable handoff; include every applicable field from the shared handoff contract. Preserve required headings, identifiers, approvals, provenance, actual evidence and explicit gaps. Optional navigation indexes are references, not another status ledger. Existing project records require no migration.

## Minimum useful engineering artifacts


Use the owned template as a coverage guide, not a requirement to duplicate every fact. Preserve
canonical schemas, IDs, provenance, actual evidence, authorization, and mandatory semantic content.
For Markdown, omit genuinely optional sections when irrelevant; explicitly record non-applicability
with reason for conditional engineering decisions. Never omit unresolved mandatory information or
suppress a blocker to shorten a record. Reuse source-backed references for repeated decisions and
evidence when the reader can resolve them. Required coverage, applicable constraints and evidence
take precedence over document length. Use existing deterministic validators before claiming
structural consistency; a validator cannot supply missing engineering judgments. Structured YAML
task state remains canonical and must conform to its schema.
