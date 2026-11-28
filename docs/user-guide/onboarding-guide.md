# New Team Member Onboarding Guide — Complete End-to-End Kit Workflow (All 16 Skills)

Welcome to **CoreBase DevFlow**. This guide covers the **entire kit end to end**: Day 1 setup, memorizing all **16 `devflow-*` skills** across all 7 domains, walking through every phase of the full SDLC (greenfield foundation → optional planning → standalone feature/bug delivery → release & closure → cross-cutting system skills), and handling daily engineering scenarios.

---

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
2. **Memorize the 16 skill names:** Every skill follows `devflow-<domain>-<action>` and owns one exact artifact.
3. **Never treat `NOT_STARTED` starters as approved truth:** Starters provide structure until your team populates and approves them.
4. **Never conflate the five orthogonal states:** Document (`NOT_STARTED|DRAFT|IN_REVIEW|ACCEPTED|BLOCKED|STALE|SUPERSEDED`), Task (`pending|in_progress|implemented|blocked`), Check (`NOT_RUN|PASS|FAIL|BLOCKED|DEFERRED|WAIVED`), Verification (`not_run|passed|failed|blocked|stale`), and Human Approval (`PENDING|APPROVED|REJECTED|BLOCKED|CONDITIONAL`).
5. **No unrun `PASS` & no inferred approval:** Every `PASS` requires a real command, exit code, revision, and saved evidence log. Structural `check` (`exit 0`) never grants human approval.

---

## 2. Day 1 Setup (First 5 Minutes)

Plain Python 3.9+ is required (zero `pip` or virtual environment setup).

```bash
# 1. From the adopter repository root, optionally add the local launcher to PATH
export PATH="$(pwd)/.corebase-devflow/bin:$PATH"
# Windows: use .\.corebase-devflow\bin\corebase-devflow.cmd

# 2. Verify managed files, kit version, and starter status
corebase-devflow doctor
# If a disposable cache file or .gitignore needs safe repair:
corebase-devflow doctor --fix-safe

# 3. Inspect active work items across artifacts/
corebase-devflow workflow status --human
```

Open your coding host and confirm all 16 skills appear when typing `$devflow-` (Codex) or `/devflow-` (Claude Code).

---

## 3. Master Reference: All 16 Skills (7 Domains)

Every team member should memorize these 16 exact skill names, their tool profile, and the single artifact each one owns:

| # | Domain | Skill Name | Tool Profile | Owned Output Path |
|---|---|---|---|---|
| 1 | **Product** | `devflow-product-init` | `docs_only` | `docs/project/project-profile.md` |
| 2 | **Product** | `devflow-product-discover` | `read_only` | `docs/product/discovery.md` |
| 3 | **Product** | `devflow-product-define` | `docs_only` | `docs/product/product-definition.md` (+ optional `docs/requirements/software-requirements.md`) |
| 4 | **Architecture** | `devflow-architecture-design` | `docs_only` | `docs/architecture/architecture-overview.md` |
| 5 | **Architecture** | `devflow-architecture-decision` | `docs_only` | `docs/architecture/decisions/{work_id}.md` |
| 6 | **Planning** | `devflow-planning-roadmap` | `docs_only` | `docs/delivery/milestone-roadmap.md` |
| 7 | **Planning** | `devflow-planning-milestone` | `docs_only` | `artifacts/milestones/{milestone-id}/milestone-plan.md` (+ optional `milestone-requirements.md`) |
| 8 | **Engineering** | `devflow-engineering-specify` | `docs_only` | `artifacts/{work-id-and-name}/requirements.md` |
| 9 | **Engineering** | `devflow-engineering-design` | `docs_only` | `artifacts/{work-id-and-name}/technical-design.md` |
| 10 | **Engineering** | `devflow-engineering-tests` | `docs_only` | `artifacts/{work-id-and-name}/test-specification.md` |
| 11 | **Development** | `devflow-development-tasks` | `docs_only` | `artifacts/{work-id-and-name}/implementation-tasks.json` (`plan` & `tasks[].spec`) |
| 12 | **Development** | `devflow-development-implement` | `code_and_tests` | `artifacts/{work-id-and-name}/implementation-tasks.json` (`tasks[].execution` only) |
| 13 | **Quality** | `devflow-quality-verify` | `read_only` | `artifacts/{work-id-and-name}/verification-report.md` + `tasks[].verification` |
| 14 | **Quality** | `devflow-quality-release` | `read_only` | `artifacts/releases/{release-id}/release-readiness.md` (+ optional `milestone-verification.md`) |
| 15 | **System** | `devflow-system-knowledge` | `docs_only` | `docs/project/memory/{work_id}.md` |
| 16 | **System** | `devflow-system-maintain` | `read_only` | `docs/project/maintenance/{work_id}/skill-diagnostics.md` |

