---
name: devflow-architecture-decision
description: On explicit request, record or revisit an architecture decision.
---

Compare alternatives and record their consequences in `docs/architecture/decisions/{work_id}.md`.

**Requires:** A decision question, governing constraints and any ADR being amended or replaced.

1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. Run `corebase-devflow context get --file docs/architecture/overview.md --outline`.
3. Follow `references/procedure.md`. Use `templates/architecture-decision.md` for options, rationale and status.

**Limits:** Preserve accepted ADR history. A recommendation is not approval.

**Example:** “Compare a queue with synchronous delivery for retries.” Document both options against the same latency and reliability targets.

**Recovery:** If constraints conflict, validate their sources with the decision owner. Leave the choice open until resolved.
