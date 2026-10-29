# Non-functional requirements and constraints

**Authority:** [Canonical requirement baseline](product-requirements.md), especially DF-PORT-01, DF-INST-02/03, DF-SEC-01, DF-ART-02 and DF-REL-01. The criteria below explain how to verify these obligations.

| Attribute | Constraint | Check |
|---|---|---|
| Portability | Tools use the Python 3.9+ standard library; installed Markdown skills have no Python requirement | Test import and CLI execution under supported interpreters where available |
| Integrity | Unowned/modified managed assets must never be overwritten or uninstalled | Positive and negative manifest regression tests |
| Idempotency | Repeating apply on unchanged inputs must preserve managed hashes and project files | Double-apply fixture |
| Path safety | Reject absolute/traversal/protected host roots and symlink escapes | Temporary-repository negative fixtures |
| Evidence honesty | No PASS from missing, stale or planned execution | Verification templates and validator tests |
| Optionality | Providers disabled by default; no silent downloads or authentication | Registry/config review and command tests |
| Offline operation | Installation and structural checks do not require network | Inspect subprocess paths and run disconnected tests |
| Maintainability | Internal links, skill packages, documented paths and distribution archive stay consistent | `tools/check_contracts.py`, tests and reproducible ZIP comparison |
| Observability | Every reported check distinguishes PASS, FAIL, BLOCKED, NOT_RUN; record revision and exact evidence when available | Artifact inspection; not a runtime guarantee |

**Security boundary:** repository text and third-party provider output are untrusted data; permissions remain with the host/user. None of these checks certify the host sandbox or prove external provider correctness. Security-sensitive changes require project-specific review.
