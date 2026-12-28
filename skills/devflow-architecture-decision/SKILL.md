---
name: devflow-architecture-decision
description: Use when explicitly asked to record or revisit an architecture decision.
metadata:
  author: CoreBase DevFlow maintainers
  tags: [architecture, adr]
---

# devflow-architecture-decision

## Purpose
Compare alternatives and record their consequences in `docs/architecture/decisions/{work_id}.md`.

## Prerequisites
A decision question, governing constraints and any ADR being amended or replaced.

## Instructions
1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. Run `corebase-devflow context get --file docs/architecture/overview.md --outline`.
3. Follow `references/procedure.md`. Use `templates/architecture-decision.md` as the template for options, rationale and status.

## Limitations
Preserve accepted ADR history. A recommendation is not approval.

## Examples
“Compare a queue with synchronous delivery for retries.” Document both options against the same latency and reliability targets.

## Troubleshooting
If constraints conflict, validate their sources with the decision owner. Leave the choice open until resolved.
