# Source change impact and revalidation

1. Record the source path, stable ID, previous revision (e.g. Git diff) and new revision. If an earlier revision is unavailable, mark impact `UNKNOWN` rather than inventing a digest.
2. Identify direct `source_refs`, `depends_on`, requirement IDs, design interfaces, task references, test scenarios, code modules and verification records affected by the changed source. Search relevant repo documents; inspect indirect dependencies manually.
3. Classify each candidate as `NON_BREAKING`, `POSSIBLY_BREAKING`, `BREAKING` or `UNKNOWN`; record why and who owns review.
4. Mark affected project-owned documents `STALE` or `IN_REVIEW` with a short impact table: source, dependent file/ID, change class, required updates, reviewer, status. Preserve prior approved rationale and executed evidence as historical records.
5. Update impacted contracts and rerun relevant host/CI checks. Capture revision, environment, command, exit code, timestamps and evidence path.
6. Only an authorized reviewer can restore approval. A complete manual review may conclude that a given dependent is unaffected; record its rationale.

Explicit task commands validate the declared dependency graph and invalidate affected task assumptions during plan revisions and rework. There is no background or repository-wide invalidation engine. Structural findings do not prove all undeclared dependents were found.

For canonical cross-skill ID, evidence, change-impact and resume rules, see [engineering integrity](engineering-integrity.md).

For a proposed specification change, identify `ADDED`, `MODIFIED`, `REMOVED` and `RENAMED` requirements/ACs, their before/after canonical pointers, impacted designs, code and tests, and unknown edges. Keep this analysis within the existing work artifact (optional `change_assessment`), not a parallel `changes/` tree. Missing impact edges remain unresolved; structural checks do not determine semantic equivalence.

## Deterministic read-only analysis

Use `corebase-devflow impact analyze --work-id ID` with explicit changed paths/IDs or a real `--base-revision`. The runtime uses canonical task dependencies, scope prefixes, AC/test references, declared work sources and evidence references. Same-line document associations are labelled structural; missing or ambiguous definitions remain uncertain. It traverses explicit relationships to a bounded depth and returns direct/transitive findings, source digests, stale evidence and candidate reinspection, test and verification actions. It does not determine semantic equivalence, complete code call graphs or undeclared cross-work relationships.

Classifications retain NON_BREAKING, POSSIBLY_BREAKING, BREAKING and UNKNOWN. Automated structural analysis conservatively emits UNKNOWN without a previous revision, or POSSIBLY_BREAKING with a real comparison. Stronger compatibility conclusions require an evidenced human/engineering assessment. A changed complete task file conservatively affects its task definitions; selected-field changes still require review. No prior revision, reviewer assignment or approval is fabricated. Use existing authorized task lifecycle operations for any resulting invalidation or revision. An impact report never mutates artifacts or executes suggested checks.

Run `corebase-devflow impact analyze --help` for supported arguments. Impact output is ephemeral; retain a bounded finding in the existing work artifact only when needed for handoff.

### Living requirements

For declared SRS changes, preserve exact prior and proposed requirement declarations and the observed base fingerprint in the current work record. `workflow delta-preview` is a structural proposal check, not a complete dependency graph. Use affected file/requirement IDs with the existing `impact analyze` and independently examine unknown relationships. Only the authorized SRS-maintaining workflow or project maintainer may reconcile the current baseline after review and verification. Historical work deltas remain evidence of the proposal rather than competing current specifications.
