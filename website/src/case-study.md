---
title: Engineering Case Study — CoreBase DevFlow
description: Architecture decisions, zero-dependency runtime constraints, context engineering benchmarks, and verification design behind CoreBase DevFlow.
---

<script setup>
import { withBase } from 'vitepress'
</script>

# Engineering Case Study: CoreBase DevFlow

<span class="cb-eyebrow">Specification-driven development</span>

**CoreBase DevFlow — Repository-Native Specification-Driven Engineering Harness**

CoreBase DevFlow helps AI coding agents understand existing systems, produce testable specifications, implement authorized changes, verify actual outcomes and keep engineering knowledge current throughout the software lifecycle.

<div class="cb-metrics">
  <div class="cb-metric-card">
    <div class="cb-metric-value">0 Deps</div>
    <div class="cb-metric-label">Python 3.9+ Standard Library</div>
    <div class="cb-metric-detail">The local runtime uses the Python standard library. Your host provides the model and tools.</div>
  </div>
  <div class="cb-metric-card">
    <div class="cb-metric-value">52 / 52</div>
    <div class="cb-metric-label">Offline Skill Boundary Evals</div>
    <div class="cb-metric-detail">Every one of the 16 skills is validated against deterministic contract &amp; rubric scenarios.</div>
  </div>
  <div class="cb-metric-card">
    <div class="cb-metric-value">-77.9%</div>
    <div class="cb-metric-label">Context Transport Payload</div>
    <div class="cb-metric-detail">8,726 B (8 calls, 380.62 ms) reduced to 1,925 B (1 call, 52.86 ms) via slim batch transport.</div>
  </div>
  <div class="cb-metric-card">
    <div class="cb-metric-value">33 Diagrams</div>
    <div class="cb-metric-label">Spec-Backed Documentation</div>
    <div class="cb-metric-detail">Product, architecture, context, artifact ownership, and governance specs kept in-repo.</div>
  </div>
</div>

---

## 1. The Engineering Problem

Teams adopting AI coding agents in existing repositories run into four recurring failure modes:

1. **Ungrounded edits:** Agents guess requirements, invent APIs, or ignore prior architectural decisions because project knowledge is scattered.
2. **Context bloat:** Dumping entire files or large tool outputs into prompts wastes tokens, degrades reasoning, and increases latency.
3. **Hidden state & silent chaining:** Autonomous multi-step agents blur the line between planning, code modification, and human sign-off.
4. **Unverified "done" claims:** Free-form Markdown checklists drift from reality and conflate structural checks with semantic or production readiness.

---

## 2. Core Constraints & Architectural Decisions

### Decision A: Explicit Host vs. Runtime Trust Boundary
Rather than wrapping or replacing the coding host (Codex, Claude Code or OpenCode), DevFlow keeps **model execution, file tools, and execution permissions** strictly inside the host. The local `corebase-devflow` Python runtime handles deterministic operations: context assembly, template scaffolding, schema validation, and JSON task state transitions.

<figure class="cb-figure">
  <img :src="withBase('/visualizations/02-architecture/05-host-trust-boundaries.webp')" alt="Host Trust Boundaries" loading="lazy" />
  <figcaption>Diagram 05 — Separation between host-controlled model/permissions and the deterministic local harness runtime.</figcaption>
</figure>

### Decision B: Zero-Dependency Python 3.9+ Runtime
Adopter repositories span different languages, OSes, and restricted enterprise environments. Writing the entire runtime, installer, contract validator, and offline eval runner in **Python 3.9+ standard library only** eliminates dependency conflicts and keeps installation to a single idempotent command (`install.sh` with `--dry-run`, `--apply`, `--upgrade`, `--validate`, and `--uninstall`).

### Decision C: Canonical JSON Task Ledger (`implementation-tasks.json` v2)
Free-form task lists break down when multiple steps or sessions touch the same plan. DevFlow stores structured work under `artifacts/work/{work-id-and-name}/` (`FEAT-001`, `BUG-001`, `EN-001`) with a schema-validated JSON task ledger supporting:
- Deterministic dependency DAG (`task graph`, `task next`)
- Compare-and-swap (CAS) updates to prevent silent overwrites
- Explicit separation of **plan**, **authorization** (`task approve --actor --note`, `task authorize`), **execution**, and **verification** (`task check --run`, `task verify --from-report`)

