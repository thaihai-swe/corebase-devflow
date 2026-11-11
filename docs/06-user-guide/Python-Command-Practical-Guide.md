# CoreBase DevFlow — Complete Python & Bash Command Practical Guide

> **Basis:** inspected `corebase-devflow-engineering-assurance-upgraded.zip` (the latest available implementation package for this guide). This is a companion to the 16 manually invoked skills. It documents the installed central launcher plus the kit-only Python CLI scripts used in installation, assurance, context engineering, verification, maintenance, and release packaging.
>
> **Output honesty:** Example JSON is *illustrative* and shortened where noted. Exact terminal output depends on installed files, source snapshots, fixtures and host setup. No example in this guide should be represented as a live run without execution evidence.

## Quick start

```bash
# From the DevFlow kit checkout:
bash install.sh --host codex --target /path/to/my-project --apply

# From the installed target project:
cd /path/to/my-project
./.corebase-devflow/bin/corebase-devflow --help
./.corebase-devflow/bin/corebase-devflow doctor
```

**Terminology:** *Kit checkout* means extracted source distribution; *installed project* means your software repository after `install.sh`. Most `assurance` and `context` utilities are read-only. The provider `run` operation and installer `apply`/`uninstall` can modify systems; permissions and backups matter.

## Command-to-skill map

| Skill / group | Main relevant commands | Reason |
|---|---|---|
| Product Init | installer `--apply`, `--template-diff`, `assurance lifecycle` | Initialize and preserve project documents |
| Product Discover | `context plan`, `inspect`, `assure` | Ground discovery in declared sources |
| Product Define | `context plan`, `assurance lifecycle` | Update documented product definition safely |
| Architecture Design | `context inspect`, `symbol`, `assurance lifecycle` | Read design evidence; check canonical starter status |
| Architecture Decision | `context plan`, `assure`, `handoff` | Preserve decision provenance and handoff |
| Planning Roadmap | `context plan`, `assurance lifecycle` | Trace constraints and manage roadmap status |
| Planning Milestone | `context assure`, `handoff` | Verify milestone inputs and handoff |
| Engineering Specify | `context plan`, `assurance consistency`, `evaluate` | Requirements and criteria checks |
| Engineering Design | `context inspect`, `symbol`, `assurance consistency` | Read code evidence and find criterion gaps |
| Engineering Tests | `assurance consistency`, `evaluate` | Find missing test criteria |
| Development Tasks | `context assure`, `handoff` | Task evidence and continuity |
| Development Implement | `context inspect`, `symbol`, `assurance metrics`, `validate artifacts` | Scoped coding context and implementation evidence |
| Quality Verify | `assurance consistency`, `assurance evaluate`, `validate artifacts` | Structured verification |
| Quality Release | `validate artifacts`, `context handoff` | Preflight and release-readiness evidence |
| System Knowledge | `context resume`, `inspect`, `assurance feedback` | Document proven knowledge and learn from evidence |
| System Maintain | `doctor`, `template-diff`, feedback, kit tests and packaging | Health, upgrades and maintainer safeguards |

**Important:** The table is a recommended mapping of available utilities. It does not mean the skill currently executes each one automatically. The user still manually invokes each skill.

## Result and exit-code cheat sheet

| Command family | Success | Review / warning | Error | Caution |
|---|---|---|---|---|
| `assurance` / `doctor` | `PASS`, code `0` | `WARN`, code `0` | `FAIL`, code `1`; malformed input usually `2` | Warnings need review even if exit is zero |
| `context plan/assure/resume/handoff` | Usually code `0` | Review/blocker code `2` | Tool error code `1` | Status names vary by operation |
| `validate artifacts` | Code `0` | Warnings usually code `0` | Code `1`, or `2` on tool failure | `--strict` makes warnings fail |
| Kit scripts | Varies | Varies | Nonzero | Inspect each tool's specific report |

---
## 01 — Installation (apply)

**Where it runs:** DevFlow kit checkout  

**Purpose:** Install or update host skills, central runtime and project starter files.  

