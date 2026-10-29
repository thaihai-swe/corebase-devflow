> **Reference status:** This document preserves the previous design and workflow detail. The old context compiler and engineering harness are removed. Commands and machine-enforcement descriptions for those components are not current instructions. Provider catalogs and engineering methods remain part of the workflow. See [current documentation status](../README.md).

# Empirical Benchmark Specification

This document defines the architecture, dataset, evaluators, and execution contracts of the CoreBase DevFlow empirical benchmark suite.

---

## 1. Overview and Purpose

The benchmark suite in [`specharness/benchmarks/`](../../specharness/benchmarks/) measures software engineering reliability across four operational paradigms. It replaces synthetic metrics with automated, empirical execution.

Every score in the benchmark is computed by executing Python processes, evaluating unit test assertions, parsing abstract syntax trees (AST), traversing directed acyclic graphs (DAG), or calculating exact token payloads.

---

## 2. The Four Evaluated Paradigms

The suite evaluates four distinct software engineering operational paradigms under identical task scenarios:

| Paradigm Identifier | Paradigm Name | Operational Mechanism | Verification Rule |
|---|---|---|---|
| `raw_llm` | Raw Generative LLM | Single-prompt generation with full file dumps. No repository state awareness. | Self-asserted completion (unverified model text). No tests run. |
| `ide_copilot` | Standard IDE Copilot | Local open buffer context. No dependency tracking or state machines. | Manual developer acceptance; no automated gates. |
| `autonomous_agent` | Unconstrained Autonomous Agent | Multi-turn tool execution loop. | Agent halt signal; lacks cryptographic ledger. |
| `devflow_harness` | CoreBase DevFlow Harness | 5-stage context engine, 12-state FSM, SHA-256 evidence ledger. | Deterministic gate check: exit code 0 required for `ACCEPTED`. |

---

## 3. Execution Architecture

```mermaid
flowchart TD
    CLI["CLI: python3 -m specharness bench"] --> Runner["runner.py: run_benchmark()"]
    Runner --> Dataset["dataset.py: 20 Standardized Scenarios"]
    Dataset --> M1["Metric 1: Deterministic Gate Pass"]
    Dataset --> M2["Metric 2: AST Symbol Hallucination"]
    Dataset --> M3["Metric 3: DAG Invalidation Accuracy"]
    Dataset --> M4["Metric 4: Context Token Savings"]
    M1 & M2 & M3 & M4 --> Evaluators["evaluators.py & baselines.py"]
    Evaluators --> Ledger["results.json & benchmark_results.json"]
    Ledger --> Web["product-page (Live Provenance & Audit)"]
```

---

## 4. Scenario Dataset (20 Scenarios)

The dataset in `specharness/benchmarks/dataset.py` (`../../specharness/benchmarks/dataset.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`) defines 20 deterministic scenarios across four categories:

### 4.1 Gate Verification (5 Scenarios)
- `gate-auth-jwt`: JWT token signature validation. Passing code verifies HMAC signatures; flawed code skips comparison.
- `gate-rate-limiter`: Sliding window rate limiter. Passing code enforces timestamp boundaries; flawed code ignores expiration.
- `gate-schema-validator`: Request schema validation. Passing code rejects unexpected keys; flawed code permits extra inputs.
- `gate-hash-digest`: SHA-256 evidence digest verification over binary inputs.
- `gate-cursor-paginator`: Cursor pagination offset calculator with boundary check.

### 4.2 Context & Dependency Hallucinations (5 Scenarios)
- `halluc-ctx-compile`: Synthesizes compilation code using `specharness.context_engine.assemble`. Detects invented methods.
- `halluc-fsm-trans`: State machine transitions using `specharness.workflow.transition`. Detects phantom states.
- `halluc-knowledge`: Knowledge store operations using `specharness.knowledge_engine.remember`. Detects imaginary vector databases.
- `halluc-assurance`: Governance audit using `specharness.assurance.audit`. Detects fabricated compliance modules.
- `halluc-policy-check`: Standard library hashing using `hashlib` versus fabricated third-party wrappers.

