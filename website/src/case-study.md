---
title: Engineering Case Study — CoreBase DevFlow
description: Architecture decisions, zero-dependency runtime constraints, context engineering benchmarks, and verification design behind CoreBase DevFlow.
---

<script setup>
import { withBase } from 'vitepress'
</script>

# Engineering Case Study: CoreBase DevFlow

<span class="cb-eyebrow">Specification-driven development</span>

**CoreBase DevFlow — Repository-Native AI Specification-Driven Engineering Harness**

CoreBase DevFlow helps AI coding agents understand existing systems, produce testable specifications, implement authorized changes, verify actual outcomes and keep engineering knowledge current throughout the software lifecycle.

The agent reasons about the change. The local runtime checks repository state. Project tools exercise behavior. People decide what to accept and release. See the [full architecture and workflows](/docs/guides/full-architecture).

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
The runtime uses only the Python standard library. The host supplies model access and permissions. Projects keep their own build and test tools. The optional `AGENTS.md` starter contains general engineering defaults, not a required DevFlow workflow. Installation preserves existing project instructions.

### Decision C: Match planning to the change

For a bounded fix, record why unnecessary planning artifacts can be omitted. Independent verification still needs evidence and a baseline tied to the reviewed files. Missing justification is not an omission. See [adaptive work](/docs/guides/adaptive-work).

For dependent tasks, `artifacts/work/{work-id-and-name}/implementation-tasks.json` records the plan. Approval and task authorization are separate. The runtime checks prerequisites and detects conflicting updates. Once a ledger exists, the lightweight path cannot bypass it.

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

## 3. What you can reproduce

Run these commands from a source checkout. Record the revision and environment alongside results rather than treating timings from another machine as a baseline.

| Command | What to inspect |
| --- | --- |
| `python3 tools/assess_quality.py --offline-suite` | Contracts, tests, skill scenarios and installed host layouts |
| `python3 tools/assess_quality.py --benchmark-transport` | Response bytes and calls for the same fixture across transport formats |
| `python3 tools/assess_quality.py --benchmark-feature` | Selected source text compared with full fixture inputs |

### Measuring a specification separately from its implementation

Consider an order cancellation. A specification can say “restore inventory” without saying whether a retry may restore it twice. Before coding, reviewers use the first specification to predict the outcome. After delivery, they replay the request and independently inspect stock and refund records. A later fix does not erase a missed requirement in the first review.

The [evaluation guide](/docs/guides/live-pilot-evaluation) describes matched comparisons. Generate one of these blank schedules from the kit root:

```bash
python3 tools/evaluate_pilot.py --pilot --output pilot.json
python3 tools/evaluate_pilot.py --competitive --output competitive.json
```

The pilot schedules 48 trials (4 methods × 6 cases × 2 repetitions). The broader study schedules 216 (6 × 12 × 3). Neither command runs a model. Keep studies separate and account for retries and reviews when measuring cost per independently accepted outcome.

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
- [Architecture Diagrams](/visualizations) — Full visual walkthrough
- [GitHub Repository](https://github.com/thaihai-swe/corebase-devflow) — Source code, tests, and eval suite