**Relevant skills:** All 16 (installation prerequisite)

**Command**

```bash
bash install.sh --host codex --target /path/to/my-project --apply
```

**Illustrative result**

```json
{"shared_runtime":".corebase-devflow", "installed_hosts":["codex"], "folders":["docs/01-product", "docs/03-architecture"], "files":["...file actions..."]}
```

**How to interpret:** The actual response is a verbose JSON manifest of planned/applied file actions; these fields and paths are shortened here.

**Product impact:** Sets up a repeatable workspace and initializes standard starter documents without claiming the project is complete.

**Boundary / limitation:** Kit checkout only; preserves existing project-owned documents. `--host claude` installs Claude host layout.

---

## 02 — Preview installation (dry-run)

**Where it runs:** DevFlow kit checkout  

**Purpose:** Inspect planned file actions without writing.  

**Relevant skills:** System Maintain / installer maintainer

**Command**

```bash
bash install.sh --host codex --target /path/to/my-project --dry-run
```

**Illustrative result**

```json
{"shared_runtime":".corebase-devflow", "files":["...planned actions..."]}
```

**How to interpret:** Review the actions before making changes.

**Product impact:** Safer adoption in existing repositories.

**Boundary / limitation:** Check the complete JSON, not only this abbreviated illustration.

---

## 03 — Verify installation (validate)

**Where it runs:** DevFlow kit checkout  

**Purpose:** Check the installation against the managed manifest.  

**Relevant skills:** System Maintain

**Command**

```bash
bash install.sh --host codex --target /path/to/my-project --validate
```

**Illustrative result**

```json
{"installed_hosts":["codex"], "files":["...validation actions..."]}
```

**How to interpret:** Review actual per-file statuses for missing or modified managed files.

**Product impact:** Detects drift or incomplete installation.

**Boundary / limitation:** Not a validation of project engineering quality.

---

## 04 — Compare starter templates

**Where it runs:** DevFlow kit checkout  

**Purpose:** Report differences between distributed starter documents and project-owned copies without changing either.  

**Relevant skills:** Product Init, System Maintain

**Command**

```bash
bash install.sh --host codex --target /path/to/my-project --template-diff
```

**Illustrative result**

```json
{"starter_comparison":[{"path":"docs/01-product/product-definition.md","status":"CUSTOMIZED","source_sha256":"<digest>"}]}
```

**How to interpret:** CUSTOMIZED means content differs; MISSING means absent; UNCHANGED means equivalent.

**Product impact:** Allows controlled upgrades of templates while protecting authored content.

**Boundary / limitation:** Comparison does not merge changes. `<digest>` is illustrative.

---

## 05 — Uninstall managed DevFlow files

**Where it runs:** DevFlow kit checkout  

**Purpose:** Remove kit-managed installed files with preservation logic.  

**Relevant skills:** System Maintain / installer maintainer

**Command**

```bash
bash install.sh --host codex --target /path/to/my-project --uninstall
```

**Illustrative result**

```json
{"installed_hosts":[],"files":["...removed or preserved actions..."]}
```

**How to interpret:** Inspect the full action report; project-owned documents are outside the managed runtime removal scope.

**Product impact:** Supports reversible installation.

**Boundary / limitation:** Back up project data and review uninstall effects before using on important repositories.

---

## 06 — Initialize without starter workspace

**Where it runs:** DevFlow kit checkout  

**Purpose:** Install host and runtime without initializing project docs/artifacts.  

**Relevant skills:** System Maintain / advanced adopter

**Command**

```bash
bash install.sh --host codex --target /path/to/my-project --apply --no-init
```

**Illustrative result**

```json
{"shared_runtime":".corebase-devflow","folders":["...runtime folders only..."]}
```

**How to interpret:** No project-owned document scaffold should be produced by initialization.

**Product impact:** Supports integration into prestructured projects.

**Boundary / limitation:** Skill-required starter documents may then be absent; workflows must handle that explicitly.

---

## 07 — CLI help and command discovery

**Where it runs:** Installed project  

