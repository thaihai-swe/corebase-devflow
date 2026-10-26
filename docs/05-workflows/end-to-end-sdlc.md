# End-to-end SDLC workflow

This is a **recommended human/AI engineering procedure**, not a fully automated product pipeline.

1. **Initialize** (`specharness-init`): inspect repository, create local harness state and define documentation authority.
2. **Discover** (`specharness-discover`): inspect code, architecture, tests, constraints and missing inputs.
3. **Product** (`specharness-product`): define scope, PRD/SRS and testable quality requirements.
4. **Architecture** (`specharness-architecture`, optionally `specharness-decision`): define components, trust boundaries and ADRs.
5. **Roadmap** (`specharness-roadmap`): milestones and dependencies.
6. **Milestone** (`specharness-milestone`): development steps, prerequisites and acceptance targets.
7. **Specify** (`specharness-specify`): exact feature behavior, negative cases and criteria.
8. **Design** (`specharness-design`): interfaces, data, invariants, alternatives and failure semantics.
9. **Tests** (`specharness-tests`): test cases, fixtures, negative/adversarial cases and evidence expectation.
10. **Tasks** (`specharness-tasks`): implementation work items and traceability to ACs.
11. **Implement** (`specharness-implement`): supervised code changes and actual tests.
12. **Verify** (`specharness-verify`): check real evidence; reject fabricated or missing tests.
13. **Release** (`specharness-release`): only after external CI, security, host compatibility and operational gates.

`knowledge` and `maintain` provide supporting procedures. **Handoffs** are documentary and human-reviewed; only locally registered state and evidence are machine-gated today. See [skill handoffs](skill-handoffs.md).
