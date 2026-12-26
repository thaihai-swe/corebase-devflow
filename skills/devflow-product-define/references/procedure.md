# devflow-product-define — engineering procedure

## Required context and entry

Require explicit product intent. Read discovery findings only when discovery was performed and existing requirements when revising a product. Block on unresolved applicable inputs; the index is navigation only.

## Work method

1. **Socratic Ambiguity Gate:** Audit `Users/Problem`, `Scope/Non-Goals`, `Contracts/Journeys`, `Security/Compliance`, `NFR/Metrics`, and `docs/engineering/conventions.md` (Project Constitution). Check sources first. Probe the need, not the solution. For material ambiguity, contrast two outcomes in one concrete case with trade-offs. Ask one upstream question, then revisit dependent choices. Stop when clear; log unresolved items as Assumption + Owner, never approval. For questions only, reply in chat without edits.
2. Translate explicit product intent and verified discovery findings into problem statement, target users, value proposition, and measurable goals.
3. Separate in-scope capabilities, non-goals, assumptions, and constraints; reconcile conflicts with existing approved product records.
4. Define user journeys and capability boundaries without prescribing internal implementation or architecture.
5. Assign or preserve stable requirement IDs. For functional requirements state actor, trigger, observable behavior, priority, and acceptance method; for NFRs state conditions, metric, threshold (or `TBD`), and measurement method.
6. Maintain `docs/product/product-definition.md`; route via `docs/requirements/index.md`; update applicable functional, non-functional or capability declarations only when an applicable project-wide SRS baseline is explicitly requested. Never create a competing second SRS.
7. When explicitly authorized to reconcile a verified living SRS delta, inspect the work delta, base digest, and verification evidence via `workflow delta-preview`, apply only authorized edits, and preserve unaffected requirements.
8. Check lifecycle status with `corebase-devflow lifecycle --file docs/product/product-definition.md`; leave approval `NOT_APPROVED` until human review.

## Decision rules and boundaries

- Preserve user edits in starter files; an empty SRS starter is not an applicable baseline. Never decompose a single feature into coding tasks or approve scope on the user's behalf.
- Challenge gold-plated or speculative scope (YAGNI): push back with concrete trade-offs and separate initial must-haves from deferred non-goals rather than accepting every wish as a requirement.

## Output and handoff

Populate `templates/product-requirements.md` at `docs/product/product-definition.md` (and `docs/requirements/functional-requirements.md` when applicable). Handoff: REQ IDs and open decisions.

## Acceptance checklist

- [ ] Functional requirements have observable acceptance evidence; NFRs have conditions, metrics, or explicit `TBD`.
- [ ] Capabilities and user journeys link to stable requirement IDs.
- [ ] Product baseline never silently supersedes an approved SRS.
- [ ] Approval state is honest.
