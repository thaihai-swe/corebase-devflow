# Team onboarding

Follow the [quickstart](../../QUICKSTART.md) to install the kit and confirm skill discovery. Use this guide to choose what to practice with your team.

## 1. Mental Model & Repository Layout

Every CoreBase DevFlow repository separates four areas cleanly:

| Directory | Owner | Purpose |
|---|---|---|
| `docs/` | Your team | Stable project knowledge: profile, conventions, glossary, product definition, optional SRS, system architecture, ADRs, optional roadmap, durable memory. |
| `artifacts/` | Your team (per work item) | Scoped work records under `artifacts/FEAT-001-slug/` (or `BUG-*`, `EN-*`), plus optional `milestones/`, `releases/`, and `archive/`. |
| `<host>/skills/` | Installer-managed | The 16 `devflow-*` skill bundles (`.agents/skills/` for Codex, `.claude/skills/` for Claude Code). **Never hand-edit.** |
| `.corebase-devflow/` | Installer-managed | Zero-dependency Python 3.9+ CLI (`bin/corebase-devflow` / `.cmd`), shared protocol, SHA-256 `manifest.json`, `VERSION`, `.gitignore`, optional `paths.json` / `local.json`. |

### Five Golden Rules
1. **One skill per explicit invocation:** Always invoke skills manually (`$devflow-*` in Codex or `/devflow-*` in Claude Code). Skills suggest the next step—they never auto-chain.
2. **Find a skill by responsibility:** The [skill catalog](../reference/skills.md) lists each skill and its main output.
3. **Never treat `NOT_STARTED` starters as approved truth:** Starters provide structure until your team populates and approves them.
4. **Never conflate the five orthogonal states:** Document (`NOT_STARTED|DRAFT|IN_REVIEW|ACCEPTED|BLOCKED|STALE|SUPERSEDED`), Task (`pending|in_progress|implemented|blocked`), Check (`NOT_RUN|PASS|FAIL|BLOCKED|DEFERRED|WAIVED`), Verification (`not_run|passed|failed|blocked|stale`), and Human Approval (`PENDING|APPROVED|REJECTED|BLOCKED|CONDITIONAL`).
5. **No unrun `PASS` & no inferred approval:** Every `PASS` requires a real command, exit code, revision, and saved evidence log. Structural `check` (`exit 0`) never grants human approval.

---

## 2. Practice the workflow

### Phase A — Project Foundation (Product & Architecture: Skills 1–5)

Run these when onboarding a new repository, starting a major initiative, or updating system-wide architecture.

1. **`devflow-product-init` — Inventory the workspace**
   - Inspects observed languages, build/test commands, existing docs, and managed vs. project-owned files.
   - Populates `docs/project/project-profile.md` (marks unobserved facts `UNKNOWN`, never overwrites custom docs).
2. **`devflow-product-discover` — Evidence-backed research**
   - Read-only investigation of existing code, user problems, and constraints.
   - Writes `docs/product/discovery.md` tagging every finding with Evidence Confidence (`OBSERVED | INFERRED | ASSUMED | UNKNOWN`). Any exploratory throwaway spike stays isolated in scratch/uncommitted paths.
3. **`devflow-product-define` — Product scope & optional SRS**
   - Uses Socratic interrogation (3–5 probing questions with defaults) to resolve product boundaries, non-goals, and NFR thresholds before drafting.
   - Writes `docs/product/product-definition.md` (and `docs/product/requirements.md` only when a project-wide SRS baseline is requested). Also reconciles verified living SRS deltas from feature work.
   - Check lifecycle status: `corebase-devflow lifecycle --file docs/product/product-definition.md`.
4. **`devflow-architecture-design` — System architecture**
   - Defines deep-module components, data ownership, trust zones, and failure/recovery paths through a 3-lens critique (Architect / Simplifier / Adversary).
   - Writes `docs/architecture/overview.md`.
5. **`devflow-architecture-decision` — Architecture Decision Records (ADRs)**
   - Triggered for consequential system tradeoffs or whenever `devflow-engineering-design` sets `promote_to_adr: true`.
   - Evaluates ≥2 alternatives (including status quo), consequences, and reversal/migration cost in `docs/architecture/decisions/{work_id}.md`. Preserves superseded ADRs with forward links.

