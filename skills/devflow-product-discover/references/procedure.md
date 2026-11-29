# devflow-product-discover — engineering procedure

## Required context and entry

Run `corebase-devflow doctor` and read `references/contract.json`. If `docs/project/project-profile.md` exists, inspect it with `corebase-devflow context get --file docs/project/project-profile.md --outline --format slim`.

## Work method

### Phase A — Workspace baseline (`project-profile.md`)

1. Classify project root as greenfield, brownfield, or partly initialized strictly from observable files.
2. Inventory docs, code, test entry points, host skills, and `.corebase-devflow/`; separate managed files from project-owned files.
3. Compare observed paths against the expected layout (and `.corebase-devflow/paths.json` if present); separate missing from intentionally absent items.
4. Record only evidenced languages, build/test commands, dependencies, and conventions; mark gaps `UNKNOWN` and link each observation to its source path.
5. Reconcile `docs/project/project-profile.md` (or equivalent) without overwriting it. On explicit user request, run `quality init --stack <stack>` or `lifecycle --propose ACCEPTED --authority <user> --apply`.

### Phase B — Product & codebase discovery (`discovery.md`)

6. Frame discovery questions, stakeholders, scope, and evidence criteria before investigating.
7. Inspect minimal docs, source outlines (`context get --file PATH --outline --format slim`), observed behaviors, and user statements with origin and revision.
8. Separate current observed behavior from desired behavior and speculative explanations.
9. Record findings with Evidence Confidence (`OBSERVED | INFERRED | ASSUMED | UNKNOWN`); surface disagreements between stakeholder claims and code.
10. Rank problems, constraints, opportunities, and open questions by impact with the evidence needed to settle each.

## Decision rules and boundaries

- Docs-only skill: do not replace `install.sh`, overwrite custom starters, invent a stack, modify application code, approve product strategy, manufacture research, or promote hypotheses into requirements. Starters supply structure, not verified facts. Keep any exploratory **throwaway spike** isolated in uncommitted scratch paths; never merge it directly.

## Output and handoff

Populate `templates/project-profile.md` at `docs/project/project-profile.md` and/or `templates/discovery-report.md` at `docs/product/discovery.md`. Return the minimum portable handoff; suggest `devflow-product-define` or `devflow-engineering-specify` manually.

## Acceptance checklist

- [ ] Project-owned docs and managed files are separated; existing profiles reconciled without overwrite.
- [ ] Stack claims and findings cite sources with Evidence Confidence (`OBSERVED | INFERRED | ASSUMED | UNKNOWN`); gaps marked `UNKNOWN`.
- [ ] Observed behavior is separated from desired behavior; unproven hypotheses are not promoted to requirements.
- [ ] Missing paths and open questions specify evidence needed; complete Shared completion checks in `.corebase-devflow/shared/policies/core-protocol.md`.
