# devflow-product-define — engineering procedure

## Required context and entry

Run `corebase-devflow context get --file docs/product/discovery.md --outline --format slim` and read `references/contract.json`.

## Work method

1. **Socratic Interrogation (when ambiguous):** Before drafting, ask up to 3–5 probing questions (each with a proposed default) on target users, non-goals, NFR thresholds, and success metrics to eliminate hidden assumptions.
2. Translate explicit product intent and verified discovery findings into problem statement, target users, value proposition, and measurable goals.
2. Separate in-scope capabilities, non-goals, assumptions, and constraints; reconcile conflicts with existing approved product records.
3. Define user journeys and capability boundaries without prescribing internal implementation or architecture.
4. Assign or preserve stable requirement IDs. For functional requirements state actor, trigger, observable behavior, priority, and acceptance method; for NFRs state conditions, metric, threshold (or `TBD`), and measurement method.
5. Maintain `docs/product/product-definition.md`; update `docs/requirements/software-requirements.md` only when an applicable project-wide SRS baseline is explicitly requested. Never create a competing second SRS.
6. When explicitly authorized to reconcile a verified living SRS delta, inspect the work delta, base digest, and verification evidence via `workflow delta-preview`, apply only authorized edits, and preserve unaffected requirements.
7. Check lifecycle status with `corebase-devflow check --lifecycle docs/product/product-definition.md`; leave approval `NOT_APPROVED` until human review.

## Decision rules and boundaries

- Preserve user edits in starter files; an empty SRS starter is not an applicable baseline. Never decompose a single feature into coding tasks or approve scope on the user's behalf.

## Output and handoff

Populate `templates/product-requirements.md` at `docs/product/product-definition.md` (and `docs/requirements/software-requirements.md` when applicable). Return the minimum portable handoff; suggest `devflow-architecture-design` or `devflow-planning-roadmap` manually.

## Acceptance checklist

- [ ] Functional requirements have observable acceptance evidence; NFRs have conditions, metrics, or explicit `TBD`.
- [ ] Capabilities and user journeys link to stable requirement IDs.
- [ ] Product baseline never silently supersedes an approved SRS.
- [ ] Approval state is honest; complete Shared completion checks in `.corebase-devflow/shared/engineering-integrity.md`.