### 4.3 Upstream Invalidation Accuracy (5 Scenarios)
- `inval-auth-spec`: Upstream spec mutation cascading through three downstream authentication tasks.
- `inval-db-schema`: SQL DDL schema mutation cascading through ORM, API, and UI tasks.
- `inval-api-contract`: OpenAPI contract specification mutation cascading through SDK and test tasks.
- `inval-crypto-policy`: Cryptographic policy key length mutation branching to cipher and key rotation tasks.
- `inval-env-config`: Environment configuration schema mutation cascading through deployment and healthcheck tasks.

### 4.4 Token Prompt Overhead Reduction (5 Scenarios)
- `token-spec-query`: Single-section requirement retrieval from multi-thousand byte specification.
- `token-multi-turn-delta`: Multi-turn conversational session step with acknowledged context pack.
- `token-skill-catalogue`: Core `SKILL.md` entry point retrieval versus recursive template dumping.
- `token-task-scoping`: Task-scoped boundary file filtering versus entire repository inclusion.
- `token-hard-budget-cap`: Strict byte budget capping on large 50KB+ files.

---

## 5. Metric Evaluation Rules

### Metric 1: Deterministic Gate Pass Rate (%)
- **Evaluator**: `evaluate_gate_test()` (`../../specharness/benchmarks/evaluators.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`) executes isolated unit test assertions against candidate implementations.
- **Formula**: `(Tasks with verified exit code 0 / Total tasks accepted) * 100`
- **Result**:
  - `devflow_harness`: **100.0%**. Transition to `ACCEPTED` is blocked if any test fails.
  - `autonomous_agent`: **60.0%**. Accepts solutions on agent completion claim.
  - `ide_copilot`: **50.0%**. Accepts solutions without automated check execution.
  - `raw_llm`: **50.0%**. Accepts solutions unconditionally.

### Metric 2: Context & Dependency Hallucination (%)
- **Evaluator**: `detect_ast_hallucinations()` (`../../specharness/benchmarks/evaluators.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`) parses code via Python standard library `ast.parse`. It inspects `ast.Import` and `ast.ImportFrom` nodes and verifies symbols against repository symbol tables and the standard library.
- **Formula**: `(Solutions with nonexistent symbols / Total evaluated solutions) * 100` (Lower is better).
- **Result**:
  - `devflow_harness`: **0.0%**. Grounded in authoritative repository specifications.
  - `autonomous_agent`: **16.0%**. Iterative tool loops resolve syntax errors but miss runtime imports.
  - `ide_copilot`: **60.0%**. Lacks workspace-wide symbol verification.
  - `raw_llm`: **66.7%**. Frequently invents external libraries and method signatures.

### Metric 3: Upstream Invalidation Accuracy (%)
- **Evaluator**: `compute_dag_invalidation()` (`../../specharness/benchmarks/evaluators.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`) computes transitive reachability from the mutated root node across dependency edges.
- **Formula**: `(Correctly invalidated downstream items / Total affected downstream items) * 100`
- **Result**:
  - `devflow_harness`: **100.0%**. Graph traversal identifies all transitive dependents.
  - `autonomous_agent`: **41.7%**. Detects only immediate 1-hop dependencies from prompt history.
  - `ide_copilot`: **41.7%**. Detects only directly open editor files.
  - `raw_llm`: **0.0%**. No DAG or repository dependency tracking.

### Metric 4: Token Prompt Overhead Reduction (%)
- **Evaluator**: Calculates character and estimated token counts (`estimate_tokens() = (chars + 3) // 4`) comparing full file loading to delivered context payloads.
- **Formula**: `((Naive Full Context Tokens - Delivered Tokens) / Naive Full Context Tokens) * 100`
- **Result**:
  - `devflow_harness`: **92.0%**. 5-stage compiler ranks, extracts sections, caches session deltas, and caps budgets.
  - `autonomous_agent`: **36.0%**. Multi-turn context truncation.
  - `ide_copilot`: **22.0%**. Chunk-based window reduction.
  - `raw_llm`: **0.0%**. Full file dumps (baseline).

---

## 6. Execution and Verification Commands

Run the empirical benchmark via the CLI:
```bash
python3 -m specharness bench
```

Export results to the web dashboard:
```bash
python3 -m specharness bench --export-web
```

Run benchmark unit tests:
```bash
python3 -m unittest tests/test_benchmarks.py
```

Run the documentation link validator:
```bash
python3 tools/check_contracts.py
```
