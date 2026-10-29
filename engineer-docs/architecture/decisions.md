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

No approval record is implied by this summary. Changes should use a project ADR when governance requires one.
