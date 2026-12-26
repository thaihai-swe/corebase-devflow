# Team onboarding

Follow the [quickstart](../../QUICKSTART.md) to run `install.sh` once and confirm skill discovery. After installation, **end-users only invoke skills**. Codex uses `$devflow-*` and Claude Code uses `/devflow-*`. OpenCode loads the same skills from `.opencode/skills/`; use that host's own skill invocation. Skills call `./.corebase-devflow/bin/corebase-devflow` internally on your behalf.

## Start with an existing repository

1. Before installation, use the [installer preview](installation-and-setup.md) against the intended project. Compare proposed paths with existing guidance, docs and host configuration. Resolve ownership conflicts before applying anything. Preview is not installation.
2. Once installed, try `$devflow-product-discover Inventory only. Compare the root with services/orders. Report existing guidance, owners, API contracts and checks in chat. Do not write a profile or run project scripts.` Substitute a real module or omit it for a single-package project.
3. The host can compare `workflow inventory` with `workflow inventory --module services/orders`. Both inspect known markers, not every file. A root CODEOWNERS file may cover the module even when the module has none. Check the actual rules and CI definitions before relying on them. Missing markers do not prove a practice is absent.
4. Choose one bounded change. Use existing authoritative requirements and tests where applicable. If you want a profile, separately request a draft that cites existing sources rather than copying them. No inventory result approves a migration, installs tools or authorizes edits.

## 1. Mental Model & Repository Layout

Your team owns `docs/` and work records under `artifacts/`. The installer manages `<host>/skills/` and runtime assets under `.corebase-devflow/`. See the [installed project layout](../reference/target-project-structure.md) and [installation guide](installation-and-setup.md) for file ownership and upgrades.

### Five Golden Rules
1. **Skills only, one per invocation:** Invoke skills manually (`$devflow-*` or `/devflow-*`). Skills never auto-chain. Ask for routing only if you want a suggestion.
2. **Find a skill by responsibility:** The [skill catalog](../reference/skills.md) lists each skill and its main output.
3. **Never treat `NOT_STARTED` starters as approved truth:** Starters provide structure until your team populates and explicitly accepts them in chat.
4. **Never conflate the five orthogonal states:** Document (`NOT_STARTED|DRAFT|IN_REVIEW|ACCEPTED|BLOCKED|STALE|SUPERSEDED`), Task (`pending|in_progress|implemented|blocked`), Check (`NOT_RUN|PASS|FAIL|BLOCKED|DEFERRED|WAIVED`), Verification (`not_run|passed|failed|blocked|stale`), and Human Approval (`NOT_APPROVED|APPROVED|REJECTED|BLOCKED|CONDITIONAL`).
5. **No unrun `PASS` and no silent approval:** Every `PASS` requires a real command, exit code, revision, and saved evidence log. A chat confirmation can supply the name stored by `task approve --actor`. That ledger annotation does not prove reviewer identity and does not set human approval to `APPROVED`.

---

## 2. Practice the workflow (16 skills)

### Phase A — Project Foundation (Product & Architecture: Skills 1–4)

Run these when onboarding a repository, starting a major initiative, or updating system-wide architecture.

1. **`devflow-product-discover` — Workspace baseline & evidence-backed research**
   - Runs internal health checks, inspects observed stack/commands/docs, reconciles `docs/project/project-profile.md` (marks unobserved facts `UNKNOWN`, never overwrites custom docs), and writes `docs/product/discovery.md` tagged with Evidence Confidence (`OBSERVED | INFERRED | ASSUMED | UNKNOWN`).
   - Can also initialize quality gates or record explicit chat acceptance of `project-profile.md` when asked.
2. **`devflow-product-define` — Product scope & optional SRS**
   - Uses Socratic interrogation (3–5 probing questions with defaults) to resolve boundaries, non-goals, and NFRs, then writes `docs/product/product-definition.md` (and `docs/requirements/functional-requirements.md` only when a project-wide SRS is requested). Also reconciles verified living SRS deltas.
3. **`devflow-architecture-design` — System architecture**
   - Defines deep-module components, data ownership, trust zones, and failure/recovery paths into `docs/architecture/overview.md`.
4. **`devflow-architecture-decision` — Architecture Decision Records (ADRs)**
   - Evaluates ≥2 alternatives, consequences, and reversal cost in `docs/architecture/decisions/{work_id}.md`.

---

### Phase B — Optional Delivery Planning (Skills 5–6)

5. **`devflow-planning-roadmap` — Outcome-driven roadmap** (`docs/delivery/roadmap.md`).
6. **`devflow-planning-milestone` — Milestone coordination** (`artifacts/milestones/{milestone-id}/milestone-plan.md`). Never moves work folders.

---

### Phase C — Standalone Delivery & Debugging (Skills 7–13)

7. **`devflow-engineering-investigate` — Bug & incident root-cause investigation (optional)**
   - Invoke with a bug symptom, stack trace, or incident file path. Allocates a `BUG-*` workspace, runs read-only diagnostic/repro probes, saves logs under `evidence/`, and writes `investigation.md` without modifying application code.
8–13. **`devflow-engineering-specify` → `devflow-engineering-design` → `devflow-engineering-tests` → `devflow-development-tasks` → `devflow-development-implement` → `devflow-quality-verify`**
   - Follow the [workflow playbook](../guides/workflows.md). `specify` allocates new work IDs internally; `implement` asks for your explicit chat confirmation before recording plan approval/authorization; `verify` runs in a fresh session and records an independent evaluator verdict.

---

### Phase D — Release Readiness & Archival (Skill 14)

14. **`devflow-quality-release` — Release & milestone readiness**
    - Aggregates verified work reports, integration/migration/rollback evidence, and close/archive checks into `artifacts/releases/{release-id}/release-readiness.md`. Emits advisory `GO | NO-GO | CONDITIONAL` only.

---

### Phase E — Cross-Cutting System Skills (Skills 15–16)

15. **`devflow-system-knowledge` — Durable project knowledge** (`docs/knowledge/lessons/{work_id}.md`).
16. **`devflow-system-maintain` — Kit diagnostics & maintenance** (`docs/project/maintenance/{work_id}/skill-diagnostics.md`). Targets the DevFlow kit only—never adopter application code.

---

## 3. Daily Real-World Scenarios (All in Chat)

- **Resume work or check status in a fresh chat:** Ask *"What is the status of FEAT-001 and what skill should I invoke next?"* — the agent queries `workflow resume` and, for requested routing, `workflow next` internally.
- **Investigate an unknown production bug:** Invoke `devflow-engineering-investigate` and paste the stack trace or incident report path.
- **Approve a task plan & start coding:** Review `implementation-tasks.json` from `devflow-development-tasks`, then invoke `devflow-development-implement` with explicit confirmation (e.g. *"Approve plan and implement T001 as Alice"*).
- **Configure stack quality gates:** Ask `devflow-product-discover` to initialize quality gates for your detected stack.

---

## 4. First-week Onboarding Checklist

- [ ] Run `install.sh` once and confirm all 16 `devflow-*` skills appear in Codex, Claude Code, or OpenCode.
- [ ] Invoke `devflow-product-discover` to verify installation health and populate `docs/project/project-profile.md`.
- [ ] Ship one bug fix (`BUG-*`) or standard feature (`FEAT-*`) end to end by invoking each skill separately, finishing with an independent `devflow-quality-verify` review.
