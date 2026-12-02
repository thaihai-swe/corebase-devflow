# devflow-system-maintain — engineering procedure

## Required context and entry

Run `corebase-devflow doctor` (for installed projects) or `PYTHONPATH=runtime python3 -m devflow_runtime.validators.contracts` (in source kit).

## Work method

1. Classify scope as installed-project diagnostics or source-kit maintenance; separate installer-managed files (`.corebase-devflow/`, `<host>/skills/`) from project-owned files.
2. Read manifest, contracts, shared rules, installer source, and test tooling; do not restore deleted legacy wrappers or policy files.
3. **Hypothesis-driven diagnosis:** Reproduce the defect non-destructively (exact command, env, exit code, output) → rank 2–3 root-cause hypotheses → run the smallest falsifying probe → add a regression test before patching.
4. Classify each finding as **Invariant** (universal kit-wide rule/contract fix) vs. **Domain-specific** (project-only convention/memory update for `devflow-system-knowledge`). For source-kit fixes, edit canonical source once, verify instruction byte budgets (`PROCEDURE_MAX_BYTES`/`CORE_PROTOCOL_MAX_BYTES`), and rerun `devflow_runtime.validators.contracts`, `tools/assess_quality.py`, `tools/run_skill_evals.py --mode dry-run`, and `unittest discover -s tests`.
5. For installed-project diagnostics, report upstream fixes or safe recovery (`doctor --fix-safe`, `--upgrade`) instead of hand-editing managed files and breaking SHA-256 digests.
6. Assess multi-host ownership, upgrade/uninstall safety, and preservation of adopter edits; distinguish confirmed defects from hypotheses.

## Decision rules and boundaries

- Target is the DevFlow kit only—never modify adopter application code or treat installed runtime copies as editable source-kit authority.

## Output and handoff

Populate `templates/skill-diagnostics.md` at `docs/project/maintenance/{work_id}/skill-diagnostics.md`. Return the minimum portable handoff; suggest no automatic next skill.

## Acceptance checklist

- [ ] Maintenance target is strictly the kit, not the adopter application.
- [ ] Installer-managed files and project-owned files are cleanly distinguished.
- [ ] Failures include reproducible evidence; hypotheses are not asserted as facts.
- [ ] Multi-host install, upgrade, and uninstall safety evaluated; complete Shared completion checks in `.corebase-devflow/shared/policies/core-protocol.md`.
