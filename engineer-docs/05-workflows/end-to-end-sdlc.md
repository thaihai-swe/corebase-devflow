# End-to-end SDLC workflow

This is the **comprehensive reference path**, not a mandatory sequence or a fully automated pipeline. Feature-first and brownfield changes can enter at the relevant engineering skill without a roadmap or milestone. See [three primary workflows](three-primary-workflows.md).

1. **Initialize** (`devflow-product-init`): inspect repository, create local harness state and define documentation authority.
2. **Discover** (`devflow-product-discover`): inspect code, architecture, tests, constraints and missing inputs.
3. **Product** (`devflow-product-define`): define scope, PRD/SRS and testable quality requirements.
4. **Architecture** (`devflow-architecture-design`, optionally `devflow-architecture-decision`): define components, trust boundaries and ADRs.
5. **Roadmap** (`devflow-planning-roadmap`): milestones and dependencies.
6. **Milestone** (`devflow-planning-milestone`): development steps, prerequisites and acceptance targets.
7. **Specify** (`devflow-engineering-specify`): exact feature behavior, negative cases and criteria.
8. **Design** (`devflow-engineering-design`): interfaces, data, invariants, alternatives and failure semantics.
9. **Tests** (`devflow-engineering-tests`): test cases, fixtures, negative/adversarial cases and evidence expectation.
10. **Tasks** (`devflow-development-tasks`): implementation work items and traceability to ACs.
11. **Implement** (`devflow-development-implement`): supervised code changes and actual tests.
12. **Verify** (`devflow-quality-verify`): check real evidence; reject fabricated or missing tests.
13. **Release** (`devflow-quality-release`): only after external CI, security, host compatibility and operational gates.

`knowledge` and `maintain` provide supporting procedures. **Handoffs** are documentary and human-reviewed; only locally registered state and evidence are machine-gated today. See [skill handoffs](skill-handoffs.md).
