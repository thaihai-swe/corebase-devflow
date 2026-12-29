---
name: devflow-quality-verify
description: On explicit request, independently verify work acceptance.
---

Assess specification and engineering in `artifacts/work/{work-id-and-name}/verification-report.md`.

**Requires:** Acceptance criteria, change and evidence. Code review requires OCR JSON delegation and Git >= 2.41.

1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. Run `corebase-devflow context assemble --work-id ID --skill devflow-quality-verify` with `--check`. For a ledger task, include `--task-id TASK_ID` on this first call.
3. Follow `references/procedure.md`. Use `templates/verification-report.md` first. In an existing `implementation-tasks.json`, update only verification fields.

**Limits:** No code changes, self-review, inferred passes or release approval.

**Example:** “Verify retries.” Check duplicate writes as well as the response.

**Recovery:** If revision validation fails, request evidence for the reviewed snapshot.
