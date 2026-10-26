# Artifact Template Ownership

Each engineering output template is owned by **exactly one** DevFlow skill. There is no parallel root artifact-template catalog.

| Artifact template | Owner skill |
|---|---|
| `system-architecture.md` | `devflow-architecture-design` |
| `technical-design.md` | `devflow-engineering-design` |
| `roadmap.md` | `devflow-planning-roadmap` |
| `development-step.md` | `devflow-planning-milestone` |
| `milestone-requirements.md` | `devflow-planning-milestone` |
| `product-requirements.md` | `devflow-product-define` |
| `feature-specification.md` | `devflow-engineering-specify` |
| `test-specification.md` | `devflow-engineering-tests` |
| `verification-report.md` | `devflow-quality-verify` |
| `release-readiness.md` | `devflow-quality-release` |

Shared engineering **rules** remain under `shared/`. The deterministic workspace initializer uses its own `workspace.py` scaffolds; these create project directories and NOT_STARTED files but do not generate approved requirements. Project `docs/` contains adopter-owned artifacts, not copies of DevFlow's instructions.

When installing for Codex, skill-owned templates live in `.agents/skills/devflow-*/templates/`. The Python runtime lives in `.devflow/devflow-runtime/`; no duplicate template directory is installed there. Existing projects with old `.devflow/devflow-runtime/templates/` require manifest-aware cleanup, not blind deletion.