---

## 4. Complete End-to-End Workflow (All 5 Phases, All 16 Skills)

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
   - Writes `docs/product/product-definition.md` (and `docs/requirements/software-requirements.md` only when a project-wide SRS baseline is requested). Also reconciles verified living SRS deltas from feature work.
   - Check lifecycle status: `corebase-devflow lifecycle --file docs/product/product-definition.md`.
4. **`devflow-architecture-design` — System architecture**
   - Defines deep-module components, data ownership, trust zones, and failure/recovery paths through a 3-lens critique (Architect / Simplifier / Adversary).
   - Writes `docs/architecture/architecture-overview.md`.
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

### Phase C — Standalone Engineering & Delivery (Skills 8–13)

This is the daily delivery loop for every feature (`FEAT-*`), defect (`BUG-*`), or enabler (`EN-*`).

#### Step C0 — Initialize work workspace
```bash
corebase-devflow workflow init-work --type FEAT --slug csv-export
# Creates artifacts/FEAT-001-csv-export/
```

8. **`devflow-engineering-specify` — Work requirements & ACs**
   - Runs Socratic interrogation on unresolved edge cases, failure modes, and invariants before drafting.
   - Writes `artifacts/FEAT-001-csv-export/requirements.md` with unique testable `AC-*` IDs.
   - For SRS modifications, declare an inline delta (`workflow set-delta` + `workflow delta-preview`) without editing `docs/requirements/software-requirements.md` directly.
   - Emit handoff: `corebase-devflow context handoff --create --validate --work-id FEAT-001 --skill devflow-engineering-specify`.

9. **`devflow-engineering-design` — Technical design**
   - Entry: `corebase-devflow context assemble --work-id FEAT-001 --skill devflow-engineering-design --format slim`.
   - Verifies real code signatures via `corebase-devflow context get --file src/exporter.py --symbol export_rows --with-imports --format slim`.
   - Designs deep modules with 3-lens critique (Architect / Simplifier / Adversary), evaluates `promote_to_adr: true|false`, and writes `technical-design.md`.

10. **`devflow-engineering-tests` — Test specification**
    - Maps every `AC-*` to deterministic positive, negative, boundary, security, and recovery `TEST-*` scenarios with independent oracles in `test-specification.md`. All planned tests stay `NOT_RUN`.

11. **`devflow-development-tasks` — Vertical-slice task plan**
    - Decomposes into vertical-slice "tracer bullet" tasks in `implementation-tasks.json` (schema v2).
    - Validate and inspect the task DAG:
      ```bash
      corebase-devflow task validate --work-id FEAT-001
      corebase-devflow task graph --work-id FEAT-001 --format ascii
      corebase-devflow check --work-id FEAT-001 --human
      ```

#### Human Plan Approval & Authorization Gate (Required before coding)
```bash
# 1. Get expected digest
corebase-devflow task list --work-id FEAT-001 --human

# 2. Human reviewer approves plan
corebase-devflow task approve --work-id FEAT-001 \
  --actor "Your Name" --note "Reviewed ACs, design, and tasks" --expected <DIGEST>

# 3. Issue auditable authorization receipt for implementation
corebase-devflow task authorize --work-id FEAT-001 \
  --skill devflow-development-implement --actor "Your Name" --note "Authorized T001" --task-id T001
```

