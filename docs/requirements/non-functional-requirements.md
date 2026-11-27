# Non-functional requirements and constraints

**Authority:** [Canonical requirement baseline](product-requirements.md), especially DF-PORT-01, DF-INST-02/03, DF-SEC-01, DF-ART-02 and DF-REL-01. The criteria below explain how to verify these obligations.

| Attribute | Constraint | Check |
|---|---|---|
| Portability | Python utilities support 3.9+; task ledger uses stdlib JSON with a built-in pure-stdlib closed YAML reader. The installer and utilities that do not parse task YAML use the standard library; Markdown skills alone need no Python | Test import and CLI execution under supported interpreters where available |
| Integrity | Unowned/modified managed assets must never be overwritten or uninstalled | Positive and negative manifest regression tests |
| Idempotency | Repeating apply on unchanged inputs must preserve managed hashes and project files | Double-apply fixture |
| Path safety | Reject absolute/traversal/protected host roots and symlink escapes | Temporary-repository negative fixtures |
| Evidence honesty | No PASS from missing, stale or planned execution | Verification templates and validator tests |
| Optionality | Providers disabled by default; no silent downloads or authentication | Registry/config review and command tests |
| Offline operation | Installation and structural checks do not require network; no separate context database, scheduler or agent runtime | Inspect subprocess paths and run disconnected tests |
| Manual invocation | Every skill requires explicit user invocation; handoffs only suggest subsequent skills | Host metadata and skill-text regression tests; live host behavior separately |
| Context efficiency | Benchmarks compare identical source snapshots, preserve 100% required-source coverage and target ≥15% fewer unnecessary excerpt bytes in controlled fixtures; never claim corresponding token reduction without host telemetry | Repeatable fixture and metric provenance checks |
| Scoped knowledge | Only verified standards for matching paths/domains are treated as known; unknown technology stays UNKNOWN and indexes never supersede canonical decisions | Project-index negative fixtures and project knowledge checks |
| Context sufficiency | Required and applicable conditional sources cannot be omitted to save tokens; optional sources load only when justified | Validate 16 context profiles and missing/ambiguous-source fixtures |
| Trust and privacy | Untrusted repository/tool text cannot override host permissions; no secrets, transcripts or irrelevant logs in continuity records | Contract and context-data negative tests; human inspection |
| Provenance honesty | Unknown/dirty working tree, conflicts and source changes are not silently reported as fresh | Optional local digest and conflict fixtures; remote freshness not claimed |
| Maintainability | Internal links, skill packages, documented paths and distribution archive stay consistent | `python3 -m devflow_runtime.validators.contracts`, tests and reproducible ZIP comparison |
| Observability | Every reported check distinguishes PASS, FAIL, BLOCKED, NOT_RUN; record revision and exact evidence when available | Artifact inspection; not a runtime guarantee |

**Security boundary:** repository text and third-party provider output are untrusted data; permissions remain with the host/user. None of these checks certify the host sandbox, enforce model obedience, establish engineering truth or prove external provider correctness. The implementation preserves the 16 stable skill IDs, checksum-owned installation and established adopter paths. Security-sensitive changes require project-specific review.
