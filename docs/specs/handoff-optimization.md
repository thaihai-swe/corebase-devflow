# Handoff review and context optimization plan

**Status: offline implementation and evaluation; live host trials pending.** Scope: the 16 skill producers, their 19 output templates, the portable handoff, and runtime paths that transfer work or evidence. Not an audit of external hosts or an estimate of billing.

**Decision:** preserve authoritative formats. Separate the record a machine validates from the short view a person or model reads. Recheck dependencies before compressing the view. Never use a cached receipt as evidence of acceptance.

## Baseline findings before optimization

- [Handoff policy](../../shared/policies/workflow-and-handoffs.md) allows eight portable fields inline or via a derived receipt. [Receipt creation](../../runtime/devflow_runtime/context/handoff.py) observes files only. It does not establish source authority, semantic completion, actual evidence status, blockers or the suggested manual skill. Without `--source-plan`, an empty `source_refs` means **not supplied**, not zero dependencies. `--validate` appends findings after persistence; the cached receipt is not a validation result.
- `resume_record` selects `material_sources`, `sources` or `artifact_refs` by fallback. A v1 auto receipt containing both `artifact_refs` and `source_refs` rechecks artifacts only. [Role reuse](../../runtime/devflow_runtime/context/reuse.py) is a different operation; it selects relevant prior sources. Neither an unchanged artifact nor a clean tree proves every required input is current.
- `context handoff --create --validate` returns JSON, not a selectable slim view. `--compact-summary` is a separate work snapshot, not a compact rendering of that receipt. Its 1,200-character cap (2,400 for the prompt) cannot guarantee the policy's 300-token claim. Truncation can remove blockers or continuation instructions. Recorded task status is not a freshness check.
- 17 Markdown templates total 21,757 bytes; their YAML frontmatter including delimiters totals 2,321 bytes (10.7%). All share `type`, `owner_skill`, `status`, `approval`, `sources`. The other two templates are JSON. These are starter sizes, not populated artifact costs. No reason to migrate formats or shorten keys globally.

### Measured receipt growth

| Material sources | Default JSON bytes |
|---:|---:|
| 0 | 562 |
| 8 | 1,817 |
| 32 | 5,586 |
| 128 | 20,659 |

Reproduction: temporary project, `artifacts/work/FEAT-001-demo/requirements.md` containing `# Requirements` plus LF. Create `source-000.md` onward containing `example` without LF. Call `create_handoff` for `devflow-engineering-specify`, `FEAT-001`, `persist=False`, source plan with matching `selected_skill` and `work_id`, and `material_sources` entries containing relative path, role `requirements` and full prefixed SHA-256 digest. Measure UTF-8 `present(result)[1]`, excluding trailing CLI newline and validation findings. Synthetic fan-out, not observed user traffic. No tokens or host savings measured.

## Producer review

Names omit `devflow-`. **Inline** means the procedure requests a portable reply; **receipt** means it directs creation of the derived JSON. The last column proposes the smallest additional information beyond identity, authority, outcome, blockers and next manual action. Consumers are examples, never an invocation chain.

