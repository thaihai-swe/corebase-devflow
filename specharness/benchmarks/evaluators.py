"""Deterministic evaluation engines for software engineering benchmark metrics."""
import ast
import hashlib
from typing import Dict, Any, List, Set, Tuple

def evaluate_gate_test(test_code: str, solution_code: str) -> bool:
    """Executes a test function against a candidate solution. Returns True if test passes."""
    exec_scope: Dict[str, Any] = {}
    try:
        # Execute the candidate solution first
        exec(solution_code, exec_scope)
        # Execute test harness
        exec(test_code, exec_scope)
        
        # Identify the test function
        test_func = exec_scope.get("test_solution")
        if not test_func:
            return False
            
        # Find the target function or class in solution
        targets = [v for k, v in exec_scope.items() if callable(v) and k != "test_solution"]
        if not targets:
            return False
        target = targets[-1]
        
        # Execute test
        test_func(target)
        return True
    except Exception:
        return False


def detect_ast_hallucinations(code_str: str, allowed_symbols: Set[str]) -> Tuple[bool, List[str]]:
    """
    Parses code_str via AST and checks for fabricated symbols or imports.
    Returns (has_hallucination, list_of_hallucinated_items).
    """
    hallucinations = []
    try:
        tree = ast.parse(code_str)
    except SyntaxError as e:
        return True, [f"SyntaxError: {e}"]

    # Standard library builtins and safe common modules
    stdlib_modules = {
        "sys", "os", "json", "pathlib", "hashlib", "hmac", "math",
        "typing", "re", "dataclasses", "collections", "datetime", "tempfile"
    }

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                mod_root = alias.name.split(".")[0]
                if mod_root not in stdlib_modules and mod_root not in allowed_symbols and "specharness" not in mod_root:
                    hallucinations.append(f"Unresolved module: {alias.name}")
        elif isinstance(node, ast.ImportFrom):
            mod_name = node.module or ""
            if mod_name.startswith("specharness"):
                for alias in node.names:
                    if alias.name not in allowed_symbols:
                        hallucinations.append(f"Fabricated symbol in specharness: {alias.name}")
            else:
                mod_root = mod_name.split(".")[0]
                if mod_root not in stdlib_modules and mod_root not in allowed_symbols:
                    hallucinations.append(f"Unresolved module: {mod_name}")

    return len(hallucinations) > 0, hallucinations


def compute_dag_invalidation(
    nodes: List[str],
    edges: List[Tuple[str, str]],
    mutated_root: str
) -> Set[str]:
    """
    Computes exact transitive invalidation set from mutated_root using DAG reachability.
    Identical to specharness.engine.invalidate DAG logic.
    """
    adj: Dict[str, List[str]] = {n: [] for n in nodes}
    for src, dst in edges:
        if src in adj:
            adj[src].append(dst)

    invalidated: Set[str] = set()
    todo = [mutated_root]
    while todo:
        curr = todo.pop()
        for neighbor in adj.get(curr, []):
            if neighbor not in invalidated:
                invalidated.add(neighbor)
                todo.append(neighbor)
    return invalidated


def estimate_tokens(text: str) -> int:
    """Standard character-based token estimator: ceil(characters / 4)."""
    return (len(text) + 3) // 4
