# CoreBase DevFlow — 5-Minute Quickstart

Get from zero to your first verified feature or bug fix in 5 minutes. Plain Python 3.9+ is all you need—zero `pip` or virtual environment setup.

---

## Step 1: Install into your project (30 seconds)

```bash
# Codex (.agents/skills/)
bash /path/to/corebase-devflow/install.sh --target /path/to/your-repo --host codex

# Claude Code (.claude/skills/)
bash /path/to/corebase-devflow/install.sh --target /path/to/your-repo --host claude
```

Verify installation and optional shell shortcut:

```bash
cd /path/to/your-repo
export PATH="$(pwd)/.corebase-devflow/bin:$PATH"
corebase-devflow doctor
```

---

## Step 2: Pick a route & initialize work (30 seconds)

```bash
corebase-devflow workflow route --profile quick      # Localized bug fix (<3 files)
corebase-devflow workflow route --profile standard   # Normal feature
corebase-devflow workflow init-work --type BUG --slug token-expiry
```

---

## Step 3: Copy-Paste Prompt Cheat Sheet

Invoke **one skill per turn** (`$devflow-*` in Codex or `/devflow-*` in Claude Code).

### Quick Bug Fix (3 manual turns)
1. **Specify:**
   > Use `devflow-engineering-specify` for `BUG-001`. Inspect existing code and write `artifacts/BUG-001-token-expiry/requirements.md` with measurable ACs. Use `workflow set-omission` for `technical-design.md` and `implementation-tasks.json` since this is a localized fix.
2. **Implement:**
   > Use `devflow-development-implement` for `BUG-001`. Reproduce the failure with a focused test first, apply the minimal fix, and capture test output under `artifacts/BUG-001-token-expiry/evidence/`.
3. **Verify:**
   > Use `devflow-quality-verify` for `BUG-001`. Run `context assemble --work-id BUG-001 --skill devflow-quality-verify --format slim`, assess Axis 1 (spec) and Axis 2 (engineering), and write `verification-report.md`.

### Standard Feature (6 manual turns)
1. **Specify:** `Use devflow-engineering-specify for FEAT-001 <objective>. Write requirements.md with unique AC-* IDs.`
2. **Design:** `Use devflow-engineering-design for FEAT-001. Verify existing signatures with context get --symbol --with-imports --format slim and evaluate promote_to_adr.`
3. **Tests:** `Use devflow-engineering-tests for FEAT-001. Map every AC-* to TEST-* scenarios (status: NOT_RUN).`
4. **Tasks:** `Use devflow-development-tasks for FEAT-001. Create implementation-tasks.json (schema 2) and run task validate.`
5. **Approve & Implement:**
   ```bash
   corebase-devflow task approve --work-id FEAT-001 --actor "Your Name" --note "Approved" --expected DIGEST
   corebase-devflow task authorize --work-id FEAT-001 --skill devflow-development-implement --actor "Your Name" --note "Authorized T001"
   ```
   Then invoke: `Use devflow-development-implement for FEAT-001 task T001. Run task start, edit authorized targets, capture tests with task check --run, and run task finish.`
6. **Verify:**
   ```bash
   corebase-devflow task authorize --work-id FEAT-001 --skill devflow-quality-verify --actor "Reviewer" --note "Independent verify"
   ```
   Then invoke: `Use devflow-quality-verify for FEAT-001. Write verification-report.md first, then run task verify --from-report.`

### Daily Utility Commands
```bash
corebase-devflow workflow status --human                                    # Dashboard of all active work items
corebase-devflow workflow next --work-id ID                                 # Next recommended manual skill
corebase-devflow task next --work-id ID --human                             # Next unblocked ready task
corebase-devflow task graph --work-id ID --format ascii                     # Task dependency DAG with live status
corebase-devflow context handoff --compact-summary --work-id ID --prompt    # Copy-paste fresh-session handoff
corebase-devflow check --work-id ID --human                                 # Unified structural & freshness check
corebase-devflow quality init --stack python                                # Bootstrap quality gates
```

---

## Next Steps
- Full Day 1 onboarding walkthrough: [docs/user-guide/onboarding-guide.md](docs/user-guide/onboarding-guide.md)
- Full CLI reference: [docs/reference/runtime-interface.md](docs/reference/runtime-interface.md)
- Practical CLI cookbook: [docs/user-guide/Python-Command-Practical-Guide.md](docs/user-guide/Python-Command-Practical-Guide.md)
- Worked E2E transcripts: [docs/user-guide/practical-examples.md](docs/user-guide/practical-examples.md)
