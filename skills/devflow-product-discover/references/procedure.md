# devflow-product-discover — engineering procedure

## Required context and entry

Run `corebase-devflow context get --file docs/project/project-profile.md --outline --format slim` and read `references/contract.json`.

## Work method

1. Frame explicit discovery questions, stakeholders, and scope; state what counts as evidence before investigating.
2. Inspect the smallest applicable docs, source outlines (`context get --file PATH --outline --format slim`), observed behaviors, and user-provided statements; record origin and revision of each.
3. Distinguish current observed behavior from desired behavior and speculative explanations.
4. Record findings in a ledger tagged with Evidence Confidence (`OBSERVED | INFERRED | ASSUMED | UNKNOWN`); surface disagreements between stakeholder claims and code instead of collapsing them.
5. Identify user problems, constraints, opportunities, and open questions ranked by impact with the concrete evidence needed to settle each.

## Decision rules and boundaries

- Read-only research skill: do not modify application code, approve product strategy, manufacture stakeholder research, or promote unproven hypotheses into product requirements. Any exploratory **throwaway spike/prototype** to answer an architectural unknown MUST stay isolated in scratch/uncommitted paths and never be merged directly.

## Output and handoff

Populate `templates/discovery-report.md` at `docs/product/discovery.md` (or reconciled equivalent). Return the minimum portable handoff; suggest `devflow-product-define` or `devflow-engineering-specify` manually.

## Acceptance checklist

- [ ] Every factual finding cites an observable source or stakeholder statement with Evidence Confidence tag.
- [ ] Unproven hypotheses are labeled (`ASSUMED`/`INFERRED`) and never promoted to requirements.
- [ ] Current implementation behavior is distinguished from desired behavior.
- [ ] Open questions specify concrete evidence needed to resolve them; complete Shared completion checks in `.corebase-devflow/shared/policies/core-protocol.md`.
