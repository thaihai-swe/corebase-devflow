# Identifier and linkage rules

Use stable IDs, not slugs or filenames, as primary references. New work examples: `FEAT-001`, `BUG-001`, `EN-001`. Other examples: `M1`, `M1-MR-001`, `REQ-001`, `AC-001`, `TEST-001`, `TASK-001`, `ADR-004`, `NFR-005`, `GOAL-001`.

- New work IDs are independent of milestones. Allocate unused IDs in each project-wide FEAT/BUG/EN namespace for features, defects and enablers. Each uses the same work-item structure at `artifacts/{work-id-and-name}/`; slug or allocation changes do not change the ID.
- Preserve every existing canonical ID, including `M1-F01`, `M*-S*` and existing `FEAT-*`. Do not demote existing IDs to aliases, silently renumber approved references or reinterpret scope during migration. Record aliases/pointers only through explicit authorized reconciliation.
- Project-wide `REQ-*` stays in its authoritative governing source when applicable. Optional local milestone `MR-*` records allocate scope by work ID/path; they do not author work requirements. Standalone work links to its explicit objective and explains inapplicable parent requirement links.
- Work FR/NFR and `AC-*` are authored in `requirements.md` by engineering-specify. Link ACs to planned `TEST-*`, implementation `TASK-*` and actual evidence with revisions. AC/test/task IDs are unique within the work item; qualify cross-work references with the work ID and path.
- Requirements, work items and milestones can have many-to-many links. Do not assume one-to-one cardinality or require milestone membership. Distinguish proposals, approval and measured facts.
