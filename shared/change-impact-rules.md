# Source change impact and revalidation

1. Record the source path, stable ID, previous revision (e.g. Git diff) and new revision. If an earlier revision is unavailable, mark impact `UNKNOWN` rather than inventing a digest.
2. Identify direct `source_refs`, `depends_on`, requirement IDs, design interfaces, task references, test scenarios, code modules and verification records affected by the changed source. Search relevant repo documents; inspect indirect dependencies manually.
3. Classify each candidate as `NON_BREAKING`, `POSSIBLY_BREAKING`, `BREAKING` or `UNKNOWN`; record why and who owns review.
4. Mark affected project-owned documents `STALE` or `IN_REVIEW` with a short impact table: source, dependent file/ID, change class, required updates, reviewer, status. Preserve prior approved rationale and executed evidence as historical records.
5. Update impacted contracts and rerun relevant host/CI checks. Capture revision, environment, command, exit code, timestamps and evidence path.
6. Only an authorized reviewer can restore approval. A complete manual review may conclude that a given dependent is unaffected; record its rationale.

No automatic dependency graph or invalidation engine ships in this kit. Structural validator findings do not prove all dependents were found.

For canonical cross-skill ID, evidence, change-impact and resume rules, see [engineering integrity](engineering-integrity.md).

For a proposed specification change, identify `ADDED`, `MODIFIED`, `REMOVED` and `RENAMED` requirements/ACs, their before/after canonical pointers, impacted designs, code and tests, and unknown edges. Keep this analysis within the existing work artifact (optional `change_assessment`), not a parallel `changes/` tree. Missing impact edges remain unresolved; structural checks do not determine semantic equivalence.
