# Documentation audit and reconciliation

## Source inventory

The supplied ZIP contained sixteen `skills/specharness-*/` packages and the Python modules under `specharness/`. It included `README.md`, `AGENTS.md`, root `shared/` standards, and multiple overlapping architecture drafts in `docs/`.

## Reconciliations

| Finding | Action |
|---|---|
| README referenced missing `docs/PRODUCT_SCOPE.md` | Replaced links with `01-product/` canonical scope |
| README referenced missing `docs/M0_TO_M10_PLAN.md` | M0–M10 remains a proposed maturity roadmap, now explicitly documented in release plan |
| Redundant architecture/boundary draft documents | Retained under `docs/reference-legacy/`; canonical architecture lives under `03-architecture/` |
| Old PNG visualization and zero-byte `architecture` placeholder | Removed from clean distributable; replaced by maintained Mermaid `*.source.md` diagrams |
| macOS metadata and `.git` inside uploaded ZIP | Excluded from distributable; source code preserved |
| Uploaded ZIP lacked tests and `pyproject.toml` | Restored exact-code-matching versions from available prior local candidate and verified with 36 tests |
| Runtime uses POSIX locking | Documented OS limitation instead of asserting universal portability |
| CLI `host-plan` is planning-only | Explicitly differentiated from tested host activation |
| Approval role not authenticated | Security and release gate flagged as incomplete |

## Documentation ownership

`docs/01..08/` is canonical descriptive documentation; `shared/` defines engineering conventions; each skill's `references/` supplies task-specific instructions; `docs/reference-legacy/` is historical only. Existing source modules are retained unchanged apart from documentation and test reconstitution.

## Remaining review

A designated project owner should approve PRD scope, required host support, quantitative performance limits, security policies and release criteria. No such authenticated approval was provided or assumed in this exercise.
