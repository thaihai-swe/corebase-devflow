---
name: devflow-system-maintain
description: On explicit request, diagnose or maintain the DevFlow kit.
---

Check skill triggers, ownership and portability. Record findings in `docs/project/maintenance/{work_id}/skill-diagnostics.md`.

**Requires:** Maintenance request, affected skill or tool and current contracts for governed changes.

1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. Installed project: `corebase-devflow doctor`. Source kit: `PYTHONPATH=runtime python3 -m devflow_runtime.validators.contracts`.
3. Follow `references/procedure.md`. Use `templates/skill-diagnostics.md` for reproduction, impact and repair options.

**Limits:** Do not change the adopter application or edit managed installations as source.

**Example:** “Diagnose a missing skill after upgrade.” Compare the host layout with the installer manifest.

**Recovery:** If digest validation fails, identify local edits and report recovery options before any repair.
