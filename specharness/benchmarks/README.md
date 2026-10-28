# CoreBase DevFlow Empirical Benchmark Suite

This package provides an automated benchmark test suite measuring software engineering reliability across four operational paradigms:
1. `raw_llm`: Raw Generative LLM Prompts
2. `ide_copilot`: Standard IDE Copilot Plugins
3. `autonomous_agent`: Unconstrained Autonomous Agents
4. `devflow_harness`: CoreBase DevFlow Harness

---

## Quickstart

Run the benchmark suite:
```bash
python3 -m specharness bench
```

Export results as JSON to standard output:
```bash
python3 -m specharness bench --json
```

Export results to the web dashboard (`product-page/benchmark_results.json`):
```bash
python3 -m specharness bench --export-web
```

Run benchmark unit tests:
```bash
python3 -m unittest tests/test_benchmarks.py
```

---

## Package Structure

```
specharness/benchmarks/
├── __init__.py               # Lazy-loaded benchmark entry point
├── dataset.py                # 20 standardized, deterministic software engineering task fixtures
├── evaluators.py             # Deterministic evaluators (AST parsing, Gate execution, DAG reachability)
├── baselines.py              # Paradigm executors evaluated under identical conditions
├── runner.py                 # CLI runner and results serializing logic
└── results.json              # Canonical output ledger with Git commit digest and run metadata
```

For the complete design and methodology, see [`engineer-docs/quality/empirical-benchmark-specification.md`](../../engineer-docs/quality/empirical-benchmark-specification.md).
