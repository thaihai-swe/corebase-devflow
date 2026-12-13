---
name: devflow-quality-release
description: Assess product release readiness from verified software, compatibility and operational evidence.
---

# devflow-quality-release

- **Owns:** `artifacts/releases/{release-id-and-name}/release-readiness.md`, `artifacts/milestones/{milestone-id-and-name}/milestone-verification.md` · **Avoid:** Do not deploy, publish, automatically run a release, or substitute for authorized sign-off.
- **Entry:** Run `corebase-devflow check --work-id ID` (machine contract: `references/contract.json`). Follow `.corebase-devflow/shared/policies/core-protocol.md`.
- **Steps & output:** Follow `references/procedure.md` using `templates/milestone-verification.md`, `templates/release-readiness.md`. Validate against `## Acceptance checklist`.
- **Manual next:** none.
