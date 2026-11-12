# Migrating existing projects to artifact-first work

This guide retains its historical filename for existing links. Migration is explicit and optional. The installer does not move, merge, rename, or delete existing root `milestones/`, legacy `development-steps/`, or existing `artifacts/` content. Artifact content is not inherently legacy; valid canonical records can stay where they are.

1. Inventory existing work, milestones, steps, requirements, IDs, approvals, tasks, and actual evidence. Capture canonical paths and source revisions or digests. Identify conflicts without treating one directory as automatically authoritative.
2. Propose a mapping only where reconciliation is necessary. The new default work root is `artifacts/{work-id-and-name}/` with `requirements.md` and applicable engineering records. Preserve established IDs, including `M1-F01` or other older schemes; do not renumber historical work to `FEAT-001`, `BUG-001`, or `EN-001` solely for consistency.
3. Obtain explicit owner/reviewer approval before moving, merging, archiving, or changing canonical records. Prior stage approval is not approval of a new requirement, milestone, or release.
4. Use separately invoked skills to reconcile only the authorized records. Preserve provenance, source links, IDs, and evidence states. Do not create empty records for unperformed stages or copy a stage status as new execution evidence.
5. If milestone coordination is useful, create an optional plan under `artifacts/milestones/{milestone-id-and-name}/` that references canonical work paths. Do not relocate work folders or make milestone membership part of work identity. Keep existing root milestone paths when authoritative unless migration is approved.
6. Keep release readiness independent under `artifacts/releases/{release-id-and-name}/release-readiness.md` for new assessments. Link applicable work and milestone evidence; neither a milestone nor a migration is required for release assessment.
7. Verify links, requirements/AC/test mappings, approvals, revisions, and evidence freshness before accepting reconciled records as canonical. Retain old records until archival is explicitly authorized.

For new projects, installation starts with project `docs/` knowledge starters and empty `artifacts/`. Begin standalone work with an explicitly invoked specify skill. An applicable existing project SRS is an input; a new project SRS or milestone must not be invented as a prerequisite.
