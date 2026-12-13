"""Single source of truth for all runtime byte, line, count, and depth limits."""
from __future__ import annotations

# Entry & instruction budgets
AGENTS_MAX_BYTES = 8192
SKILL_ENTRY_MAX_BYTES = 2048
CORE_PROTOCOL_MAX_BYTES = 3072
PROCEDURE_MAX_BYTES = 3072

# File read limits
MAX_SOURCE_BYTES = 512_000
MAX_TASK_BYTES = 2_000_000
MAX_EVIDENCE_BYTES = 4 * 1024 * 1024
MAX_JSON_INPUT_BYTES = 262_144
MAX_RECEIPT_BYTES = 100_000
MAX_FRESHNESS_TOTAL_BYTES = 8 * 1024 * 1024
MAX_FRESHNESS_ENTRIES = 128
MAX_SNAPSHOT_FILE_BYTES = 64 * 1024 * 1024
MAX_SNAPSHOT_TOTAL_BYTES = 512 * 1024 * 1024
MAX_SNAPSHOT_FILES = 10_000
MAX_SNAPSHOT_ENTRIES = 20_000

# Excerpt & response defaults and bounds
MAX_LINE_CHARS = 320
MAX_EXCERPT_BYTES = 8192
MAX_PATH_LEN = 4096
MAX_PATH_DEPTH = 64

DEFAULT_CONTEXT_LIMITS = {
    'max_excerpt_lines': 25,
    'max_response_bytes': 65_536,
    'max_sources': 32,
    'retrieval_depth': 1,
    'max_context_bytes': 32_768,
}

CONTEXT_LIMIT_BOUNDS = {
    'max_excerpt_lines': (1, 80),
    'max_response_bytes': (2048, 262_144),
    'max_sources': (1, 32),
    'retrieval_depth': (0, 3),
    'max_context_bytes': (1024, 262_144),
}

# Impact graph bounds
IMPACT_MAX_NODES = 4096
IMPACT_MAX_EDGES = 16_384
IMPACT_MAX_CHANGED_FILES = 512
IMPACT_MAX_TASKS = 512
IMPACT_MAX_DEPTH = 8

# Compaction summary budget
COMPACT_SUMMARY_MAX_CHARS = 1200