---

### Phase B — Optional Delivery Planning (Skills 6–7)

Optional for standalone features and bug fixes; use when coordinating multi-work releases or milestones.

6. **`devflow-planning-roadmap` — Outcome-driven roadmap**
   - Sequences milestones as demonstrable outcomes (not coding task lists) with dependencies, exit evidence, and explicit assumptions in `docs/delivery/milestone-roadmap.md`.
7. **`devflow-planning-milestone` — Milestone coordination**
   - Groups independent work items by canonical path in `artifacts/milestones/{milestone-id}/milestone-plan.md` (and optional local `milestone-requirements.md`).
   - Proposed work is marked `PROPOSED` / `NOT_CREATED`. Never moves or renames work folders under `artifacts/`.

---

### Phase C — Standalone delivery

Follow the [feature workflow](../guides/workflows.md) for planning, approval, and independent verification. See [practical examples](cli-cookbook.md) for worked prompts and SRS delta examples.

### Phase D — Release Readiness & Archival (Skill 14)

14. **`devflow-quality-release` — Release & milestone readiness**
    - Aggregates verified work reports, cross-work integration, packaging, migrations, rollback readiness, and `quality evaluate` / `impact analyze` results into `artifacts/releases/{release-id}/release-readiness.md` (plus separate `milestone-verification.md` only when closing a named milestone).
    - Emits an advisory `GO | NO-GO | CONDITIONAL` recommendation; never deploys or grants human sign-off.
    - Check archival eligibility for completed work: `corebase-devflow workflow archive-check --work-id FEAT-001 --human`.

---

### Phase E — Cross-Cutting System Skills (Skills 15–16)

15. **`devflow-system-knowledge` — Durable project knowledge**
    - Captures verified conventions, domain glossary terms, and source-backed findings under `docs/project/memory/{work_id}.md` with exact source revisions, freshness, and supersession pointers. Never promotes unreviewed notes into approved policy.
16. **`devflow-system-maintain` — Kit diagnostics & maintenance**
    - Diagnoses installed manifest drift, contract issues, or upgrade safety in `docs/project/maintenance/{work_id}/skill-diagnostics.md` using `corebase-devflow doctor`. Strictly targets the DevFlow kit—never modifies adopter application code.

---

## 3. Focused bug fix

Follow the [bug-fix workflow](../guides/workflows.md) for the bounded path without a task ledger.

## 4. Daily Real-World Scenarios

- **Resume work in a fresh chat session:**
  ```bash
  corebase-devflow context handoff --compact-summary --work-id FEAT-001 --prompt
  corebase-devflow workflow next --work-id FEAT-001
  ```
- **Blocked mid-task:** Emit a structured Escalation Payload (`blocked_by_skill`, `missing_or_conflicting_artifact`, `specific_question`, `proposed_default`, `blocking_severity`) and run `corebase-devflow task block T001 --work-id FEAT-001 --reason "..." --expected <DIGEST> --authorization <AUTH_PATH>`.
- **Source changed after verification (`stale`):** `task show` and `check --work-id` surface exact `stale_reasons`. Run `task refresh` to persist stale states, re-run tests, and re-verify.
- **Stack quality gates & change impact:**
  ```bash
  corebase-devflow quality init --stack python   # python | node | go | rust
  corebase-devflow quality evaluate --work-id FEAT-001 --task-id T001
  corebase-devflow impact analyze --work-id FEAT-001 --base-revision HEAD
  ```
- **Personal CLI defaults:** Create `.corebase-devflow/local.json` (git-ignored) with `{"default_format": "slim", "short_hash": true}`.

---

## 5. First-week Onboarding Checklist

- [ ] Run `corebase-devflow doctor` (`PASS`) and confirm all 16 `devflow-*` skills load in Codex or Claude Code.
- [ ] Run `corebase-devflow workflow status --human` and inspect `docs/project/project-profile.md` & `docs/project/conventions.md`.
- [ ] Ship one Quick Bug Fix (`BUG-*`) or Standard Feature (`FEAT-*`) end to end using the linked walkthrough and an independent `devflow-quality-verify` review.
- [ ] Pass `corebase-devflow check --work-id <ID>` and `workflow close-check --work-id <ID>` before opening your PR.
