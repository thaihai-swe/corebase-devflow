# CoreBase DevFlow — 1-Page Cheat Sheet

## All 16 Skills (Manual Invocation Only)

| Phase | Skill | Owns |
|---|---|---|
| **Product & Architecture** | `devflow-product-discover` | `docs/project/project-profile.md`, `docs/product/discovery.md` |
| | `devflow-product-define` | `docs/product/product-definition.md`, `docs/requirements/functional-requirements.md` |
| | `devflow-architecture-design` | `docs/architecture/overview.md` |
| | `devflow-architecture-decision` | `docs/architecture/decisions/{work_id}.md` |
| **Optional Planning** | `devflow-planning-roadmap` | `docs/delivery/roadmap.md` |
| | `devflow-planning-milestone` | `artifacts/milestones/{milestone-id-and-name}/milestone-plan.md` |
| **Standalone Engineering** | `devflow-engineering-investigate` | `artifacts/work/{work-id-and-name}/investigation.md` |
| | `devflow-engineering-specify` | `artifacts/work/{work-id-and-name}/requirements.md` |
| | `devflow-engineering-design` | `artifacts/work/{work-id-and-name}/technical-design.md` |
| | `devflow-engineering-tests` | `artifacts/work/{work-id-and-name}/test-specification.md` |
| | `devflow-development-tasks` | `artifacts/work/{work-id-and-name}/implementation-tasks.json` |
| | `devflow-development-implement` | `tasks[].execution` + authorized code changes |
| **Quality & Release** | `devflow-quality-verify` | `artifacts/work/{work-id-and-name}/verification-report.md` + `tasks[].verification` |
| | `devflow-quality-release` | `artifacts/releases/{release-id-and-name}/release-readiness.md` |
| **System** | `devflow-system-knowledge` | `docs/knowledge/*.md` |
| | `devflow-system-maintain` | `docs/project/maintenance/*/skill-diagnostics.md` |

## Quick Scenario Routing (Manual Invocation)

| Scenario | First Skill | Typical Route |
|---|---|---|
| New / existing repo onboarding | `devflow-product-discover` | `discover` → `define` / `specify` |
| Unknown bug / incident | `devflow-engineering-investigate` | `investigate` → `specify` → `implement` → `verify` |
| Small bounded fix | `devflow-engineering-specify` | `specify` → `implement` → `verify` |
| Standard feature | `devflow-engineering-specify` | `specify` → `design` → `tests` → `tasks` → `implement` → `verify` |
| High-risk / architecture change | `devflow-architecture-decision` | `specify` → `design` (+ `architecture-decision`) → `tests` → `tasks` → `implement` → `verify` → `release` |
| Resume / check status | Ask in chat (`workflow resume`) | `workflow resume` → `workflow next` → `context assemble` |

## Internal runtime commands

Skills call the runtime on your behalf. These read-only examples use the [project launcher](installation-and-setup.md#installed-layout-and-ownership) on `PATH`. Replace `FEAT-001` with your work ID.

```bash
corebase-devflow doctor --check-all
corebase-devflow workflow inventory
corebase-devflow workflow resume --work-id FEAT-001 --format slim
corebase-devflow workflow next --work-id FEAT-001
corebase-devflow task next --work-id FEAT-001
corebase-devflow check --work-id FEAT-001 --trace
```

For changes, follow the [CLI cookbook](cli-cookbook.md). Recording a named actor does not authenticate a reviewer. Plan approval, task authorization and independent verification are separate steps.

## Orthogonal States

- **Doc:** `NOT_STARTED | DRAFT | IN_REVIEW | ACCEPTED | BLOCKED | STALE | SUPERSEDED`
- **Task:** `pending | in_progress | implemented | blocked`
- **Check:** `NOT_RUN | PASS | FAIL | BLOCKED | DEFERRED | WAIVED`
- **Verify:** `not_run | passed | failed | blocked | stale`
- **Approval:** `NOT_APPROVED | APPROVED | REJECTED | BLOCKED | CONDITIONAL`
