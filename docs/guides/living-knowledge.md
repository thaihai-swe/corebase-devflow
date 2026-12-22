# Keeping engineering knowledge current

Ask `devflow-system-knowledge` to identify which documents and conventions depend on a changed source, for example `src/orders.py`. The skill reviews references; it does not rewrite requirements or approve a decision.

## Decide where knowledge belongs

Start with [Foundation](../reference/target-project-structure.md). Use the task headings in `docs/index.md` to find an applicable source, not to decide whether it is approved. Existing indexes are preserved: when adding a topic, review `--template-diff` and merge relevant links yourself.

| Question | Governing record | Keep separate |
|---|---|---|
| Why does the behavior matter? | Product intent and reviewed business rules | Current implementation quirks |
| What must hold? | Approved requirement and applicable constraints | Pending changes in work records |
| Which boundary applies? | Architecture overview and applicable accepted decision | Component flow and state transitions in design |
| How should engineers implement it? | Conventions, code design and testing strategy | Actual code, native schemas and executable checks |
| What was established? | Evidence at a specific revision or deployment | Human acceptance and release decisions |
| What should change next time? | A reviewed lesson with scope and evidence | Session notes, disposable caches and unapproved proposals |

For example, if a requirement says 30 minutes, a test expects 60 and production shows 45, retain all three observations with their revisions. Check configuration and the deployed build. Ask the owner to resolve intent before changing the baseline. Do not vote among sources.

## Grow by capability, not by template count

- Route each requirement ID to one declaration. Split independently maintained capabilities into `docs/requirements/features/` when needed. Link the affected decision and consumers, then follow the [criterion to its evidence](team-adoption.md#review-one-change).
- In a monorepo, map shared responsibilities centrally and link existing service or package guides from the repository map. Inspect relevant local rules and exceptions explicitly. A project `check --docs` is not proof that every module guide was scanned.
- If customers need documentation, separate tutorials, task guides, explanations and reference in the existing publishing system. Link generated API references to the native contract.
- If the **product** uses AI, identify model limits, approved data sources, evaluations, fallback behavior and monitoring in the relevant design and operations records. Using an AI coding host alone does not require model documentation.

Use `check --docs --knowledge-map` for declared relationships and drift, and `impact analyze` for scoped work references. Both are derived views, not inventories of every dependency. Inspect missing links and actual consumers before concluding a change is safe.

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
