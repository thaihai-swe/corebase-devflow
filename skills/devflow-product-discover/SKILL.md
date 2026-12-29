---
name: devflow-product-discover
description: On explicit request, profile a repository or research user needs.
---

Separate observed repository behavior from product hypotheses.

**Requires:** Discovery scope, repository snapshot and any existing project docs.

1. Follow `.corebase-devflow/shared/policies/core-protocol.md`.
2. Run `corebase-devflow doctor` (and `corebase-devflow context get --file docs/project/project-profile.md --outline` when present).
3. Follow `references/procedure.md`. For a missing, unfinished or outdated profile, use `templates/project-profile.md` for `docs/project/project-profile.md`. For requested research beyond profiling, use `templates/discovery-report.md` for `docs/product/discovery.md`.

**Limits:** Inventory only: reply in chat. Never replace install.sh, overwrite custom starters, edit application code, approve strategy or invent research.

**Example:** “Reconcile the profile with this repository.” Check manifests and CI before recording the build command.

**Recovery:** If stack detection fails, cite the missing or conflicting evidence and leave the stack unknown.
