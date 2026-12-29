---
name: devflow-quality-release
description: On explicit request, assess release readiness and closure evidence.
---

Assess compatibility, operational risk and verification evidence for a release candidate.

**Requires:** Release scope and work verification reports. Named milestone closure also needs its plan and integration evidence.

1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. Run `corebase-devflow check --work-id ID`.
3. Follow `references/procedure.md`. Use `templates/release-readiness.md` for `artifacts/releases/{release-id-and-name}/release-readiness.md`. Only for requested milestone closure, use `templates/milestone-verification.md` for `artifacts/milestones/{milestone-id-and-name}/milestone-verification.md`.

**Limits:** Advisory only. Never execute a release, deploy, publish or substitute for authorized sign-off.

**Example:** “Assess the migration release.” Check the candidate revision against rollback rehearsal evidence and list unresolved risks.

**Recovery:** If validation evidence is missing, retain `NOT_RUN` for unexecuted checks and flag the gap to the decision owner.
