# Keeping engineering knowledge current

Ask `devflow-system-knowledge` to identify which documents and conventions depend on a changed source, for example `src/orders.py`. The skill reviews references; it does not rewrite requirements or approve a decision.

## Author: connect a claim to evidence

In an adopter document, record the project-relative source and the full observed digest from source retrieval. Example shape (replace the illustrative digest before use):

```yaml
sources:
  - path: src/orders.py
    sha256: sha256:0000000000000000000000000000000000000000000000000000000000000000
```

Link the owning requirement and decision in the body. Give each reusable rule a unique row in the Standards Index of the project's conventions document. For example:

```text
| ORD-01 | src/orders/, tests/orders/ | docs/architecture/orders.md | src/orders/create.py | PROPOSED | UNKNOWN | API change |
```

Use exact paths, trailing-slash directory prefixes or `*`. An exemplar shows an implementation, not a requirement. Check exceptions and supersession with the owner before applying a rule.

## Reviewer: handle drift

1. Locate incoming source edges and inspect the changed behavior against approved intent. Missing or unreadable sources are not confirmation. A matching hash proves byte identity only.
2. For a changed order validation rule, distinguish an implementation regression from an approved contract change. If unresolved, record both references and ask the owner; do not simply replace the hash.
3. Propose a correction to the owner of each affected document. Preserve decision rationale and superseded pointers. After authorized edits, record the reviewed revision, log the change and recheck affected tests and claims.

## Skill reply example

- **Outcome:** devflow-system-knowledge / ORD-01 / PARTIAL
- **Changes:** None; read-only review.
- **Verification:** Source changed; behavioral tests NOT_RUN.
- **Remaining:** Owner decision needed on the intended validation rule. NOT_APPROVED.
- **Next:** Ask the API owner to confirm the contract; no skill invoked.

See [runtime reference](../reference/cli-and-api.md#knowledge-and-recovery) for limits and [context selection](context-and-memory.md) for retrieval.

## From correction to prevention

Keep one-off fixes in the work record. For a reusable correction, explicitly select `devflow-system-knowledge`. Use the existing knowledge record with a `type: KnowledgeRecord` header and source path/digest, and document evidence for each observed opportunity. Example:

```markdown
## Correction follow-up
| Cue | Scope | Proposed prevention | Owner | Repeats | Opportunities |
|---|---|---|---|---|---|
| Cancellation retries | services/orders/ | Check stock after replay | Orders team | 1 | 3 |
```

Run `check --docs --knowledge-map --scope-path services/orders/cancel.py`. Counts are reviewer observations, not inferred telemetry. Zero opportunities means no measurement. A repeated defect, missing review or stale source calls for owner reassessment. `INSPECT_SOURCE` means inspect current evidence, never execute a rule. Changing a convention or adding tests requires separate authorization.

## Team standards

For a team-specific standards index, use `docs/project/teams/orders/conventions.md` with `team: orders` in frontmatter and the same seven-column Standards Index as the project conventions. Use the same team field on scoped memory records. Leave project-wide rules untagged. Run `check --docs --knowledge-map --team orders --scope-path services/orders/cancel.py`. The graph includes untagged and selected-team documents. Duplicate standard IDs require reconciliation, not team precedence. This filter is for relevance, **not access control**: repository files and structural validation findings remain visible. Omit the team filter for a cross-team review.
