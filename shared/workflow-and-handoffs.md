# Unified workflow and handoffs

Recommended path: init → discover → product-define → architecture-design → optional roadmap/milestone → specify → design → tests → tasks → implement → verify → optional release. This is **not an enforced state machine**: start at any skill with suitable inputs. Architecture-decision, system-knowledge, and system-maintain are supporting skills.

## Required per-skill operating contract
1. Inspect canonical sources with [`context-selection.md`](context-selection.md); state scope, permissions and missing dependencies.
2. Produce only the stage-owned artifact; preserve project naming, requirement IDs and ownership.
3. Include stable `work_id`, source revisions/links, artifact status, review owner, unresolved assumptions and any approvals **actually granted**.
4. Record `NOT_RUN` for unexecuted checks; no test outcome without observed execution evidence.
5. List impacted downstream artifacts when upstream sources changed, using [`change-impact-rules.md`](change-impact-rules.md).
6. Report the exact deliverable path, next recommended skill and unresolved gate conditions.

## Portable handoff record
Each skill output should end with these fields (a table, YAML/frontmatter or section is acceptable):

| Field | Required meaning |
|---|---|
| Work ID / scope | Existing stable ID and selected boundary; no invented parent |
| Producing skill / artifact | The exact `devflow-*` skill and project-owned output path |
| Source refs / revision | Canonical source paths, IDs and known commit/revision |
| Document status | DRAFT, IN_REVIEW, APPROVED, BLOCKED, STALE or SUPERSEDED; no inferred approval |
| Evidence status | PASS, FAIL, BLOCKED, NOT_RUN, DEFERRED or WAIVED per check |
| Decisions / approvals | Recorded approving authority or `NOT_APPROVED` / `UNKNOWN` |
| Changed / impacted paths | Exact files, dependent IDs, stale evidence needing revalidation |
| Blockers / assumptions | Explicit owner, unknown facts and required resolutions |
| Next skill / acceptance conditions | Recommended next stage, required inputs, outstanding checks |

A written handoff is not a permission grant. No scheduler or engine invokes the next skill automatically; the host/user decides.

For canonical cross-skill ID, evidence, change-impact and resume rules, see [engineering integrity](engineering-integrity.md).

## Scope-adaptive stage selection (normative)

Before selecting a skill, classify the request as **new feature**, **bounded bug fix**, **architecture change**, **milestone integration**, or **release check**. Select only affected stages, but preserve acceptance tests, security decisions, provenance and independent verification. A shortcut reduces ceremony; it never waives a mandatory gate.

| Work category | Entry stage | Required follow-through |
|---|---|---|
| New feature | engineering-specify | design, tests, tasks, implement, verify |
| Bounded bug fix | engineering-tests for observed regression; specify if AC missing | implement and verify; record affected design/requirements |
| Architecture change | architecture-decision | design + impact analysis, affected tests, verify |
| Milestone integration | planning-milestone | dependent step cycles plus integration verification |
| Release check | quality-verify | quality-release with authorized decision |

## Resume and change control (normative)

On resume, inspect current Git revision, task and evidence states, upstream sources, changed source hashes where available, and pending human decisions. When an authoritative source changes, mark impacted dependent evidence `STALE` pending revalidation; never convert earlier PASS into a current PASS by copying it. Rework only affected stages and record the change impact. If source revision cannot be determined, report `UNKNOWN` and block unsupported freshness claims.

## Handoff entry/exit check

Every producing skill must state (a) the exact input files and IDs inspected; (b) output filename and owning skill; (c) structured requirements/tests/tasks references; (d) evidence state and missing tools; (e) unresolved security/approval gates; (f) explicit next owner. Consumers must refuse missing required inputs rather than invent them.
