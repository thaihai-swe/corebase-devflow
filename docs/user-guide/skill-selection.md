# Choose the next DevFlow skill

Use this guide as the **single entry point for choosing a development scenario**. It routes to existing skills and detailed workflows; it does not add a dispatcher or permission to execute several skills. **Every `devflow-*` skill requires its own explicit user invocation.** Each arrow below indicates a *suggested handoff*, never an automatic action. Before starting, inspect current source, project rules and the canonical `artifacts/{work-id-and-name}/` folder. [Choose the risk-based mode](../workflows/workflow-overview.md#choose-a-risk-based-mode) by actual scope and risk, not by the number of documents you want to produce.

## Choose your development scenario

| Scenario | Begin with | Recommended manually invoked sequence | Skip / branch conditions | Detailed guidance |
|---|---|---|---|---|
| **New software product (greenfield)** | `devflow-product-init` | init → discover → define → architecture-design → optional roadmap / milestone → work-item delivery → optional release assessment | Reuse existing authoritative product/architecture records; do not generate roadmap or milestones without a coordination need | [Greenfield](../workflows/greenfield-development.md) |
| **New feature or behavior change** | `devflow-engineering-specify` | specify → design → tests → tasks → implement → verify | Existing approved inputs may satisfy a stage; use [risk modes](../workflows/workflow-overview.md#choose-a-risk-based-mode) to select shortest safe route | [Feature](../workflows/feature-development.md) |
| **Small, understood bug** | `devflow-engineering-tests` | reproduce / regression specification → implement → verify | If expected behavior, cause, affected scope or authority is unclear, investigate and invoke specify/design as needed; never skip security or regression checks | [Bug fix](../workflows/bug-fix.md) |
| **Existing-system change (brownfield)** | `devflow-system-knowledge` or `devflow-product-discover` when investigation is needed; otherwise `devflow-engineering-specify` | inspect existing evidence → bounded feature/bug route → verify | Preserve existing IDs, source conventions and approvals; knowledge capture is not mandatory ceremony | [Brownfield](../workflows/brownfield-development.md) |
| **Architecture decision/change** | `devflow-architecture-decision` | decision and authority → architecture-design if baseline changes → affected engineering stages → verify | Decision record does not authorize implementation; avoid rewriting whole architecture for localized decisions | [Architecture change](../workflows/architecture-change.md) |
| **Milestone coordination** | `devflow-planning-milestone` | optional roadmap → milestone plan → independently delivered work items → `devflow-quality-release` milestone assessment | Roadmap is optional; milestone never owns work folders or automatically starts work-item skills | [Milestone](../workflows/milestone-development.md) |
| **Release readiness** | `devflow-quality-release` | inspect work verification + integration and operational evidence → release-readiness report | Invoke `devflow-quality-verify` first only for work with missing or stale work-item verification; readiness is not release authorization | [Verification](../workflows/verification-workflow.md) |
| **Explore / document an existing system** | `devflow-system-knowledge` | inspect sources → capture reusable system knowledge → select next work route if needed | Record source revision or UNKNOWN; do not invent findings | [Brownfield](../workflows/brownfield-development.md) |
| **Maintain DevFlow itself** | `devflow-system-maintain` | diagnose integration/skills → approved repairs → package validation / review | Maintainer approval is required; kit maintenance is not an application feature | [Practical prompts](practical-examples.md) |
| **Resume interrupted or changed work** | Earliest *affected* stage from existing handoff | reconcile current sources / changes → update stale evidence → explicitly invoke needed stage | Never replay all stages reflexively or promote old PASS to current | [Recovery](../workflows/failure-and-recovery.md) |

**Routing distinction:** The bug-fix route starts with tests only when the defect is already understood. The release route starts with `devflow-quality-release` when work-item verification already exists and is current. Optional activities are never additional mandatory gates.

## All 16 skills by responsibility

| Responsibility | Skills | Typical usage |
|---|---|---|
| Project foundation (4) | `devflow-product-init`, `devflow-product-discover`, `devflow-product-define`, `devflow-architecture-design` | New product baseline or material change |
| Optional coordination (2) | `devflow-planning-roadmap`, `devflow-planning-milestone` | Organize multi-work delivery; not required for standalone work |
| Per-work engineering (6) | `devflow-engineering-specify`, `devflow-engineering-design`, `devflow-engineering-tests`, `devflow-development-tasks`, `devflow-development-implement`, `devflow-quality-verify` | Bounded software change, selected adaptively by risk and existing approved inputs |
| Release / milestone assessment (1) | `devflow-quality-release` | Evidence-based readiness assessment; not deployment approval |
| Cross-cutting (3) | `devflow-architecture-decision`, `devflow-system-knowledge`, `devflow-system-maintain` | Architectural decisions, investigation/knowledge, maintenance of DevFlow itself |

See the [workflow overview](../workflows/workflow-overview.md#reference-outputs) for each skill's authoritative output and [practical examples](practical-examples.md) for ready-to-adapt prompts.

## Standard work-item sequence (only when justified)

`devflow-engineering-specify` → `devflow-engineering-design` → `devflow-engineering-tests` → `devflow-development-tasks` → `devflow-development-implement` → `devflow-quality-verify`.

Each stage reads *existing* canonical artifacts and sources, owns only its defined outputs, reports blockers rather than inventing inputs, and ends with a suggested next **manual** invocation. Real application code and tests remain in their established directories; `artifacts/{work-id-and-name}/` stores work records. No SRS, milestone, roadmap, or placeholder file should be fabricated as an entry gate. Existing valid approvals or stage artifacts can be reused; omitted stage artifacts do not waive decisions, acceptance, security review or evidence requirements. See [handoff rules](../../shared/workflow-and-handoffs.md).

## Mode and transition checklist

| Check before selecting or advancing | Required behavior |
|---|---|
| Risk and scope | Choose quick fix / standard / high risk based on actual impact; escalate on uncertain cause, security, data, public-contract, or operational risk |
| Authority | Confirm required user authorization and reviewer decisions; an artifact or handoff is not permission |
| Inputs | Read current code, project conventions, relevant requirements and approved sources; identify conflicts and missing prerequisites |
| Evidence | Distinguish planned (`NOT_RUN`) from executed PASS/FAIL; stale or unknown evidence cannot prove current correctness |
| Ownership | Reuse canonical IDs and paths; only invoke the stage responsible for a needed output |
| Handoff | Report work ID, produced paths, source revisions, blockers and next suggested skill; do not invoke it |

## Resume after interruption or upstream change

1. Read existing canonical work artifacts, project Git revision/working-tree status, tasks and last handoff.
2. Reconcile actual changed files and pending decisions. Preserve approved material and stable work IDs rather than generating a duplicate.
3. Mark affected old evidence **STALE** when source, requirements, design or code has materially changed; if freshness cannot be established, report `UNKNOWN`.
4. Continue with the **earliest affected stage** by a new explicit invocation and recheck dependent evidence. Do not re-run every stage by default.
5. End with current work ID, output paths, source references/revisions, actual test/evidence states, reviewer decisions, blockers and next suggested manual stage.

For concrete failure and recovery routes see [failure and recovery](../workflows/failure-and-recovery.md); for source/change rules see [workflow and handoffs](../../shared/workflow-and-handoffs.md).

## Quick profile selector

Use `corebase-devflow workflow route --profile quick` for a localized low-risk change, `standard` for ordinary features, `high-risk` for sensitive or production changes, and `full` for broader project work. Risk flags are explicit, not a substitute for independent classification. All listed skills remain manually invoked; skip only stages with documented applicability and authoritative reused inputs.
