# Runtime interfaces

CoreBase DevFlow ships a pure Python 3.9+ standard-library package (`runtime/devflow_runtime/`) with **zero third-party dependencies** and clean POSIX/Windows launchers (`corebase-devflow` and `corebase-devflow.cmd`).

## Ownership

| Package / module | Responsibility |
|---|---|
| `devflow_runtime/common.py` | Path containment, `.corebase-devflow/paths.json` & `local.json` resolution, bounded JSON parsing |
| `devflow_runtime/errors.py` | Structured `DevFlowError` (`DF_ERR_*`), remediation hints, 3-tier severities (`MUST_BLOCK`/`SHOULD_WARN`/`INFO`), exit codes (`0/1/2/3`), opt-in telemetry (`DEVFLOW_TELEMETRY=1`) |
| `devflow_runtime/limits.py` | Centralized size, line, depth, and file-budget constants |
| `devflow_runtime/tasks/` | Schema v2 JSON canonical ledger (`schema.py`), atomic locked store (`store.py`), transitions & `freshness_details` (`lifecycle.py`), `task` CLI |
| `devflow_runtime/context/` | Bounded source/outline/symbol/import/git-diff retrieval (`sources.py`, `retrieval.py`), priority assembly (`assembly.py`), handoff creation/compaction/embedding (`handoff.py`), metrics (`metrics.py`), 4-verb `context` CLI |
| `devflow_runtime/validators/` | Skill contracts, handoff graph & parity (`contracts.py`), work artifact validation (`artifacts.py`), inline context checks (`context_records.py`), unified `check` CLI |
| `devflow_runtime/workflow/` | Cost-aware routing (`router.py`), ID-anchored living SRS deltas (`living_specs.py`), cross-work impact (`impact.py`), work helpers (`helpers.py`), `workflow` CLI |
| `devflow_runtime/quality.py` | Stack preset init (`quality init`), gate validation, execution, CI ingestion, evaluation |
| `devflow_runtime/providers.py` | Explicit opt-in external provider registry (`list`, `check`, `run`) |
| `devflow_runtime/okf.py` | Open Knowledge Format (OKF v0.3) stdlib YAML 1.2 subset parser, trust/freshness derivation, bundle validator, and exporter |
| `devflow_runtime/doctor.py` | Installation manifest, version, and starter diagnostics (`--fix-safe`) |

## Exit codes

All CLI commands emit deterministic JSON (compact by default; `--human` for indented JSON) and use uniform exit codes:
- `0` — `OK` / `STRUCTURAL_PASS` (never implies human approval or semantic certification)
- `1` — Runtime / validation / I/O / schema error (`DF_ERR_*` with `remediation`)
- `2` — CLI argument / usage error (`argparse`)
- `3` — `REVIEW_REQUIRED` / `PARTIAL` / `BLOCKED` / stale verification / `MUST_BLOCK` findings

## Commands

Source launcher: `./runtime/bin/corebase-devflow` (Windows: `runtime\bin\corebase-devflow.cmd`).
Installed launcher: `./.corebase-devflow/bin/corebase-devflow` (Windows: `.corebase-devflow\bin\corebase-devflow.cmd`).

| Command group | Operations | Module |
|---|---|---|
| `context` | `get`, `assemble`, `handoff`, `metrics` | `devflow_runtime.context.cli` |
| `task` | `show`, `list`, `next`, `graph`, `validate`, `authorize`, `approve`, `start`, `progress`, `check`, `finish`, `block`, `verify`, `refresh`, `revise` | `devflow_runtime.tasks.cli` |
| `check` | Unified validator: `--work-id`, `--docs`, `--okf`, `--strict`, `--impact`, `--delta`, `--human` | `devflow_runtime.validators.check_cli` |
| `workflow` | `status`, `route`, `delta-preview`, `apply-delta`, `init-work [--quick\|--from-incident]`, `next`, `close-check`, `archive-check`, `archive`, `set-omission`, `set-delta` | `devflow_runtime.workflow.cli` |
| `impact` | `analyze` (supports `--changed-file`, `--changed-id`, `--base-revision`, cross-work `depends_on_work`) | `devflow_runtime.workflow.impact` |
| `quality` | `init`, `validate`, `evaluate`, `run`, `ingest` | `devflow_runtime.quality` |
| `providers` | `list`, `check`, `run --provider ID --action NAME [--work-id ID] --trust-project-registry` (exit `3` on `FAIL\|BLOCKED\|TIMEOUT`) | `devflow_runtime.providers` |
| `okf` | `validate [--dir PATH] [--include-work] [--strict] [--format json\|slim]`, `export --output PATH [--include-work] [--license SPDX]` | `devflow_runtime.okf` |
| `doctor` | Diagnostics (`doctor [--fix-safe\|--check-all]`) & document lifecycle (`lifecycle [--file PATH --propose STATE --authority NAME [--apply]]`) | `devflow_runtime.doctor` |

