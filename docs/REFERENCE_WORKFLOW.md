# Vertical slice: M04-S01

This example illustrates the engineering contract without inventing tool-execution code:

1. Project has `docs/requirements/M04-S01.md` and approved `docs/architecture/kernel.md`.
2. Select `specharness-specify`, scope `M04-S01`. Context compiler must include those two sources or return `CONTEXT_INCOMPLETE`.
3. Draft `docs/specifications/M04-S01.md` with exact fields/validation/errors/AC references. This is `DRAFT`, not approved.
4. An authorized reviewer explicitly approves (external to this reference CLI).
5. Use `specharness-design`, `specharness-tests`, `specharness-tasks`, then `specharness-implement`.
6. Real tests produce evidence with command, exit code, revision and output reference. The `specharness-verify` owner checks the evidence and source linkage.
7. The step gate blocks if tests are NOT_RUN, any required doc stale, or approval missing. Milestone gate aggregates *verified step acceptance* plus integration evidence.
8. If the source requirement changes, invalidate affected design, test plans, task references and earlier review evidence.

The local demo intentionally creates a blocked verification result so no success is fabricated.
