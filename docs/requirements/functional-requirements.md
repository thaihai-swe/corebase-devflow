# Functional behavior grouped by capability

**Authority:** The requirement text and priority in [product-requirements.md](product-requirements.md) are normative. This guide groups those IDs and defines observable behaviors; it does not introduce replacement identifiers.

## Skill catalog, contracts and workflow — DF-PROD-01..03, DF-CON-01..04

The package exposes exactly sixteen named skills with `SKILL.md`, procedure, checklist and one output template. Workflows can begin from a bounded existing request without compulsory roadmap or milestone work. Standalone specify creates `artifacts/{work-id-and-name}/requirements.md`; an applicable existing project SRS is conditional input, not a prerequisite to invent. Independent work IDs are preserved when milestone membership changes. Optional milestone plans reference canonical work paths without owning or moving folders; release readiness is independent. Use the shortest safe risk-based flow and do not scaffold stage placeholders. A feature's scenarios distinguish positive and negative outcomes before implementation. Inspect actual user goals and canonical project sources before creating artifacts. Each skill is manually invoked and has a validated `references/contract.json` specifying required, conditional and optional inputs, owned outputs, and known suggested next skills. A general end-to-end instruction never authorizes another skill invocation.

## Artifacts, context and knowledge — DF-ART-01..03, DF-CTX-01..12, DF-KNOW-01..03, DF-CON-05..06

Generated work records stable IDs and source references. Planned scenarios are distinct from executed evidence and authorized approval. Requirement changes trigger a documented impact assessment; project memory contains factual findings, provenance and review triggers. Context selection uses each skill's bootstrap, required and on-demand profile: inspect mandatory sources first, evaluate conditional applicability, expand only for a named need, and stop when evidence is sufficient. Missing, stale, unknown or contradictory sources are reported rather than silently resolved. Preserve source revisions, working-tree uncertainty and compact handoffs within existing project-owned artifacts; project knowledge remains supersedable and cannot override authoritative rules. Optional `devflow-context-json` records are checkable without adding a context database. The project maintains source-pointer indexes of applicable standards (status, scope, canonical location, review trigger) and bounded-domain terminology (aliases, ambiguous meanings, supersession), never replacing canonical rules. Implementation uses task/AC IDs, relevant design and code paths, verified patterns, prohibited edits and permitted verification commands; stack-specific context requires repository evidence. Handoffs may include completed/pending tasks, source snapshot and explicit recheck state. Offline excerpt metrics must distinguish measured bytes/characters from unavailable host tokens, and adversarial source-selection fixtures must reject irrelevant, stale and misleading context.

## Installation and validation — DF-INST-01..03, DF-VAL-01..02

Apply, dry-run, validate, no-init and uninstall have distinct effects. Hash ownership prevents accidental takeover or deletion. Standalone validators report contract structure, selected context metadata and artifact references, not truth, skill execution or permission. See [installation design](../design/installation-design.md) and [validation design](../design/validation-design.md).

## Portability and distribution — DF-PORT-01..02, DF-REL-01

Maintainer tools use Python 3.9+ standard library. Host names map to dedicated project-relative destinations; independent discovery remains external. Distribution excludes caches and OS metadata.

See [acceptance criteria](acceptance-criteria.md) for testable normal, negative, and edge paths.


Shared runtime impact assessment must remain read-only and distinguish explicit relationships from uncertainty. Optional project gates must use observed, current evidence, preserve failure/waiver distinctions and constrain unsupported task verification PASS. Neither capability grants approval or invokes a skill. Their operational contracts are [impact rules](../../shared/change-impact-rules.md) and [quality gates](../../shared/quality-gates.md).
