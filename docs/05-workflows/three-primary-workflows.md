# Three Primary Development Workflows

**Status:** Agreed product workflow design. This document defines expected behavior, not a claim that every mode is enforced by the current Python harness.

CoreBase DevFlow is an **AI Software Engineering Harness**. Developers can enter at the engineering stage relevant to their work; milestones and product-wide planning are **optional unless needed for the change**.

## A. Feature-First Development

**Trigger:** A developer has a feature idea, without a roadmap or milestone.

**Example:** “Specify JWT authentication for my application.”

**Default path:**
1. `devflow-product-init` — initialize only if the workspace is not managed already.
2. `devflow-product-discover` — inspect relevant existing code and constraints as needed.
3. `devflow-engineering-specify` — create `FEAT-001` with behavior and acceptance criteria.
4. `devflow-engineering-design` — choose implementation approach proportionate to risk.
5. `devflow-engineering-tests` — define verification scenarios.
6. `devflow-development-tasks` — prepare bounded work items.
7. `devflow-development-implement` — implement and run relevant tests.
8. `devflow-quality-verify` — accept only against appropriate evidence.

**Rules:** Milestone and development-step identifiers are not prerequisites. Link the feature to existing requirements where available, but do not invent parent requirements. A standalone feature may later join a milestone without losing its identity. Security-sensitive features require stronger design and verification.

## B. Milestone-Driven Development

**Trigger:** A multi-module project has a delivery roadmap and ordered development steps.

**Example:** Universal Agent Harness M4, M4-S01 — Tool Descriptor & Registration.

**Default path:**
1. Init/discover only as needed to establish the authoritative project baseline.
2. `devflow-product-define` and `devflow-architecture-design` review or establish product and architecture baselines.
3. `devflow-planning-roadmap` sequences milestones.
4. `devflow-planning-milestone` defines requirements, development steps and readiness.
5. A selected step runs specify → design → tests → tasks → implement → verify.
6. Repeat for remaining steps; perform separate **integrated milestone verification**.
7. `devflow-quality-release` evaluates the release scope when appropriate.

**Rules:** Respect already-approved documentation; do not regenerate competing PRDs or roadmaps. Step completion does not imply milestone acceptance. Verify prerequisite evidence rather than assuming previous milestones are complete.

## C. Existing Codebase Change

**Trigger:** A bug fix, refactor or enhancement in an existing repository.

**Example:** Add coupon discount validation to an existing checkout flow.

**Default path:**
1. `devflow-product-discover` — inspect affected code, tests, contracts and existing docs.
2. Perform targeted impact assessment.
3. `devflow-engineering-specify` — record focused expected behavior and constraints.
4. `devflow-engineering-design` — only to the depth required for the change.
5. `devflow-engineering-tests` — specify regression and relevant negative tests.
6. `devflow-development-tasks` — small checklist or ordered tasks.
7. `devflow-development-implement` — change code and execute tests.
8. `devflow-quality-verify` — verify evidence and no unintended regressions.

**Rules:** Do not require a newly created PRD, architecture or milestone when existing context is sufficient. Architecture decisions use `devflow-architecture-decision` only when a material decision is needed.

## Shared Operating Rules

- **Short prompts:** Users state the goal, e.g. “Specify this feature”; the skill documentation supplies procedures.
- **Progressive disclosure:** Each skill reads its `SKILL.md`, then only necessary references, templates and examples.
- **Risk-adaptive rigor:** Lightweight, Standard and Comprehensive are proposed *default profiles*, not mandatory fixed sequences.
- **Canonical ownership:** A skill reads relevant artifacts but writes/upgrades only its intended artifact types.
- **Required checks never disappear:** Appropriate verification, relevant security requirements and clear evidence remain mandatory in every mode.
- **Honest statuses:** Empty scaffolds are `NOT_STARTED`; missing checks are `NOT_RUN` or `BLOCKED`, not `PASS`.
- **Change impact:** Updated requirements or design may invalidate downstream artifacts and their evidence.
- **No silent implementation:** Approval and execution depend on project/host policy and user authorization.

## References

- [Overall SDLC](end-to-end-sdlc.md)
- [Greenfield](greenfield-development.md)
- [Brownfield](brownfield-development.md)
- [Milestone-driven](milestone-driven-development.md)
- [Skill handoffs](skill-handoffs.md)
- [Pending tasks](PENDING_TASKS.md)
