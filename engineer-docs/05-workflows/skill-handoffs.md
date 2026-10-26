# Skill handoff contract

Every generated handoff should state: work item ID; source IDs and revisions; producing skill; output paths; open assumptions; required approvals; test expectations; acceptance state; next skill; blockers.

| Handoff | Acceptance condition |
|---|---|
| Product → Architecture | Goals, constraints and NFRs are explicit |
| Architecture → Roadmap | Boundaries and dependencies have owners |
| Roadmap → Milestone | Milestone measurable, dependencies declared |
| Milestone → Specify | Step selected, prerequisites known |
| Specify → Design | Behavior and ACs accepted or explicitly provisional |
| Design → Tests | Interfaces and observable invariants known |
| Tests → Tasks | Scenarios map to ACs |
| Tasks → Implement | Changes and tests scoped |
| Implement → Verify | Code diff and real test output available |
| Verify → Release | Evidence reviewed, external CI and release controls checked |

A handoff file **is not itself** an authenticated approval or a verified test.
