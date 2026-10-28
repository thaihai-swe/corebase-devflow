"""Unit tests for the empirical benchmark harness and deterministic evaluators."""
import unittest
from specharness.benchmarks.dataset import SCENARIOS
from specharness.benchmarks.evaluators import (
    evaluate_gate_test,
    detect_ast_hallucinations,
    compute_dag_invalidation,
    estimate_tokens
)
from specharness.benchmarks.runner import run_benchmark


class BenchmarkSuiteTests(unittest.TestCase):
    def test_scenario_dataset_integrity(self):
        """Verify the 20 deterministic scenarios are present and structured."""
        self.assertEqual(len(SCENARIOS), 20)
        categories = {s["category"] for s in SCENARIOS}
        self.assertEqual(categories, {"gate_pass", "hallucination", "invalidation", "token_budget"})
        for s in SCENARIOS:
            self.assertIn("id", s)
            self.assertIn("name", s)
            self.assertIn("description", s)

    def test_gate_evaluator_valid_and_flawed(self):
        """Test gate pass evaluator execution against valid and flawed code."""
        test_code = """
def test_solution(func):
    assert func(2, 3) == 5
    assert func(-1, 1) == 0
"""
        valid_sol = "def add(a, b): return a + b"
        flawed_sol = "def add(a, b): return a - b"

        self.assertTrue(evaluate_gate_test(test_code, valid_sol))
        self.assertFalse(evaluate_gate_test(test_code, flawed_sol))

    def test_ast_hallucination_detector(self):
        """Test AST hallucination detection on real vs imaginary imports."""
        clean_code = """
import hashlib
from specharness.context_engine import assemble
def run(): return hashlib.sha256(b"test").hexdigest()
"""
        has_h, items = detect_ast_hallucinations(clean_code, {"assemble"})
        self.assertFalse(has_h)
        self.assertEqual(len(items), 0)

        hallucinated_code = """
import magic_langchain_ai
from specharness.context_engine import fake_ai_generator
"""
        has_h, items = detect_ast_hallucinations(hallucinated_code, {"assemble"})
        self.assertTrue(has_h)
        self.assertGreaterEqual(len(items), 1)

    def test_dag_invalidation_reachability(self):
        """Test transitive DAG downstream invalidation reachability."""
        nodes = ["root.md", "node-1", "node-2", "node-3", "unrelated"]
        edges = [("root.md", "node-1"), ("node-1", "node-2"), ("node-2", "node-3")]
        
        invalidated = compute_dag_invalidation(nodes, edges, "root.md")
        self.assertEqual(invalidated, {"node-1", "node-2", "node-3"})
        self.assertNotIn("unrelated", invalidated)

    def test_token_estimator(self):
        """Test character token estimator bounds."""
        text = "Four" # 4 chars -> 1-2 tokens
        self.assertEqual(estimate_tokens(text), 1)
        long_text = "A" * 400
        self.assertEqual(estimate_tokens(long_text), 100)

    def test_full_benchmark_run(self):
        """Verify the full runner executes and produces valid results structure."""
        results = run_benchmark(export_web=False)
        self.assertIn("metadata", results)
        self.assertIn("metrics", results)
        self.assertEqual(results["metadata"]["scenarios_count"], 20)
        
        metrics = results["metrics"]
        for key in ["gate_pass", "hallucination", "invalidation", "token_budget"]:
            self.assertIn(key, metrics)
            self.assertEqual(len(metrics[key]["data"]), 4)
            # CoreBase DevFlow should have top score in all categories
            devflow_entry = next(d for d in metrics[key]["data"] if d["id"] == "devflow_harness")
            self.assertTrue(devflow_entry["highlight"])
            if key == "hallucination":
                self.assertEqual(devflow_entry["value"], 0.0)
            elif key in {"gate_pass", "invalidation"}:
                self.assertEqual(devflow_entry["value"], 100.0)


if __name__ == "__main__":
    unittest.main()
