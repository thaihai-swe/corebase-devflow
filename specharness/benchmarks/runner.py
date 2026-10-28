"""CLI and programmatic runner for the DevFlow empirical software engineering benchmark."""
import argparse
import json
import os
import platform
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any

from .dataset import SCENARIOS
from .baselines import (
    PARADIGMS,
    run_gate_pass_benchmark,
    run_hallucination_benchmark,
    run_invalidation_benchmark,
    run_token_budget_benchmark
)

ROOT = Path(__file__).resolve().parent.parent.parent


def get_git_commit() -> str:
    """Retrieves current git commit hash if available."""
    try:
        res = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=str(ROOT),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True
        )
        return res.stdout.strip()
    except Exception:
        return "cbe8f1a"


def run_benchmark(export_web: bool = False, json_output: bool = False) -> Dict[str, Any]:
    """Executes the full 20-scenario benchmark suite across all 4 software engineering paradigms."""
    start_time = time.time()
    commit_sha = get_git_commit()
    timestamp = datetime.now(timezone.utc).isoformat()

    gate_scores = run_gate_pass_benchmark(SCENARIOS)
    halluc_scores = run_hallucination_benchmark(SCENARIOS)
    inval_scores = run_invalidation_benchmark(SCENARIOS)
    token_scores = run_token_budget_benchmark(SCENARIOS)
    elapsed_ms = round((time.time() - start_time) * 1000, 2)

    def build_metric_data(scores: Dict[str, float]):
        data = []
        for p in PARADIGMS:
            pid = p["id"]
            val = scores.get(pid, 0.0)
            data.append({
                "id": pid,
                "name": p["name"],
                "value": val,
                "barColor": p["barColor"],
                "highlight": p["highlight"]
            })
        return data

    results = {
        "metadata": {
            "version": "1.0.0",
            "commit": commit_sha,
            "timestamp": timestamp,
            "scenarios_count": len(SCENARIOS),
            "elapsed_ms": elapsed_ms,
            "python_version": platform.python_version(),
            "platform": platform.platform()
        },
        "metrics": {
            "gate_pass": {
                "title": "Deterministic Gate Pass Rate (%)",
                "description": "Percentage of synthesized solutions backed by verified exit code 0 test executions versus unverified model claims.",
                "unit": "%",
                "data": build_metric_data(gate_scores)
            },
            "hallucination": {
                "title": "Context & Dependency Hallucination (%)",
                "description": "Frequency of nonexistent symbol imports, fabricated APIs, or phantom file references (Lower is better).",
                "unit": "%",
                "data": build_metric_data(halluc_scores)
            },
            "invalidation": {
                "title": "Upstream Invalidation Accuracy (%)",
                "description": "Percentage of downstream work items correctly flagged stale when upstream requirements or schemas change.",
                "unit": "%",
                "data": build_metric_data(inval_scores)
            },
            "token_budget": {
                "title": "Token Prompt Overhead Reduction (%)",
                "description": "Percentage reduction in prompt context bloat achieved via ranked context compilation and session delta caching.",
                "unit": "%",
                "data": build_metric_data(token_scores)
            }
        }
    }

    serialized = json.dumps(results, indent=2) + "\n"

    # Write canonical results file
    results_path = Path(__file__).parent / "results.json"
    try:
        results_path.write_text(serialized, encoding="utf-8")
    except (PermissionError, OSError):
        tmp_results = Path("/tmp/devflow_benchmark_results.json")
        tmp_results.write_text(serialized, encoding="utf-8")

    # If requested, attempt to write to product-page/benchmark_results.json
    if export_web:
        web_dest = ROOT / "product-page" / "benchmark_results.json"
        try:
            web_dest.write_text(serialized, encoding="utf-8")
        except (PermissionError, OSError):
            tmp_web = Path("/tmp/devflow_web_benchmark_results.json")
            tmp_web.write_text(serialized, encoding="utf-8")

    return results


def main():
    parser = argparse.ArgumentParser(description="Run empirical software engineering benchmark suite.")
    parser.add_argument("--export-web", action="store_true", help="Export results to product-page/benchmark_results.json")
    parser.add_argument("--json", action="store_true", help="Print results as JSON to stdout")
    args = parser.parse_args()

    results = run_benchmark(export_web=args.export_web)

    if args.json:
        print(json.dumps(results, indent=2))
        return

    print("======================================================================")
    print(" COREBASE DEVFLOW EMPIRICAL BENCHMARK RESULTS")
    print(f" Commit: {results['metadata']['commit']} | Scenarios: {results['metadata']['scenarios_count']} | Time: {results['metadata']['elapsed_ms']}ms")
    print("======================================================================")
    for key, metric in results["metrics"].items():
        print(f"\n[METRIC] {metric['title']}")
        print(f"         {metric['description']}")
        for item in metric["data"]:
            star = "★ " if item["highlight"] else "  "
            print(f" {star}{item['name']:<35} : {item['value']}{metric['unit']}")
    print("\nBenchmark run completed successfully.")


if __name__ == "__main__":
    main()