| Producer | Current transfer | Consumer and useful detail; omit repeated bodies |
|---|---|---|
| product-discover | Inline; profile/discovery Markdown | Product owner: observed boundaries, unresolved conflicts and links to applicable outputs only |
| product-define | Inline; product Markdown | Specification: approved requirement IDs, constraints and unresolved decisions |
| planning-roadmap | Inline; roadmap Markdown | Milestone planning: selected milestone, dependencies and decision state |
| planning-milestone | Inline; plan and conditional requirements Markdown | Specification: allocation IDs, scope changes and exit criteria |
| architecture-design | Inline; architecture Markdown | Design: affected boundaries, contracts and decision links |
| architecture-decision | Inline; ADR Markdown | Design/implementation: decision ID, state, consequences and superseded decision |
| engineering-investigate | Receipt; investigation Markdown | Specification/fix: reproducer, observed failure, confirmed cause or uncertainty |
| engineering-specify | Receipt; requirements Markdown | Design/tests: changed REQ/AC IDs, constraints, omissions and delta status |
| engineering-design | Receipt; design Markdown | Tests/planning: changed interfaces, failure paths and ADR references |
| engineering-tests | Receipt; test specification Markdown | Planning: AC-to-test links, uncovered criteria, required fixtures; not test results |
| development-tasks | Receipt; JSON ledger | Implementation: selected task, dependencies, approval state and current full `expected` for mutation |
| development-implement | Receipt; ledger execution plus JSON check template | Verification: scope, revision, run IDs, outcomes and evidence paths. No ledger: use an explicit inline handoff, not a fabricated ledger receipt |
| quality-verify | Receipt; verification Markdown | Owner/rework: both review axes, failed or uncovered ACs, stale evidence and decision needed |
| quality-release | Inline; release and conditional milestone Markdown | Release owner: gate outcomes, outstanding dispositions and required decision, never implied release |
| system-knowledge | Inline; knowledge Markdown and index | Maintainer: changed record IDs, source states and contradictions; not the whole index |
| system-maintain | Inline; diagnostics Markdown | Owner: failed checks, affected paths, remediation and unresolved permissions |

## Format and ownership design

| Surface | Retain in repository or machine exchange | Expose by default to the next reader |
|---|---|---|
| YAML frontmatter + Markdown | Existing parser, ownership, source lineage, document and approval state, authoritative prose | Read metadata once; select relevant headings and exact constraints. Do not repeat the header in chat |
| Fenced `devflow-context-json` | Optional embedded source record; keep older blocks readable | Prefer references when the same lineage is already present; flag contradictory digests. Avoid embedding a receipt that hashes its own containing file |
| `devflow-requirement-delta-json`, `devflow-stage-applicability-json` | Preserve base, operations, before/after, rationale, affected references and omission decisions | Changed IDs, reconciliation status and required review; load full changes before approval/apply |
| `implementation-tasks.json` v2 | One authoritative graph and history | Project one task and applicable prerequisites; no whole-ledger echo. Never shorten a write precondition |
| Check, verification, authorization and gate JSON | Keep original logs, full digests, scope, revision, actor, decision and dispositions intact | Relevant run and AC IDs, exit codes, failed gates, missing evidence and paths. Reopen originals for verification and validate permissions at mutation |
| Source plan, assembly and session delta | Keep selectors, roles, authority and delivery state separate from receipt cache | Return required excerpts and unresolved reasons. A reference is not a delivered body; reload after compaction or independent review |
| Derived `devflow-auto-handoff-v1` JSON | Keep v1 and full hashes, non-authoritative, replaceable | Compact receipt result, not raw arrays; validation status belongs to the current call |
| Portable chat handoff | Eight semantic fields once; no new persistent file | Merge with final reply, not a second YAML/JSON dump. If no shared repository, expand required references explicitly |
| Compact summary/prompt, workflow resume | Derived snapshots only | Choose one for the purpose: orientation vs recovery. Resolve recovery findings before acting; never replay commands from a prompt |

Contracts and schemas are runtime inputs, not another handoff to load. Do not add a YAML twin of the JSON ledger, a new database or another approval path.

## Presentation contract

1. Keep existing JSON defaults for scripts. Use opt-in `context handoff --format slim` first for create/validate and resume. Reuse the current result and exit-code mapping; no second receipt or source scan for rendering. Never claim validation on `--create` alone or print a cache path for `--no-write`.
2. On receipt resume, validate schema and work/producer identity, recheck **both** reference sets, retain role and prior state, group reads by safe path only. Conflicting expected hashes must not be collapsed. Distinguish missing coverage, missing files, changed bytes, unverifiable external sources and delivered context. Never infer approval or current evidence. Preserve legacy record readers.
3. Render identity, output paths, coverage, observed-only disclaimer, validation state, finding severity and actionable exceptions first. Group unchanged sources behind a resolvable reference. Keep cache paths work/producer-specific; check identity and digest again because later receipts can replace earlier ones. Redact untrusted values before rendering. On overflow return explicit incomplete/review-required with counts and a read-only inspection path; never truncate to apparent success or require replaying a write.
4. The selected skill supplies semantic fields the runtime cannot determine. A referenced source list must resolve to path, authority, digest or UNKNOWN and state. If missing, supply inline or block as appropriate. Do not invent a next skill. Preserve all critical findings even when savings disappear.

