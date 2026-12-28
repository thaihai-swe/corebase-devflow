---
name: devflow-quality-release
description: Use when explicitly asked to assess release readiness and closure evidence.
metadata:
  author: CoreBase DevFlow maintainers
  tags: [release, readiness]
---

# devflow-quality-release

## Purpose
Assess compatibility, operational risk and verification evidence for a release candidate.

## Prerequisites
Release scope and work verification reports. Named milestone closure also needs its plan and integration evidence.

## Instructions
1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. Run `corebase-devflow check --work-id ID`.
3. Follow `references/procedure.md`. Use the `templates/release-readiness.md` template for `artifacts/releases/{release-id-and-name}/release-readiness.md`. Only for requested milestone closure, use `templates/milestone-verification.md` for `artifacts/milestones/{milestone-id-and-name}/milestone-verification.md`.

## Limitations
Advisory only. Never execute a release, deploy, publish or substitute for authorized sign-off.

## Examples
“Assess the migration release.” Check the candidate revision against rollback rehearsal evidence and list unresolved risks.

## Troubleshooting
If validation evidence is missing, retain `NOT_RUN` for unexecuted checks and flag the gap to the decision owner.
