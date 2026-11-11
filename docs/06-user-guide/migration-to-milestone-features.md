# Migrating existing DevFlow projects to milestone features

The vNext installer deliberately **does not** merge or move historical `development-steps/`, `artifacts/` or their approved content. Existing records are project-owned.

1. Inventory existing milestones, steps, feature specs, identifiers, approvals, implementation tasks and actual verification evidence. Preserve content and capture source revision/digest.
2. Propose a mapping of historical steps to milestone-sized independently verifiable features (`M*-F*`); multiple steps may contribute to one feature, and one step may touch more than one feature. Preserve the original IDs as historical references.
3. Obtain explicit owner/reviewer approval of the mapping and the chosen canonical milestone paths. Never infer that an approved step implies an approved feature.
4. Using explicitly invoked skills, create a milestone plan and one `feature.md` per chosen feature, with planning-owned and spec-owned sections. Reconcile historical material into those sections and retain links/provenance to old files.
5. Check all links and requirements, acceptance criteria, planned tests, implementation records, integration checks, approvals and statuses before deeming new records canonical. Only then decide whether to archive legacy files; the installer itself will not remove them.

For a greenfield project no migration is required: start with `docs/` and `milestones/`.