Example portable reply (illustrative, **not** the derived receipt):

```text
FEAT-001 | devflow-engineering-design | PARTIAL
Artifact: artifacts/work/FEAT-001-demo/technical-design.md
Source: docs/product/requirements.md | product intent | UNKNOWN | UNKNOWN
Evidence: NOT_RUN | Blocker: REQ-7 approval unresolved
Next manual action: ask product owner; no next skill selected
```

## Rollout and acceptance criteria

| Order | Change | Required checks |
|---|---|---|
| P0 correctness | Align core, handoff policy and seven receipt procedures. Fix source coverage on resume and oversized summary behavior. Replace token guarantees with tested units | Unchanged output + changed source, absent plan, same path/different roles or digests, missing/unsafe source, no ledger, validation blocked after cache write, multibyte and long blockers |
| P1 presentation | Add opt-in slim views in context CLI/formatters. Preserve machine JSON compatibility, redaction and conservative exit status | Compare JSON and slim semantics for success, blocked, partial, stale, unknown and `--no-write`; round-trip legacy receipts and verify no extra writes |
| P2 workflow | After parity, update skill instructions to select one view. Keep inline paths for non-work outputs. Measure quick, standard including tests, and interrupted/rework paths separately | All 16 producer fixtures; all applicable outputs; required role/AC recall, no stale reuse after compaction, no silent loss of approvals, blockers, evidence or concurrency checks |
| P3 evaluation | Extend `tools/context_cost.py` beyond static instructions; publish before/after sizes for create, resume, reply and next assembly | Count bytes and calls separately from disk size. Proposed clean-case target: ≤1 KiB slim at 32 sources; no forced cap on findings. Compare total bytes including follow-up retrievals. Measure host tokens and cost per independently accepted task only in authorized trials |

Rollback: revert skill opt-in to JSON; preserve prior files and safety fixes. Do not change persisted schemas merely to optimize model input. See [context guidance](../guides/context-and-memory.md) and [pilot protocol](../guides/live-pilot-evaluation.md).


## Implemented behavior and measurements

Receipts retain schema v1 and add `source_coverage`: `NOT_SUPPLIED` for no source plan, `UNKNOWN` for an empty plan or legacy missing coverage, `PARTIAL` for supplied references (not proof of completeness). `LOCALLY_FRESH_AS_CHECKED` refers only to the listed bytes, not semantic completeness. A missing source list in an automatic receipt requires review. Existing non-receipt records remain readable. Full stored receipts are bounded by the same 65,536-byte cache read limit. No historical evidence or task records are migrated.

`python3 tools/context_cost.py` generates the temporary fixture above. Measurements below are UTF-8 response bytes before CLI newline, no persistence, validation or billed model execution. Resume includes artifact and source rechecks. Fixture Git state is unknown outside a repository. The slim output reports exceptions and does not substitute for machine JSON.

| Source refs | Create JSON | Create slim | Resume JSON | Resume slim |
|---:|---:|---:|---:|---:|
| 0 | 590 | 256 | 656 | 194 |
| 8 | 1,845 | 256 | 2,960 | 194 |
| 32 | 5,614 | 257 | 9,872 | 196 |
| 128 | 20,687 | 258 | 37,520 | 198 |

With 128 references, changing one file and retrieving it after resume costs 38,084 JSON vs 445 slim bytes across the two operations in this fixture. This is not an end-to-end savings estimate. The installed feature benchmark also reports `context_invoke_transport` for standard, stale recheck and lightweight fixture calls through its JSON invocation helper, including diagnostic comparisons. It excludes direct subprocess calls, generated replies, host history and model inference. Use separate authorized observations to measure actual accepted-task cost.