**Purpose:** Show available installed commands and syntax.  

**Relevant skills:** All 16

**Command**

```bash
./.corebase-devflow/bin/corebase-devflow --help
./.corebase-devflow/bin/corebase-devflow context --help
./.corebase-devflow/bin/corebase-devflow assurance --help
```

**Illustrative result**

```text
usage: corebase-devflow ...
... available operations ...
```

**How to interpret:** Use the exact subcommand help rather than guessing flag names.

**Product impact:** Reduces command syntax errors and supports onboarding.

**Boundary / limitation:** Help text is not proof that a command was exercised successfully.

---

## 08 — Context plan

**Where it runs:** Installed project  

**Purpose:** Produce a source-role context plan from an explicit request JSON and a named skill.  

**Relevant skills:** All 16, especially Engineering Specify/Design and Development Implement

**Command**

```bash
./.corebase-devflow/bin/corebase-devflow context plan --skill devflow-engineering-design --work-id M1-F01 --request request.json
```

**Example input / prerequisites**

```json
{"source_bindings":{}, "request_summary":"Design session expiration", "...":"Use the actual schema in the kit contract"}
```

**Illustrative result**

```json
{"context_assurance":{"blocking_questions":["...unresolved required source..."]},"...":"additional planning fields"}
```

**How to interpret:** Inspect source bindings, relevance rationale, and blocking questions. A nonempty blocking_questions list returns exit code 2.

**Product impact:** Makes required inputs and source selection auditable.

**Boundary / limitation:** Does not execute the skill, search the network, or prove source relevance.

---

## 09 — Inspect bounded file excerpt

**Where it runs:** Installed project  

**Purpose:** Read a limited range of an explicitly selected source file.  

**Relevant skills:** Engineering, Development, Quality, System Knowledge

**Command**

```bash
./.corebase-devflow/bin/corebase-devflow context inspect --file src/auth/session.py --start-line 1 --lines 20
```

**Illustrative result**

```json
{"...":"numbered source excerpt", "...":"path and range metadata"}
```

**How to interpret:** Use the returned numbered lines as evidence for engineering decisions.

**Product impact:** Prevents unnecessary whole-file loading and encourages precise citations.

**Boundary / limitation:** Maximum 80 lines per request; redaction is best effort and not a secret-access policy.

---

## 10 — Find source symbol

**Where it runs:** Installed project  

**Purpose:** Locate a named definition in a selected code file.  

**Relevant skills:** Architecture Design, Engineering Design, Development Implement

**Command**

```bash
./.corebase-devflow/bin/corebase-devflow context symbol --file src/auth/session.py --name expire_session
```

**Illustrative result**

```json
{"...":"symbol location and bounded evidence"}
```

**How to interpret:** Python symbol lookup uses AST; other languages may get bounded text fallback.

**Product impact:** Improves navigation to relevant implementation details.

**Boundary / limitation:** A symbol match is not cross-file dependency or semantic correctness proof.

---

## 11 — Context assurance preflight

**Where it runs:** Installed project  

**Purpose:** Check a supplied context record for evidence and source integrity.  

**Relevant skills:** All 16 when recorded context is used

**Command**

```bash
./.corebase-devflow/bin/corebase-devflow context assure --record context-record.json
```

**Illustrative result**

```json
{"status":"BLOCKED","...":"blocking findings"}
```

**How to interpret:** Review blockers, source hashes and evidence statuses. BLOCKED returns exit 2.

**Product impact:** Reduces false claims about source freshness and required source coverage.

**Boundary / limitation:** Hash and file checks cannot determine conceptual accuracy or permission to use a source.

---

## 12 — Resume existing work

**Where it runs:** Installed project  

**Purpose:** Check whether a prior context/continuity receipt needs reinspection.  

**Relevant skills:** All 16 when resuming

**Command**

```bash
./.corebase-devflow/bin/corebase-devflow context resume --record prior-receipt.json
```

**Illustrative result**

```json
{"status":"REVIEW_REQUIRED","recheck_required":true,"...":"changed source detail"}
```

