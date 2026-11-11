# devflow-engineering-specify — engineering procedure

## Required context and entry

The user must explicitly invoke `devflow-engineering-specify` for an existing planned milestone feature `M*-F*`. Resolve `milestones/{milestone-id-and-name}/features/{feature-id-and-name}/feature.md`, canonical SRS/MR references, source revisions and prerequisite approvals. Missing or ambiguous feature identity is a BLOCKER; do not generate a standalone competing feature specification.

## Work method

1. Read existing planning-owned `## Feature identity and planning allocation` and verified project requirements, including `type` and scope; preserve feature ID, milestone allocation, dependencies and metadata.
2. Develop observable behavior, contracts, edge cases, negative scenarios, security and measurable acceptance criteria under the existing `## Behavioral specification` heading. For non-product deliverables, specify measurable technical outcomes; mark genuinely inapplicable behavioral subareas with a rationale.
3. Use `templates/feature-behavior-sections.md` as a **section authoring guide**, not as a second document. Add stable AC IDs and map REQ/MR requirements without duplicating canonical SRS texts.
4. Check existing system behavior and approved architecture when available. Document deltas, compatibility needs, unknowns and the actual revision observed.
5. Verify that each acceptance ID has a unique meaning, is measurable and includes negative and boundary conditions, or explicitly document why it is inapplicable.
6. Compare the specification against architecture constraints, security requirements and observable legacy behavior; record unsupported assumptions as blockers.
7. Reconcile conflicting planning scope through `devflow-planning-milestone` rather than overwriting upstream-owned fields. Update specification status and handoff while retaining the single canonical feature.md.

## Decision rules and boundaries

- This skill only owns behavioral specification sections and their acceptance criteria; it does not own the milestone plan, feature allocation or other downstream artifacts.
- Keep source facts and proposed changes separate, do not prescribe implementation detail or claim unexecuted tests/approvals.
- Do not invoke subsequent skills. Request a new user invocation for design/testing.

## Output and handoff

Update the existing `feature.md` (contract output). Report exact path, changed sections, AC IDs, provenance, blockers, approval/evidence state and suggested next **manual** skill `devflow-engineering-design` or `devflow-engineering-tests`.
