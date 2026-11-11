# Identifier and linkage rules

Use stable IDs, not slugs or filenames, as primary references. New delivery examples: `M1`, `M1-MR-001`, `M1-F01`, `M1-F02`, `REQ-001`, `AC-M1-F01-01`, `TEST-M1-F01-001`, `TASK-M1-F01-001`, `ADR-004`, `NFR-005` and `GOAL-001`.

- `M*-F*` is the milestone-sized feature/deliverable ID. Each belongs to one canonical milestone directory. `type: enabler|defect|verification` uses the **same** work-item structure as `type: feature`.
- Project-wide `REQ-*` is defined once in the SRS; `MR-*` allocates its milestone scope; a feature links to the requirement rather than copying its text. Feature acceptance `AC-*` maps to planned `TEST-*`, implementation `TASK-*`, and actual evidence with revisions.
- Preserve existing canonical IDs; legacy `M*-S*` and `FEAT-*` must remain historical aliases during explicit authorized migration. Never silently renumber approved references or promote a step into a new feature without reviewing its scope.
- A requirement may be implemented by several features and a feature may satisfy several requirements. Do not assert one-to-one cardinality. Approval/proposal and measured facts must be distinguished.