**How to interpret:** Changed or unknown state requires recheck; exit 2 indicates review.

**Product impact:** Makes interrupted work safer without background memory orchestration.

**Boundary / limitation:** Does not automatically resume or invoke a skill.

---

## 13 — Validate handoff receipt

**Where it runs:** Installed project  

**Purpose:** Check structural completeness and freshness of a handoff record.  

**Relevant skills:** Planning, Engineering, Development, Quality

**Command**

```bash
./.corebase-devflow/bin/corebase-devflow context handoff --record handoff.json
```

**Illustrative result**

```json
{"status":"REVIEW_REQUIRED","...":"handoff findings"}
```

**How to interpret:** A review-required handoff returns exit 2 and needs manual resolution.

**Product impact:** Prevents premature continuation with incomplete or stale records.

**Boundary / limitation:** Does not automatically select or invoke the next skill.

---

## 14 — Context excerpt metrics

**Where it runs:** Installed project  

**Purpose:** Measure selected excerpts and recorded token telemetry in a supplied context selection.  

**Relevant skills:** Engineering, Development, System Maintain

**Command**

```bash
./.corebase-devflow/bin/corebase-devflow context metrics --selection context-selection.json
```

**Illustrative result**

```json
{"...":"selected source counts and excerpt bytes","host_reported_input_tokens":"NOT_MEASURED"}
```

**How to interpret:** Excerpt bytes/chars are observed; tokens require real host telemetry.

**Product impact:** Supports bounded-context improvement and transparent measurement.

**Boundary / limitation:** Not an independent benchmark of response quality.

---

## 15 — Document lifecycle

**Where it runs:** Installed project  

**Purpose:** Check starter statuses and proposed transitions, without changing documents.  

**Relevant skills:** Product Define, Architecture Design, Engineering Design, Planning Roadmap

**Command**

```bash
./.corebase-devflow/bin/corebase-devflow assurance lifecycle
./.corebase-devflow/bin/corebase-devflow assurance lifecycle --file docs/01-product/product-definition.md --propose ACCEPTED
```

**Illustrative result**

```json
{"status":"FAIL","operation":"lifecycle","findings":[{"level":"ERROR","code":"INVALID_TRANSITION","path":"docs/01-product/product-definition.md","detail":"NOT_STARTED -> ACCEPTED"}],"proposals":[]}
```

**How to interpret:** The transition is invalid from NOT_STARTED; even a valid proposal is never applied automatically.

**Product impact:** Protects document lifecycle integrity and human acceptance authority.

**Boundary / limitation:** Only predefined starter file paths have canonical owner rules; acceptance review is external.

---

## 16 — Acceptance-criterion consistency

**Where it runs:** Installed project  

**Purpose:** Compare criterion IDs across available feature specification, design and tests.  

**Relevant skills:** Engineering Specify/Design/Tests, Quality Verify

**Command**

```bash
./.corebase-devflow/bin/corebase-devflow assurance consistency --work-id M1-F01
```

**Illustrative result**

```json
{"status":"WARN","operation":"consistency","findings":[{"level":"WARNING","code":"TEST_AC_GAP","path":"test-specification.md","detail":"AC-003"}],"artifacts":{"...":"file IDs and SHA-256 digests"}}
```

**How to interpret:** A warning means AC-003 appears in the feature spec but not in the existing test spec.

**Product impact:** Catches missing cross-artifact links before handoff.

**Boundary / limitation:** ID coverage does not prove tests satisfy requirement semantics.

---

## 17 — Assurance context comparison

**Where it runs:** Installed project  

**Purpose:** Compare two selected-source lists while preserving declared required sources.  

**Relevant skills:** Development Implement, System Maintain

**Command**

```bash
./.corebase-devflow/bin/corebase-devflow assurance metrics --selection optimized.json --baseline baseline.json
```

**Example input / prerequisites**

```json
{"selected":["milestones/M1-core-runtime/features/M1-F01-lifecycle/feature.md","src/auth/session.py"],"required":["milestones/M1-core-runtime/features/M1-F01-lifecycle/feature.md","src/auth/session.py"]}
```

