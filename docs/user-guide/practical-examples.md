# Practical CoreBase DevFlow prompts

These are illustrations, not evidence of completed project work. Use existing project IDs where available. Invoke one skill at a time; each prompt below is a separate manual request, not a chain authorization.

## Standalone feature

**Specify:** “Use `devflow-engineering-specify` for FEAT-001 session timeout. Read existing code, tests, and applicable requirements. Create `artifacts/FEAT-001-session-timeout/requirements.md` with measurable ACs and edge cases. If no applicable project SRS exists, do not invent one or a milestone as a prerequisite. Do not create later-stage placeholders.”

**Design:** “Use `devflow-engineering-design` for FEAT-001. Use its requirements and applicable architecture/current code to create technical-design.md in its work folder.”

**Tests:** “Use `devflow-engineering-tests` for FEAT-001. Map ACs to positive, negative, boundary, and regression scenarios in test-specification.md. Planned tests remain NOT_RUN.”

**Tasks:** “Use `devflow-development-tasks` for FEAT-001. Create bounded tasks with AC/test links in implementation-tasks.md.”

**Implement:** “Use `devflow-development-implement` for authorized FEAT-001 tasks. Edit applicable code, run permitted checks, and record actual commands, revisions, results, and blockers in implementation-record.md.”

**Verify:** “Use `devflow-quality-verify` for FEAT-001. Check each AC against current executed evidence and write verification-report.md. Separate missing/stale evidence from PASS and reviewer approval.”

Use the shortest safe flow for the risk. Reuse valid existing inputs instead of requiring all example stages for every change.

## Standalone defect or enhancement

“Use `devflow-engineering-specify` for BUG-001 session expiry. Record the behavior delta, reproduction, and regression criteria in `artifacts/BUG-001-session-expiry/requirements.md`. Preserve existing project IDs and approved sources. Do not create a maintenance milestone.” Use `EN-001` for an independently identified enhancement or enabler when consistent with project conventions.

## Optional milestone and independent release

**Plan:** “Use `devflow-planning-milestone` for M1 core runtime. Create `artifacts/milestones/M1-core-runtime/milestone-plan.md` with references to FEAT-001 and BUG-001 canonical work paths and dependencies. Create scoped milestone requirements only if needed. Do not move work folders or generate their engineering placeholders.”

**Milestone assessment:** “Use `devflow-quality-release` for M1 milestone verification. Reconcile required work reports and cross-work integration evidence into milestone-verification.md. Do not infer release approval.”

**Release assessment:** “Use `devflow-quality-release` for R1 first release. Assess selected work and integration evidence in `artifacts/releases/R1-first-release/release-readiness.md`. Do not require a milestone or claim authorized release approval.”

## Handoff sample

`Work ID: FEAT-001; milestone: none; source revision: UNKNOWN; produced: artifacts/FEAT-001-session-timeout/test-specification.md; evidence: NOT_RUN; blockers: recorded; suggested next manually invoked skill: devflow-development-tasks.`
