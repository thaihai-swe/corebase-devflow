# devflow-architecture-decision — engineering procedure

## Required context and entry

Run `corebase-devflow context get --file docs/architecture/overview.md --outline --format slim`.

## Work method

1. State one decision question, scope, affected requirements, prior ADRs, and authorized decision owner.
2. Gather drivers, constraints, and dated evidence; identify whether this is a new ADR, amendment, or supersession.
3. Evaluate at least two feasible alternatives (including status quo when viable) using consistent criteria (security, complexity, reliability, portability, migration cost).
4. Recommend one option with explicit rationale and conditions; document rejected alternatives fairly.
5. Detail positive/negative consequences, reversibility, affected interfaces, migration steps, and downstream docs needing review.
6. Leave status `DRAFT` or `IN_REVIEW` until an authorized decision is recorded. On replacement, link the superseded ADR and preserve its history.

## Decision rules and boundaries

- Reference canonical architecture and designs by path/ID; do not copy system architecture or overwrite accepted ADR history.
- Skip an ADR for trivial, locally reversible choices. Never treat an advisory recommendation as authorized approval or write an ADR as post-hoc justification for a predetermined choice without fairly evaluating the status quo.

## Output and handoff

Populate `templates/architecture-decision.md` at `docs/architecture/decisions/{work_id}.md` (or reconciled equivalent). Return the minimum portable handoff; suggest `devflow-architecture-design` or `devflow-engineering-design` manually.

## Acceptance checklist

- [ ] Decision question is singular and scoped.
- [ ] At least two feasible alternatives (or documented one-option constraint) evaluated.
- [ ] Consequences, reversibility, and migration impact are explicit.
- [ ] Prior accepted ADRs preserved with supersession links, never overwritten.
- [ ] Proposal/approval state and authority are recorded accurately; complete Shared completion checks in `.corebase-devflow/shared/policies/core-protocol.md`.