**Illustrative result**

```json
{"status":"PASS","operation":"metrics","findings":[],"selection":{"selected_sources":2,"selected_bytes":12000,"required_sources":2,"missing_required":[]},"comparison":{"comparable_required_sources":true,"selected_byte_delta":-18000,"actual_token_delta":"NOT_MEASURED","quality_comparison":"NOT_MEASURED"}}
```

**How to interpret:** Illustrative values: baseline 30,000 bytes, optimized 12,000; required sources preserved.

**Product impact:** Enables honest measurement of context overhead.

**Boundary / limitation:** Source bytes are not model tokens or proof of equal output quality.

---

## 18 — Deterministic output evaluation

**Where it runs:** Installed project  

**Purpose:** Evaluate a produced artifact against supplied exact expectations.  

**Relevant skills:** Engineering Specify/Design/Tests, Quality Verify, System Maintain

**Command**

```bash
./.corebase-devflow/bin/corebase-devflow assurance evaluate --case-file evaluation.json
```

**Example input / prerequisites**

```json
{"checks":[{"path":"milestones/M1-core-runtime/features/M1-F01-lifecycle/feature.md","contains":["## Acceptance Criteria","AC-002"],"must_not_contain":["TODO"]}]}
```

**Illustrative result**

```json
{"status":"FAIL","operation":"evaluate","findings":[{"level":"ERROR","code":"MISSING_EXPECTATION","path":"milestones/M1-core-runtime/features/M1-F01-lifecycle/feature.md","detail":"AC-002"}],"evaluation_type":"deterministic_only","model_behavior":"NOT_RUN"}
```

**How to interpret:** The file lacks the literal expected marker AC-002.

**Product impact:** Gives repeatable regression checks for skill output structure.

**Boundary / limitation:** Does not execute a model or judge correctness of architecture reasoning.

---

## 19 — Structured feedback validation

**Where it runs:** Installed project  

**Purpose:** Validate feedback shape and local evidence paths without saving or acting on the feedback.  

**Relevant skills:** System Maintain, System Knowledge, Quality Verify

**Command**

```bash
./.corebase-devflow/bin/corebase-devflow assurance feedback --record feedback.json
```

**Example input / prerequisites**

```json
{"skill":"devflow-engineering-design","work_id":"M1-F01","observed_issue":"Missing timeout scenario","source_refs":["milestones/M1-core-runtime/features/M1-F01-lifecycle/technical-design.md"],"suggested_improvement":"Add failure-path checklist","review_state":"PROPOSED"}
```

**Illustrative result**

```json
{"status":"PASS","operation":"feedback","findings":[],"feedback_mutated":false}
```

**How to interpret:** PASS means the record is well-formed and its source references resolve; it does not confirm the claim is correct.

**Product impact:** Creates a disciplined basis for improving weak skill procedures.

**Boundary / limitation:** Feedback must be reviewed and incorporated manually.

---

## 20 — Harness doctor

**Where it runs:** Installed project  

**Purpose:** Diagnose installed manifest, managed files, registered hosts and standard starters.  

**Relevant skills:** System Maintain; helpful to all users

**Command**

```bash
./.corebase-devflow/bin/corebase-devflow doctor
```

**Illustrative result**

```json
{"status":"WARN","operation":"doctor","findings":[{"level":"WARNING","code":"MISSING_STARTER","path":"docs/01-product/product-definition.md","detail":"Starter not initialized"}]}
```

**How to interpret:** Identify exact installation problems from the findings array.

**Product impact:** Speeds up troubleshooting and onboarding.

**Boundary / limitation:** PASS applies only to implemented diagnostics, not host skill correctness.

---

## 21 — Artifact structural validation

**Where it runs:** Installed project  

**Purpose:** Validate the selected work artifact set and report errors/warnings.  

**Relevant skills:** Development Implement, Quality Verify, Quality Release

**Command**

