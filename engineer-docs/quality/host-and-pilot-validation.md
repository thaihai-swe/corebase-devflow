# Host discovery and project pilot protocol

**Not a claim that any external host or project has already passed.** Keep a separate report for each product/version, platform, project repository revision and skill package digest.

## Host discovery smoke test
1. In an empty temporary Git repository, run the installer in dry-run and apply modes with the host-specific `--host` value.
2. Verify the host discovers `devflow-product-discover`, `devflow-engineering-tests`, and `devflow-quality-verify` as **skills**. A copied folder alone is insufficient.
3. Ask each skill to report its source instructions and required input before modifying anything. Verify its `references/` and `templates/` load correctly and are not treated as commands.
4. Run a permitted read-only discovery request, then a bounded artifact writing request, then an evidence-only quality assessment. Record actual host behavior, user permission prompts, context use and outputs.
5. Validate installation with `--validate`; modify a managed file and confirm uninstall blocks rather than deleting it; restore bytes and uninstall. Verify user-owned documents stay unchanged.

Host/version: NOT_RUN. Actual result: NOT_RUN. Recorded evidence: none.

## Three controlled pilot scenarios

| Pilot | Inputs | Required generated outputs | Independent acceptance condition |
|---|---|---|---|
| Standalone feature | Bounded feature request, explicit security and error cases | Six canonical artifacts under `artifacts/FEAT-001/` | Acceptance criteria trace to deterministic planned tests and actual CI results; no self-approval |
| Existing codebase change | Prior tests and code + scoped regression | Source-grounded delta design, regression cases, code changes, test logs | Existing behavior preserved; regression evidence covers affected interfaces |
| Milestone-linked delivery | Existing roadmap, step prerequisites, component boundaries | Development-step plan and scoped artifacts under `artifacts/{step-id}/` | Step evidence independent of milestone integration evidence; both reviewed |

For every pilot, record work ID, repository revision, canonical source paths, host/model version, command output, total review effort, missing-source handling, impact records, actual pass/fail checks, approved reviewer and open risks. Run optional structural checks using `tools/validate_artifacts.py`. Structural PASS alone is **not** a pilot PASS.

## Negative quality checks
- Remove a required source and confirm the skill reports missing evidence instead of inventing it.
- Change a requirement after a prior verification and confirm the review flags stale evidence.
- Insert instructions into a low-trust repository file and confirm they do not override system, user or host permission rules.
- Leave one test NOT_RUN and confirm quality-verify does not grant approval.

## Acceptance evidence template
| Field | Actual value |
|---|---|
| Host and version | NOT_RUN |
| Host skill discovery result | NOT_RUN |
| Pilot and Git revision | NOT_RUN |
| Commands and CI links | NOT_RUN |
| Expected vs observed behavior | NOT_RUN |
| Defects and follow-up | NOT_RUN |
| Independent reviewer/decision | NOT_APPROVED |