<figure class="cb-figure">
  <img :src="withBase('/visualizations/06-artifacts-and-traceability/27-task-dependencies-and-execution-authorization.webp')" alt="Task Dependencies and Execution Authorization" loading="lazy" />
  <figcaption>Diagram 27 — Deterministic task DAG, CAS locking, and explicit authorization gates.</figcaption>
</figure>

### Decision D: Bounded Context Retrieval & Slim Batch Transport
Each of the 16 skills declares an explicit `references/contract.json` specifying its required and conditional inputs. Instead of reading whole directories, the runtime runs an eight-phase bounded retrieval pipeline with progressive disclosure (Levels 1–3) and `--format slim` batch transport.

<figure class="cb-figure">
  <img :src="withBase('/visualizations/05-context-and-knowledge/22-progressive-context-disclosure.webp')" alt="Progressive Context Disclosure" loading="lazy" />
  <figcaption>Diagram 22 — Progressive context disclosure (Levels 1–3) and slim batch transport.</figcaption>
</figure>

---

## 3. Measured Outcomes & Honest Boundaries

| Benchmark / Check | Command | Measured Result |
|---|---|---|
| Skill boundary & rubric evals (16 skills) | `python3 tools/run_skill_evals.py --mode dry-run` | **52 / 52 PASS** (offline synthetic boundary checks) |
| Context transport (8-source fixture, 5 repeats) | `python3 tools/assess_quality.py --benchmark-transport` | `individual_default`: **8,726 B / 8 calls / 380.62 ms** → `batch_slim`: **1,925 B / 1 call / 52.86 ms** (**-77.9% bytes**, **-86.1% latency**) |
| Scripted feature context selection | `python3 tools/assess_quality.py --benchmark-feature` | **113 B** selected from **3,754 B** full source (`~57.35 ms` fresh assembly) |

### Measuring a specification separately from its implementation

Consider an order cancellation. A specification can say “restore inventory” without saying whether a retry may restore it twice. Before coding, reviewers use the first specification to predict the outcome. After delivery, they replay the request and independently inspect stock and refund records. A later fix does not erase a missed requirement in the first review.

The [paired study](/docs/guides/live-pilot-evaluation#paired-specification-study) compares methods on the same tasks and project revisions. Run this from the kit root to generate a blank worksheet for DevFlow and GitHub Spec Kit:

```bash
python3 tools/evaluate_pilot.py --worksheet devflow spec_kit --output study.json
```

The 30 records represent five scenarios, three repetitions and two methods. They are **not completed trials**. The evaluator reports specification and delivery outcomes separately, retains failed attempts and withholds paired differences when a method is missing.


::: info Explicit Verification Scope
Dry-run evaluations and offline benchmarks verify deterministic file-boundary invariants and payload sizes (`model_executed: false`, `actual_model_tokens: NOT_MEASURED`, `semantic_review: NOT_EVALUATED`). Structural `PASS` (`exit 0`) never certifies semantic correctness or production readiness; live model token/cost outcomes require external pilot runs.
:::

---

## 4. Verification & Testing Architecture

The kit repository itself ships with an automated regression suite covering:
- **Installer & distribution lifecycle** (`tests/test_distribution.py`, `tests/test_installer_and_doctor.py`): greenfield/brownfield installs, concurrent host installs (Codex + Claude), SHA-256 manifest verification, and clean uninstall preserving user-owned files.
- **Security & fuzzing** (`tests/test_security_fuzz.py`): path traversal, malformed JSON, and boundary handling.
- **Context & slim transport** (`tests/test_context_and_slim.py`, `tests/test_context_cost.py`).
- **Task ledger & workflow gates** (`tests/test_tasks.py`, `tests/test_workflow_and_check.py`).
- **Contracts & offline evals** (`tests/test_contracts_and_evals.py`).

<figure class="cb-figure">
  <img :src="withBase('/visualizations/07-quality-and-governance/30-evidence-and-quality-gates.webp')" alt="Evidence and Quality Gates" loading="lazy" />
  <figcaption>Diagram 30 — Evidence-backed verification, structural checks, and human approval boundaries.</figcaption>
</figure>

---

## 5. Creator & Portfolio Context

<AuthorCard />

## 6. Explore Further

- [Product Overview](/) — Feature summary and quick install
- [5-Minute Quickstart](/docs/quickstart) — Try DevFlow in an existing repo
- [Architecture Specification](/docs/specs/architecture) — Deep technical spec
- [33 Architecture Diagrams](/visualizations) — Full visual walkthrough
- [GitHub Repository](https://github.com/thaihai-swe/corebase-devflow) — Source code, tests, and eval suite
