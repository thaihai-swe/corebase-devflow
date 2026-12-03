# CoreBase DevFlow — 1-Page Cheat Sheet

## All 16 Skills (Manual Invocation Only)

| Phase | Skill | Owns |
|---|---|---|
| **Product & Architecture** | `devflow-product-discover` | `docs/project/project-profile.md`, `docs/product/discovery.md` |
| | `devflow-product-define` | `docs/product/product-definition.md`, `docs/product/requirements.md` |
| | `devflow-architecture-design` | `docs/architecture/overview.md` |
| | `devflow-architecture-decision` | `docs/architecture/decisions/{work_id}.md` |
| **Optional Planning** | `devflow-planning-roadmap` | `docs/delivery/milestone-roadmap.md` |
| | `devflow-planning-milestone` | `artifacts/milestones/{M-id}/milestone-plan.md` |
| **Standalone Engineering** | `devflow-engineering-investigate` | `artifacts/work/{id}/investigation.md` |
| | `devflow-engineering-specify` | `artifacts/work/{id}/requirements.md` |
| | `devflow-engineering-design` | `artifacts/work/{id}/technical-design.md` |
| | `devflow-engineering-tests` | `artifacts/work/{id}/test-specification.md` |
| | `devflow-development-tasks` | `artifacts/work/{id}/implementation-tasks.json` |
| | `devflow-development-implement` | `tasks[].execution` + authorized code changes |
| **Quality & Release** | `devflow-quality-verify` | `artifacts/work/{id}/verification-report.md` + `tasks[].verification` |
| | `devflow-quality-release` | `artifacts/releases/{R-id}/release-readiness.md` |
| **System** | `devflow-system-knowledge` | `docs/project/memory/*.md` |
| | `devflow-system-maintain` | `docs/project/maintenance/*/skill-diagnostics.md` |

## Quick Scenario Routing (Manual Invocation)

| Scenario | First Skill | Typical Route |
|---|---|---|
| New / existing repo onboarding | `devflow-product-discover` | `discover` → `define` / `specify` |
| Unknown bug / incident | `devflow-engineering-investigate` | `investigate` → `specify` → `implement` → `verify` |
| Small bounded fix (`--quick`) | `devflow-engineering-specify` | `specify` → `implement` → `verify` |
| Standard feature | `devflow-engineering-specify` | `specify` → `design` → `tests` → `tasks` → `implement` → `verify` |
| High-risk / architecture change | `devflow-architecture-decision` | `specify` → `design` (+ `architecture-decision`) → `tests` → `tasks` → `implement` → `verify` → `release` |
| Resume / check status | Ask in chat (`workflow next`) | `workflow next` → `context assemble` |

## Internal runtime commands

Skills call these on your behalf. Maintainers can run them directly. A user does not need to type them to do the work. `task approve --actor` stores the named actor on the task ledger. It does not prove reviewer identity, and it does not set human approval to `APPROVED`.

```bash
# Start work (use --quick to fast-track localized fixes, or --from-incident FILE)
corebase-devflow workflow init-work --type FEAT|BUG|EN --slug short-name [--quick]

# Assemble bounded context (delta mode omits unchanged excerpts delivered to the continuing session)
corebase-devflow context assemble --work-id ID --skill <skill> --format slim [--delta --session-id ID] [--check]

# Inspect & advance work
corebase-devflow workflow status --format slim
corebase-devflow workflow next --work-id ID
corebase-devflow task list --work-id ID --format slim
corebase-devflow task next --work-id ID

# Approve, run checks, verify
corebase-devflow task approve --work-id ID --actor "Name" --note "Approved" --expected DIGEST
corebase-devflow task check T001 --work-id ID --expected DIGEST --authorization AUTH --run -- <cmd>
corebase-devflow task verify T001 --work-id ID --from-report --result passed --evidence evidence/test.log --expected DIGEST --authorization AUTH

# Validate, apply SRS delta, archive, and check overall health
corebase-devflow check --work-id ID --docs --format slim
corebase-devflow workflow apply-delta --work-id ID --actor "Name" --note "Approved" --expected-target DIGEST
corebase-devflow workflow archive --work-id ID --actor "Name" --apply
corebase-devflow doctor --check-all
```

## Orthogonal States

- **Doc:** `NOT_STARTED | DRAFT | IN_REVIEW | ACCEPTED | BLOCKED | STALE | SUPERSEDED`
- **Task:** `pending | in_progress | implemented | blocked`
- **Check:** `NOT_RUN | PASS | FAIL | BLOCKED | DEFERRED | WAIVED`
- **Verify:** `not_run | passed | failed | blocked | stale`
- **Approval:** `NOT_APPROVED | APPROVED | REJECTED | BLOCKED | CONDITIONAL`
