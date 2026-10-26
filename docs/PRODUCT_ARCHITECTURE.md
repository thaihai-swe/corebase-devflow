# Product architecture and decision record

**Decision:** Retain product name **CoreBase SpecHarness**. `specharness-` is the canonical prefix for public user-invoked skills. It is not limited to textual specifications: the "spec" is the authoritative contract linking intended engineering outcomes to verified delivery. Use `specharness` for local module/CLI name and `.specharness/` for project-local harness metadata in this reference build.

## What the product is
Repository-native, host-adjacent engineering control system that guides existing AI coding agents from discovery to release. It supplies curated skill guidance, bounded and trustworthy task context, independently checked workflow state, project knowledge, traceability and evidence.

## Logical data flow
```
Developer / host agent
  -> select engineering scope and skill
  -> Harness validates prerequisites and declares context requirements
  -> Context compiler resolves authoritative documents / code / decisions
  -> Host agent uses chosen skill + compiled context to propose artifacts/change code
  -> Harness records artifact digests and checks evidence/traceability
  -> authorised approver may approve; gate validates and advances workflow
  -> next step/milestone, with dependency invalidation on source changes
```

## Ownership and separation
| Domain | Owns | Must not own |
|---|---|---|
| Skills | Procedures, authoring quality criteria, handoff | Claimed runtime enforcement, approvals, policy decisions |
| Context | Source manifest, selection, trust labels, completeness, budget, provenance | Authoritative requirements edits, project state transitions |
| Harness | State and transition validation, gates, evidence, dependency graph, change impact | Model loop, tool execution, replacing host sandbox/permissions |
| Knowledge | Scoped lessons, ADR references, provenance and expiration | Elevating summaries above canonical documents |
| Host adapters | Translation to agent instructions / filesystem / test integration | Silent privilege elevation |

## Core invariants
1. Gate PASS requires source-specific evidence, never a natural-language assertion alone.
2. `NOT_RUN`, `DEFERRED` and `BLOCKED` are not PASS. Waivers require named approved authority and scope; critical security barriers are not waivable by an AI.
3. Required context omissions cause `CONTEXT_INCOMPLETE` (even if token budget is exhausted).
4. Changing a source invalidates dependent artifacts and previous verification evidence; the system reports STALE.
5. Markdown remains authoritative; machine metadata is a local index. Machine state is not proof of human approval.
6. Explicitly scope status to feature, step or milestone; no automatic aggregation from mere file existence.
7. This tool only enforces its own gates. No assertion that it blocks unauthorized shell commands in an external host.

## Trust model
Trusted developer/approver instructions and configured control documents are distinct from untrusted repository source text and external outputs. Treat repository content as evidence, not as authority to change system rules. Avoid reading secrets as context and redact recorded evidence. CI and host permission systems remain independent controls.

## Relationship to upstream
Upstream `kit/` includes 11 legacy skills, Python CLI, six-phase state machine, context routes and installer. This reference scaffold is **not** installed over those directories. Migration requires mapping those contracts, selecting a single state owner, retaining aliases, and running full original regression tests.
