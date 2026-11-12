# Current architectural decisions

| Decision | Rationale | Consequence |
|---|---|---|
| DD-001 Skills-first, no runtime | Use existing coding hosts; avoid duplicate execution layers | No automated workflow transition engine |
| DD-002 Project documents are authoritative | Keep portability and human reviewability | Source freshness tracked by references and human/CI review |
| DD-003 Package/project dual-state separation | Permit safe upgrades and uninstall | Ownership manifest covers only installed skills/shared assets |
| DD-004 Scenario planning before implementation | Prevent untested acceptance claims | Test plans remain NOT_RUN until executed |
| DD-005 Explicit evidence and approvals | Prevent hallucinated completion | CI/reviewer gates outside skill execution |
| DD-006 Optional provider integrations | Avoid mandatory dependencies | Host/user must approve and verify providers |
| DD-007 Python 3.9+ stdlib tooling only | Simple maintainability | No hosted service or complex dependency tree |
| AD-01 | One skill runs per explicit user invocation, including end-to-end requests | No automatic skill selection or chaining |
| AD-02 | Host owns model, context window, tools, permissions | No DevFlow agent runtime |
| AD-03 | Adopter repository owns project records and evidence | Contracts are kit-owned, deliverables project-owned |
| AD-04 | Keep instruction trust separate from engineering source authority | Conflicts reported instead of silently resolved |
| AD-05 | Progressive context loading with mandatory source priority | No eager repository-wide ingestion; scoped standards and vocabulary only |
| AD-06 | Continuity preserved in existing artifacts/handoffs | No shadow memory database; resumption records source snapshot and recheck state |
| AD-07 | Validators prove only declared structural checks | No inferred tests, approvals or security certification |
| AD-08 | Keep 16 IDs, installer ownership, Python 3.9 stdlib | Small backwards-compatible expansion |

The context-aware harness remains user-controlled, not a self-directed agent framework. Host-specific invocation policies require separate behavior checks. No approval record is implied by this summary. Changes should use a project ADR when governance requires one.
