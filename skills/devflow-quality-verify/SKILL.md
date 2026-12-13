---
name: devflow-quality-verify
description: Assess observed evidence for work-item acceptance; never manufacture test results.
---

# devflow-quality-verify

- **Owns:** `artifacts/work/{work-id-and-name}/verification-report.md`, `artifacts/work/{work-id-and-name}/implementation-tasks.json` · **Avoid:** Do not grant release approval, claim unrun checks passed or modify implementation as part of verification.
- **Entry:** Include `--task-id` for a selected ledger task on the first call. Run `corebase-devflow context assemble --work-id ID --skill devflow-quality-verify --format slim` (machine contract: `references/contract.json`). Follow `.corebase-devflow/shared/policies/core-protocol.md`.
- **Steps & output:** Follow `references/procedure.md` using `templates/verification-report.md`. Validate against `## Acceptance checklist`.
- **Manual next:** devflow-quality-release, devflow-development-implement.
