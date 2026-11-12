# Practical CoreBase DevFlow prompts (vNext)

These are illustrations, **not** claims of work completed in a real repository. Replace milestone IDs with the IDs already adopted by your project. Invoke one skill at a time.

## New milestone feature

**Plan:** “Use `devflow-planning-milestone` for M1. Allocate requirements into independent `M1-F*` features, create milestone-plan.md and a single canonical feature.md for each deliverable. Mark all behavioral specifications NOT_STARTED, and do not create implementation artifacts.”

**Specify:** “Use `devflow-engineering-specify` for M1-F01 in M1. Read its existing feature.md and project requirements. Complete only its `## Behavioral specification` sections with measurable ACs, negatives and edge cases; preserve planning fields.”

**Design:** “Use `devflow-engineering-design` for M1-F01. Use the approved feature behavior, architecture and current code to create technical-design.md in the feature's own directory.”

**Tests:** “Use `devflow-engineering-tests` for M1-F01. Map AC IDs to positive, negative, boundary and regression scenarios in test-specification.md. Planned tests remain NOT_RUN.”

**Tasks:** “Use `devflow-development-tasks` for M1-F01. Break the approved design into bounded implementation tasks, with test and AC links, in implementation-tasks.md.”

**Implement:** “Use `devflow-development-implement` for authorized M1-F01 tasks. Edit only applicable code, run permitted validation commands, and record actual results, exact source revisions and blockers in implementation-record.md.”

**Verify:** “Use `devflow-quality-verify` for M1-F01. Verify each AC against real executed evidence, report missing/stale checks and create verification-report.md without claiming reviewer approval.”

**Milestone closure:** “Use `devflow-quality-release` for M1. Read M1's milestone-plan.md, reconcile every required feature report and execute/inspect cross-feature integration gates. Produce milestone-verification.md with a GO/NO-GO recommendation, not an invented release approval.”

## Standalone enhancement or brownfield defect

If no milestone exists, request the planner to establish a minimal `M0-maintenance` milestone with one `M0-F01-*` feature (`type: defect` or `enabler` as appropriate). This is an organizational unit, not a demand for an unnecessary full roadmap. Preserve preexisting sources and legacy paths.

## Handoff sample

`Feature ID: M1-F01; milestone: M1; source revision: UNKNOWN; produced: milestones/M1-core-runtime/features/M1-F01-lifecycle/test-specification.md; evidence: NOT_RUN; blockers: recorded; suggested next manually invoked skill: devflow-development-tasks.`