```bash
./.corebase-devflow/bin/corebase-devflow validate artifacts --work-id M1-F01 --json
./.corebase-devflow/bin/corebase-devflow validate artifacts --work-id M1-F01 --strict --json
```

**Illustrative result**

```json
{"work_id":"M1-F01","errors":0,"warnings":1,"structural_status":"PASS","engineering_approval":"NOT_EVALUATED","findings":[{"level":"WARNING","path":"...","message":"..."}]}
```

**How to interpret:** Without --strict, warnings do not cause FAIL; with --strict they do.

**Product impact:** Strengthens evidence structure before release-readiness work.

**Boundary / limitation:** Structural PASS is not engineering or release approval.

---

## 22 — Provider registry inspection

**Where it runs:** DevFlow kit checkout (maintainer/authorized integration)  

**Purpose:** Inspect optional provider registrations and availability.  

**Relevant skills:** System Maintain; relevant integration-skilled work

**Command**

```bash
python3 tools/providers.py list --root /path/to/project
python3 tools/providers.py check --root /path/to/project --provider PROVIDER_ID
```

**Illustrative result**

```json
{"...":"provider entries or availability status"}
```

**How to interpret:** Use the actual provider registry to identify valid provider IDs.

**Product impact:** Keeps external tooling explicit and auditable.

**Boundary / limitation:** Do not assume providers are configured. Registry checks are not the same as running actions.

---

## 23 — Explicit provider command execution

**Where it runs:** DevFlow kit checkout; executable action  

**Purpose:** Run a configured provider action only when separately authorized.  

**Relevant skills:** System Maintain or user-authorized engineering verification

**Command**

```bash
python3 tools/providers.py run --root /path/to/project --provider PROVIDER_ID --action ACTION_ID --trust-project-registry --timeout 60 -- ARG
```

**Illustrative result**

```json
{"status":"PASS","command":["..."],"exit_code":0,"stdout":"...","stderr":""}
```

**How to interpret:** PASS means that particular command returned 0, not that the broader engineering task is approved.

**Product impact:** Supports authorized external verification using explicit provider definitions.

**Boundary / limitation:** This command actually executes subprocesses. Review registry trust, user permission and side effects before running.

---

## 24 — Kit contract checker

**Where it runs:** DevFlow kit checkout (maintainer)  

**Purpose:** Check the 16 skill package contracts and active documentation references.  

**Relevant skills:** System Maintain / kit maintainer

**Command**

```bash
python3 tools/check_contracts.py
```

**Illustrative result**

```text
Contract/reference verification report; success or failures appear on stdout.
```

**How to interpret:** Investigate reported missing paths, malformed contracts, or broken references.

**Product impact:** Guards distributable kit structure.

**Boundary / limitation:** No LLM model behavior is executed.

---

## 25 — Kit structural assessment

**Where it runs:** DevFlow kit checkout (maintainer)  

**Purpose:** Run offline requirement/skill documentation mapping assessment.  

**Relevant skills:** System Maintain / kit maintainer

**Command**

```bash
python3 tools/assess_quality.py --root .
python3 tools/assess_quality.py --root . --output assessment.json
```

**Illustrative result**

```json
{"schema":"devflow-offline-assessment-v1","structural_status":"PASS","numeric_quality_score":null,"external_host_discovery":"NOT_EVALUATED","project_pilots":"NOT_EVALUATED"}
```

**How to interpret:** PASS indicates matching prescribed structural checks, not a 100/100 quality score.

**Product impact:** Tracks structural completeness honestly.

**Boundary / limitation:** Real coding-host pilots and approvals are outside this check.

---

## 26 — Controlled context benchmark

**Where it runs:** DevFlow kit checkout (maintainer)  

**Purpose:** Compare context source selection strategies using a labeled fixture.  

**Relevant skills:** System Maintain / context quality testing

**Command**

```bash
python3 tools/assess_quality.py --compare-context context-comparison.json
```

**Illustrative result**

```json
{"schema":"devflow-context-comparison-v1","basis":"same-snapshot-offline-selection","model_quality":"NOT_EVALUATED","results":["...per-task strategy measurements..."]}
```