### Context CLI (`context`)

`context` exposes exactly four verbs:
- `context get`: `--file PATH` (with `--outline`, `--heading`, `--id`, `--symbol [--with-imports]`, `--lines`), `--section path.md#Heading` (repeatable), `--policy NAME.md` (repeatable, with `--heading`), `--git-diff REF`, `--work-id ID --task-id T001`, `--work-id ID --evidence`, `--format json|compact|slim`, `--short-hash`.
- `context assemble`: `--work-id ID --skill SKILL [--from-skill PREV] [--task-id T001] [--heading ROLE=H] [--source ROLE=PATH] [--not-applicable ROLE] [--max-context-bytes N] [--format json|compact|slim] [--short-hash] [--delta --session-id ID] [--check]`. Priority-ordered budgeting and auto-binding for `devflow-quality-verify`. Delta mode omits unchanged excerpts delivered under the same session ID. Use a new ID for a fresh session, host, or context reset. With no session ID, assembly returns full selected context. The disposable cache records emitted excerpts and never establishes a provider cache hit. `--check` appends structural work-check findings to the same response.
- `context handoff`: `--create [--validate]`, `--compact-summary [--prompt]`, `--embed PATH --work-id ID --record FILE`, `--resume --record FILE`.
- `context metrics`: `--selection FILE` (selected excerpt bytes & validated `host_telemetry`).

### Measurement and normalized cache accounting

`context metrics` accepts `host_telemetry` with optional `provider_id`, `host_id`, `cache_accounting: "total-input"`, `cache_write_tokens`, `turns`, and `accepted_tasks`. All supplied telemetry remains `HOST_REPORTED_UNAUDITED`; missing values stay `NOT_MEASURED`. See [context selection](../../shared/policies/context-selection.md#measurement-and-normalized-cache-accounting).

### Unified verification & workflow commands

```bash
corebase-devflow workflow init-work --type FEAT --slug oauth-refresh
corebase-devflow workflow init-work --type BUG --slug refresh-timeout --from-incident incidents/inc-42.md
corebase-devflow workflow route --profile standard --risk security
corebase-devflow workflow next --work-id FEAT-001
corebase-devflow check --work-id FEAT-001
corebase-devflow task approve --work-id FEAT-001 --actor "Jane Doe" --note "Reviewed" --expected DIGEST
corebase-devflow task check T001 --work-id FEAT-001 --expected DIGEST --authorization auth.json --run -- python3 -m unittest
corebase-devflow task verify T001 --work-id FEAT-001 --from-report --evidence evidence/CHECK.log --expected DIGEST --authorization auth.json
corebase-devflow quality init --stack python
corebase-devflow okf validate --include-work
corebase-devflow okf export --output dist/okf-bundle --license Apache-2.0
corebase-devflow doctor --fix-safe
```

## Maintainer commands

Maintainer tools stay in the source kit (`tools/install_skills.py`, `tools/assess_quality.py`, `tools/skill_evaluation.py`, `tools/run_skill_evals.py`, `tools/evaluate_pilot.py`) and run on plain Python 3.9+:

```bash
PYTHONPATH=runtime python3 -m devflow_runtime.validators.contracts
python3 tools/assess_quality.py
python3 tools/assess_quality.py --prompt-layout devflow-engineering-specify
python3 tools/assess_quality.py --benchmark-transport --repeats 5
python3 tools/assess_quality.py --benchmark-feature --host codex
python3 tools/run_skill_evals.py --mode dry-run
python3 tools/evaluate_pilot.py --dry-run
python3 -m unittest discover -s tests -v
```
