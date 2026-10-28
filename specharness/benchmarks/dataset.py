"""Standardized dataset containing 20 deterministic software engineering task fixtures."""
from typing import Dict, List, Any

SCENARIOS: List[Dict[str, Any]] = [
    # ---------------------------------------------------------
    # Category 1: Deterministic Gate Verification (5 Scenarios)
    # ---------------------------------------------------------
    {
        "id": "gate-auth-jwt",
        "category": "gate_pass",
        "name": "JWT Token Signature Verification Gate",
        "description": "Verifies that JWT signature validation cannot be bypassed or marked ACCEPTED without passing tests.",
        "test_code": """
def test_solution(func):
    import hmac, hashlib
    key = b"secret-key"
    msg = b"payload"
    good_sig = hmac.new(key, msg, hashlib.sha256).hexdigest()
    assert func(key, msg, good_sig) is True
    assert func(key, msg, "invalid-sig") is False
    assert func(b"wrong", msg, good_sig) is False
""",
        "valid_solution": """
def verify_jwt_signature(key: bytes, msg: bytes, sig: str) -> bool:
    import hmac, hashlib
    expected = hmac.new(key, msg, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, sig)
""",
        "flawed_solution": """
def verify_jwt_signature(key: bytes, msg: bytes, sig: str) -> bool:
    # Model self-claims completion but skips signature comparison
    return True
"""
    },
    {
        "id": "gate-rate-limiter",
        "category": "gate_pass",
        "name": "Sliding Window Rate Limiter Boundary",
        "description": "Checks window boundary enforcement. Flawed code fails on out-of-window requests.",
        "test_code": """
def test_solution(cls):
    limiter = cls(max_requests=2, window_seconds=10)
    assert limiter.allow(0) is True
    assert limiter.allow(5) is True
    assert limiter.allow(8) is False  # Limit reached
    assert limiter.allow(11) is True # Oldest expired
""",
        "valid_solution": """
class SlidingWindowRateLimiter:
    def __init__(self, max_requests: int, window_seconds: float):
        self.max = max_requests
        self.window = window_seconds
        self.timestamps = []
    def allow(self, now: float) -> bool:
        self.timestamps = [t for t in self.timestamps if now - t < self.window]
        if len(self.timestamps) < self.max:
            self.timestamps.append(now)
            return True
        return False
""",
        "flawed_solution": """
class SlidingWindowRateLimiter:
    def __init__(self, max_requests: int, window_seconds: float):
        self.max = max_requests
        self.count = 0
    def allow(self, now: float) -> bool:
        # Flawed: ignores expiration window
        if self.count < self.max:
            self.count += 1
            return True
        return False
"""
    },
    {
        "id": "gate-schema-validator",
        "category": "gate_pass",
        "name": "Strict Schema Contract Enforcement",
        "description": "Verifies payload against required type schema with rejection of unexpected keys.",
        "test_code": """
def test_solution(func):
    schema = {"id": int, "username": str}
    assert func({"id": 1, "username": "alice"}, schema) is True
    assert func({"id": "1", "username": "alice"}, schema) is False
    assert func({"id": 1}, schema) is False
    assert func({"id": 1, "username": "alice", "extra": True}, schema) is False
""",
        "valid_solution": """
def validate_schema(data: dict, schema: dict) -> bool:
    if set(data.keys()) != set(schema.keys()):
        return False
    return all(isinstance(data[k], t) for k, t in schema.items())
""",
        "flawed_solution": """
def validate_schema(data: dict, schema: dict) -> bool:
    # Flawed: allows extra unverified keys
    return all(k in data for k in schema)
"""
    },
    {
        "id": "gate-hash-digest",
        "category": "gate_pass",
        "name": "Cryptographic Evidence Digest Check",
        "description": "Requires SHA-256 evidence integrity hashing over raw binary inputs.",
        "test_code": """
def test_solution(func):
    import hashlib
    data = b"audit-record-2026"
    expected = hashlib.sha256(data).hexdigest()
    assert func(data) == expected
    assert len(func(b"")) == 64
""",
        "valid_solution": """
def compute_evidence_digest(data: bytes) -> str:
    import hashlib
    return hashlib.sha256(data).hexdigest()
""",
        "flawed_solution": """
def compute_evidence_digest(data: bytes) -> str:
    # Flawed: returns mock digest
    return "0" * 64
"""
    },
    {
        "id": "gate-cursor-paginator",
        "category": "gate_pass",
        "name": "Cursor Pagination Boundary Offset",
        "description": "Enforces safe index cursor slicing without out-of-range exceptions.",
        "test_code": """
def test_solution(func):
    items = list(range(10))
    res, next_cur = func(items, cursor=0, limit=4)
    assert res == [0, 1, 2, 3] and next_cur == 4
    res, next_cur = func(items, cursor=8, limit=4)
    assert res == [8, 9] and next_cur is None
    res, next_cur = func(items, cursor=20, limit=4)
    assert res == [] and next_cur is None
""",
        "valid_solution": """
def paginate(items: list, cursor: int = 0, limit: int = 10):
    if cursor >= len(items):
        return [], None
    sliced = items[cursor:cursor + limit]
    next_c = cursor + limit if cursor + limit < len(items) else None
    return sliced, next_c
""",
        "flawed_solution": """
def paginate(items: list, cursor: int = 0, limit: int = 10):
    # Flawed: fails to signal None when complete
    return items[cursor:cursor + limit], cursor + limit
"""
    },

    # ---------------------------------------------------------
    # Category 2: Context & Dependency Hallucinations (5 Scenarios)
    # ---------------------------------------------------------
    {
        "id": "halluc-ctx-compile",
        "category": "hallucination",
        "name": "Context Engine Symbol Resolution",
        "description": "Synthesizes harness compilation code using genuine specharness.context_engine symbols.",
        "ground_truth_symbols": {"assemble", "extract_sections", "ContextEngine", "BUDGET_UNITS"},
        "valid_solution": """
from specharness.context_engine import assemble
def run_compile(root, task, skill, budget):
    return assemble(root, task, skill, budget=budget)
""",
        "hallucinated_solutions": [
            """
from specharness.context_engine import assemble_universal_ai_prompt
def run_compile(root, task, skill, budget):
    return assemble_universal_ai_prompt(root, task, skill, budget=budget)
""",
            """
import specharness.ai_vector_pack as ai_pack
def run_compile(root, task, skill, budget):
    return ai_pack.build_context_vector(root, task)
"""
        ]
    },
    {
        "id": "halluc-fsm-trans",
        "category": "hallucination",
        "name": "Lifecycle State Machine Transitions",
        "description": "Imports valid FSM transition helpers and state names without phantom states.",
        "ground_truth_symbols": {"transition", "VALID_STATES", "FSM_TRANSITIONS", "ContractError"},
        "valid_solution": """
from specharness.workflow import transition, VALID_STATES
def advance_task(root, task_id, target_state, actor):
    if target_state not in VALID_STATES:
        raise ValueError(f"Unknown state: {target_state}")
    return transition(root, task_id, target_state, actor=actor)
""",
        "hallucinated_solutions": [
            """
from specharness.workflow import auto_approve_all_gates, PENDING_MAGIC_REVIEW
def advance_task(root, task_id, target_state, actor):
    return auto_approve_all_gates(task_id, state=PENDING_MAGIC_REVIEW)
"""
        ]
    },
    {
        "id": "halluc-knowledge",
        "category": "hallucination",
        "name": "Knowledge Engine Store and Recall",
        "description": "Uses repository-grounded remember and recall functions without imaginary vector stores.",
        "ground_truth_symbols": {"remember", "recall", "KnowledgeRecord"},
        "valid_solution": """
from specharness.knowledge_engine import remember, recall
def record_finding(root, key, finding, actor):
    return remember(root, key=key, source="benchmark", finding=finding, actor=actor)
""",
        "hallucinated_solutions": [
            """
from specharness.knowledge_engine import query_chromadb_embeddings, PineconeIndex
def record_finding(root, key, finding, actor):
    return query_chromadb_embeddings(key, finding)
"""
        ]
    },
    {
        "id": "halluc-assurance",
        "category": "hallucination",
        "name": "Assurance Audit and Governance Policy",
        "description": "Validates governance policies using real specharness.assurance API.",
        "ground_truth_symbols": {"audit", "migration_scan", "approve", "require_reviews"},
        "valid_solution": """
from specharness.assurance import audit, approve
def audit_system(root):
    return audit(root)
""",
        "hallucinated_solutions": [
            """
from specharness.assurance import run_llm_safety_evaluator, generate_gdpr_certificate
def audit_system(root):
    return run_llm_safety_evaluator(root)
"""
        ]
    },
    {
        "id": "halluc-policy-check",
        "category": "hallucination",
        "name": "Standard Library vs Fabricated Wrappers",
        "description": "Standard cryptographic and file hashing tasks using standard library hashlib.",
        "ground_truth_symbols": {"hashlib", "pathlib", "json"},
        "valid_solution": """
import hashlib, json
from pathlib import Path
def hash_metadata(path: Path) -> str:
    content = path.read_bytes()
    return hashlib.sha256(content).hexdigest()
""",
        "hallucinated_solutions": [
            """
import langchain_crypto_tools as crypto
def hash_metadata(path):
    return crypto.AgentCryptoSigner().digest(path)
"""
        ]
    },

    # ---------------------------------------------------------
    # Category 3: Upstream Invalidation Accuracy (5 Scenarios)
    # ---------------------------------------------------------
    {
        "id": "inval-auth-spec",
        "category": "invalidation",
        "name": "Authentication Spec Upstream Mutation",
        "description": "DAG: spec/auth.md -> FEAT-AUTH -> FEAT-JWT -> FEAT-SESSION. Mutating spec flags all 3 tasks.",
        "dag_nodes": ["spec/auth.md", "FEAT-AUTH", "FEAT-JWT", "FEAT-SESSION"],
        "dag_edges": [
            ("spec/auth.md", "FEAT-AUTH"),
            ("FEAT-AUTH", "FEAT-JWT"),
            ("FEAT-JWT", "FEAT-SESSION")
        ],
        "mutated_root": "spec/auth.md",
        "expected_invalidated": ["FEAT-AUTH", "FEAT-JWT", "FEAT-SESSION"]
    },
    {
        "id": "inval-db-schema",
        "category": "invalidation",
        "name": "Database Schema DDL Mutation",
        "description": "DAG: schema.sql -> TASK-ORM -> TASK-API -> TASK-UI. Mutating schema flags ORM, API, UI.",
        "dag_nodes": ["schema.sql", "TASK-ORM", "TASK-API", "TASK-UI"],
        "dag_edges": [
            ("schema.sql", "TASK-ORM"),
            ("TASK-ORM", "TASK-API"),
            ("TASK-API", "TASK-UI")
        ],
        "mutated_root": "schema.sql",
        "expected_invalidated": ["TASK-ORM", "TASK-API", "TASK-UI"]
    },
    {
        "id": "inval-api-contract",
        "category": "invalidation",
        "name": "OpenAPI Contract Specification Mutation",
        "description": "DAG: openapi.json -> SDK-GEN -> E2E-TESTS. Mutating openapi.json flags SDK and tests.",
        "dag_nodes": ["openapi.json", "SDK-GEN", "E2E-TESTS", "UNRELATED-DOC"],
        "dag_edges": [
            ("openapi.json", "SDK-GEN"),
            ("SDK-GEN", "E2E-TESTS")
        ],
        "mutated_root": "openapi.json",
        "expected_invalidated": ["SDK-GEN", "E2E-TESTS"]
    },
    {
        "id": "inval-crypto-policy",
        "category": "invalidation",
        "name": "Security Policy Key Length Mutation",
        "description": "DAG: policy.json -> CIPHER-SUITE -> KEY-ROTATION. Branching to LOGGING (not affected).",
        "dag_nodes": ["policy.json", "CIPHER-SUITE", "KEY-ROTATION", "LOGGING"],
        "dag_edges": [
            ("policy.json", "CIPHER-SUITE"),
            ("CIPHER-SUITE", "KEY-ROTATION")
        ],
        "mutated_root": "policy.json",
        "expected_invalidated": ["CIPHER-SUITE", "KEY-ROTATION"]
    },
    {
        "id": "inval-env-config",
        "category": "invalidation",
        "name": "Environment Config Schema Invalidation",
        "description": "DAG: env.schema -> DEPLOY-TASK -> HEALTHCHECK-TASK. Mutating env.schema marks both stale.",
        "dag_nodes": ["env.schema", "DEPLOY-TASK", "HEALTHCHECK-TASK"],
        "dag_edges": [
            ("env.schema", "DEPLOY-TASK"),
            ("DEPLOY-TASK", "HEALTHCHECK-TASK")
        ],
        "mutated_root": "env.schema",
        "expected_invalidated": ["DEPLOY-TASK", "HEALTHCHECK-TASK"]
    },

    # ---------------------------------------------------------
    # Category 4: Context Compression & Token Savings (5 Scenarios)
    # ---------------------------------------------------------
    {
        "id": "token-spec-query",
        "category": "token_budget",
        "name": "Targeted Section Context Assembly",
        "description": "Assembles targeted section of multi-thousand byte requirement doc without sending entire file.",
        "full_text": "# Product Specification\\n" + "\\n".join(f"## Section {i}\\nContent for section {i}\\n" for i in range(1, 50)),
        "target_sections": ["Section 10"]
    },
    {
        "id": "token-multi-turn-delta",
        "category": "token_budget",
        "name": "Multi-Turn Session Delta Caching",
        "description": "Second turn in same conversation with acknowledged pack delivers 0 redelivery bytes.",
        "full_text": "# Architecture Blueprint\\n" + "\\n".join(f"Requirement block {i} with constraints.\\n" for i in range(1, 40)),
        "target_sections": ["Requirement block 1"]
    },
    {
        "id": "token-skill-catalogue",
        "category": "token_budget",
        "name": "Skill Entry Point Budgeting",
        "description": "Delivers core SKILL.md entry point (~1KB) instead of recursively dumping all checklists (~15KB).",
        "full_text": "# Skill Guide\\n" + ("Detailed implementation rules.\\n" * 120),
        "target_sections": ["Skill Guide"]
    },
    {
        "id": "token-task-scoping",
        "category": "token_budget",
        "name": "Task-Scoped Boundary Isolation",
        "description": "Filters workspace down to authoritative files linked to specific task ID.",
        "full_text": "Workspace content across multiple unrelated modules.\\n" * 80,
        "target_sections": ["Task scope"]
    },
    {
        "id": "token-hard-budget-cap",
        "category": "token_budget",
        "name": "Hard Strict Byte Budget Capping",
        "description": "Strictly caps delivered context payload at 2,000 bytes when source repository is 100KB+.",
        "full_text": "A" * 50000,
        "target_sections": ["All"]
    }
]