12. **`devflow-development-implement` — Code & captured test evidence**
    - Pick the next unblocked task: `corebase-devflow task next --work-id FEAT-001 --human`.
    - Follows vertical-slice Red-Green-Refactor TDD strictly within `spec.targets`:
      ```bash
      corebase-devflow task start T001 --work-id FEAT-001 --expected <DIGEST> --authorization <AUTH_PATH>
      # ... write failing test, implement minimal code, refactor ...
      corebase-devflow task check T001 --work-id FEAT-001 --expected <DIGEST> --authorization <AUTH_PATH> --run -- python3 -m unittest tests/test_export.py
      corebase-devflow task progress T001 --work-id FEAT-001 --changed-file src/exporter.py --expected <DIGEST> --authorization <AUTH_PATH>
      corebase-devflow task finish T001 --work-id FEAT-001 --revision <REV_FROM_CHECK> --expected <DIGEST> --authorization <AUTH_PATH>
      ```
    - Repeat `task next` until `ALL_IMPLEMENTED`.

13. **`devflow-quality-verify` — Fresh-context independent verification**
    - Open a **fresh chat session** (zero implementer bias) and authorize an independent verifier:
      ```bash
      corebase-devflow task authorize --work-id FEAT-001 \
        --skill devflow-quality-verify --actor "Reviewer Name" --note "Independent verification"
      ```
    - Entry: `corebase-devflow context assemble --work-id FEAT-001 --skill devflow-quality-verify --task-id T001 --format slim` (auto-binds diff & check evidence).
    - Assesses **Axis 1 (Specification correctness)** and **Axis 2 (Engineering correctness)**, writes `verification-report.md` FIRST, then runs:
      ```bash
      corebase-devflow task verify T001 --work-id FEAT-001 --from-report \
        --evidence evidence/RUN-001.log --expected <DIGEST> --authorization <AUTH_PATH>
      ```
    - Run pre-merge gates:
      ```bash
      corebase-devflow check --work-id FEAT-001 --human
      corebase-devflow workflow close-check --work-id FEAT-001 --human
      ```

---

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

## 5. Fast Path: Quick Bug Fix (`BUG-001`)

For localized defects (`<3` files, clear cause, no security/data/public-contract risk):
1. `corebase-devflow workflow init-work --type BUG --slug off-by-one`
2. Invoke `devflow-engineering-specify` to write `requirements.md`, then record explicit omissions:
   ```bash
   corebase-devflow workflow set-omission --work-id BUG-001 --stage technical-design.md --reason "Localized boundary fix" --source-ref src/tokens.py
   corebase-devflow workflow set-omission --work-id BUG-001 --stage implementation-tasks.json --reason "Single-file defect fix" --source-ref src/tokens.py
   ```
3. Invoke `devflow-development-implement` (reproduce with failing test first, apply minimal fix, save test log under `artifacts/BUG-001-off-by-one/evidence/`).
4. Invoke `devflow-quality-verify` in a fresh session → `corebase-devflow check --work-id BUG-001`.

---

## 6. Daily Real-World Scenarios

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

## 7. First-Week Onboarding Checklist

- [ ] Run `corebase-devflow doctor` (`PASS`) and confirm all 16 `devflow-*` skills load in Codex or Claude Code.
- [ ] Memorize the 16 skill names in Section 3 (Product 3, Architecture 2, Planning 2, Engineering 3, Development 2, Quality 2, System 2).
- [ ] Run `corebase-devflow workflow status --human` and inspect `docs/project/project-profile.md` & `docs/project/engineering-conventions.md`.
- [ ] Ship one Quick Bug Fix (`BUG-*`) or Standard Feature (`FEAT-*`) end-to-end with `task approve`, `task authorize`, `task check --run`, and fresh-context `devflow-quality-verify`.
- [ ] Pass `corebase-devflow check --work-id <ID>` and `workflow close-check --work-id <ID>` before opening your PR.