**How to interpret:** Compare required-source coverage and selected-byte counts, not invented token savings.

**Product impact:** Enables repeatable offline context engineering experiments.

**Boundary / limitation:** Fixture-labeled relevance cannot demonstrate actual model performance.

---

## 27 — Kit release ZIP builder

**Where it runs:** DevFlow kit checkout (maintainer)  

**Purpose:** Produce a deterministic archive from allowed kit files.  

**Relevant skills:** System Maintain / release maintainer

**Command**

```bash
python3 tools/build_release.py --output /tmp/corebase-devflow-release.zip
```

**Illustrative result**

```text
Created 200 files in /tmp/corebase-devflow-release.zip
```

**How to interpret:** The file count is illustrative and varies with included kit content.

**Product impact:** Reproducible packaging for distribution.

**Boundary / limitation:** The build itself is not a release approval or a guarantee of behavioral quality.

---

## 28 — Offline Python regression tests

**Where it runs:** DevFlow kit checkout (maintainer)  

**Purpose:** Execute provided self-tests for installer, harness, assurance and skill contracts.  

**Relevant skills:** System Maintain / maintainer

**Command**

```bash
python3 -m unittest discover -s tools -p "*selftest.py" -v
```

**Illustrative result**

```text
Ran N tests in ...s

OK
```

**How to interpret:** N depends on the package and test discovery. Inspect failures before distributing.

**Product impact:** Guards known regressions and known negative cases.

**Boundary / limitation:** Unit tests do not substitute for a real Codex/Claude engineering pilot.

---

## How the product should use the commands

1. The user **manually invokes one skill** (no automatic next-skill selection).
2. That skill obtains the required source context using its contract and, where relevant, `context` commands.
3. It performs engineering work in the coding host, writing only its owned documents and work artifacts.
4. It runs **applicable** deterministic checks (`assurance`, `validate artifacts`) as part of the selected task; it must not interpret structural PASS as semantic approval.
5. It reports exactly which commands ran, with exit codes, findings, artifact paths, unresolved blockers, and explicit `NOT_RUN` items.
6. The user decides whether to invoke another skill.

### Suggested execution receipt to include in existing work artifacts

```json
{
  "skill": "devflow-engineering-tests",
  "work_id": "M1-F01",
  "checks": [
    {
      "command": "./.corebase-devflow/bin/corebase-devflow assurance consistency --work-id M1-F01",
      "status": "WARN",
      "exit_code": 0,
      "finding_codes": ["TEST_AC_GAP"],
      "evidence_ref": "milestones/M1-core-runtime/features/M1-F01-lifecycle/verification-report.md"
    }
  ],
  "engineering_approval": "NOT_EVALUATED",
  "next_skill_invoked": false
}
```

This receipt is a **recommended documentation pattern**, not a claim that every skill currently writes this exact schema.

### Practical safety boundaries

- Do not pass arbitrary repository files into provider execution without explicit trust and authorization.
- Do not claim a PASS was executed without a captured result; use `NOT_RUN` or `BLOCKED` when appropriate.
- Do not confuse context sizes or bytes with actual model tokens, model quality, latency, or cost.
- Do not confuse reference-ID matching with requirements/test semantic correctness.
- Do not treat lifecycle proposals as document edits or approvals.
- Do not overwrite project-owned starter documents while upgrading the kit.
- Keep the product model-agnostic, host-driven, and strictly manual with exactly 16 skills.

## Source implementation paths

The commands above were checked against these scripts in the package:

```text
install.sh
tools/install_skills.py
tools/context_harness.py
tools/engineering_assurance.py
tools/validate_artifacts.py
tools/providers.py
tools/check_contracts.py
tools/assess_quality.py
tools/build_release.py
tools/*selftest.py
```

The installed launcher wraps a subset of those scripts inside `.corebase-devflow/`. Kit-only maintainer scripts are not necessarily copied into the target project. Consult `--help` and the installed `manifest.json` to identify exactly what is available.
