# Artifact and provenance design

**Authority:** metadata and record structure, with normative definitions in [`shared/artifact-contracts.md`](../../shared/artifact-contracts.md) and [`shared/traceability-rules.md`](../../shared/traceability-rules.md).

## Ownership

The project owns generated records. For new standalone work with no established alternative, use `artifacts/{work-id-and-name}/requirements.md`, `technical-design.md`, `test-specification.md`, `implementation-tasks.yaml`, and `verification-report.md`. Store immutable logs or stable CI evidence references under `artifacts/{work-id-and-name}/evidence/` when needed. Project `docs/` contains stable project/product knowledge, conditional project-wide requirements, architecture, shared design, and optional roadmap. Work IDs are independent of milestones; preserve existing IDs. Optional milestone records under `artifacts/milestones/{milestone-id-and-name}/` reference work paths without owning or moving them. Release readiness lives independently under `artifacts/releases/{release-id-and-name}/release-readiness.md`. Standalone specify can create requirements first without inventing an SRS or milestone.

## Required record semantics

The documentation kit is a first-class part of the harness. Its project profile routes facts, product definition owns purpose, applicable SRS owns project requirements, architecture/ADRs own system decisions, and shared design indexes route enduring component designs. Conventions, code design and glossary have separate project-wide scopes. Project maintainers own navigation and standards; work skills reference their applicable sections rather than copying their full content. The product-definition contract includes an explicitly requested applicable SRS as a conditional output, making the existing starter owner explicit.

Default starters use NOT_STARTED, NOT_APPROVED and source-backed UNKNOWN fields. Required sections are review inputs; conditional sections need applicability reasons. A starter is neither an engineering constraint nor completed work. Lifecycle checks cover all 11 mapped document destinations and reject accepted placeholders; work artifact validation also reports unresolved placeholders and unsupported completion claims. These are structural checks, not semantic approval.

The canonical task specification may additionally describe bounded implementation context with verified target paths, task/AC IDs, applicable standards, technology evidence, code examples, exclusions and exact validation commands. YAML execution fields hold current progress and source revisions. Optional context evidence can retain source snapshots and excerpt metrics with explicit measurement origin; it must not become a second current progress ledger. Such records do not add a new mandatory PRP document. A work item carries a stable `work_id`, source references (prefer path and revision), relevant upstream IDs (`AC-*`, `TEST-*`, `TASK-*`), status, an accountable author/reviewer when known, current blockers, last review and next handoff. Reuse existing stable project IDs rather than generating a competing scheme. A planned test is NOT_RUN until a host/CI actually executes it; `REVIEWED` documentation is not authorized approval.

## Change rules

Do not overwrite project documents during installation. For engineering edits, inspect existing source, preserve unrelated content and record why each changed artifact is impacted. Keep old evidence as historical but label it stale when source changes; never silently convert stale evidence to PASS. An absent artifact is missing, not an empty placeholder that counts as done.

## Validation limits

`runtime/validators/validate_artifacts.py` performs optional structural checks on selected work IDs and references; `tools/validate_artifacts.py` delegates to it. It cannot prove the requirements are correct or the code passes tests. See [validation design](validation-design.md) and [artifact catalog](../reference/artifact-catalog.md).
