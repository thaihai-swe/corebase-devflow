---
name: devflow-engineering-design
description: On explicit request, design how to implement a work item.
---

Record implementation decisions in `artifacts/work/{work-id-and-name}/technical-design.md`.

**Requires:** Accepted work requirements, acceptance criteria and applicable architecture constraints.

1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. Run `corebase-devflow context assemble --work-id ID --skill devflow-engineering-design`.
3. Follow `references/procedure.md`. Use `templates/technical-design.md`.

**Limits:** Do not edit code, replace system architecture or silently resolve ambiguity.

**Example:** “Design retry handling.” Map duplicate requests to state transitions and error responses.

**Recovery:** If signatures conflict, validate the installed API and flag incompatible callers.
