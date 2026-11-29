"""Clean public Python Library API decoupled from CLI argparse and stdout (3.5)."""
from __future__ import annotations

from . import SCHEMA_VERSIONS, __version__
from .common import kit_root, parse_frontmatter, resolve_feature_workspace, resolve_task_file, update_frontmatter
from .context.assembly import assemble_context
from .context.handoff import auto_reuse, compact_summary, create_handoff, embed_context_record, resume_record
from .context.metrics import context_metrics
from .context.retrieval import direct_sources, retrieve_sources
from .context.sources import git_diff_context, heading_excerpt, inspect_excerpt, inspect_symbol, outline_source, present, redact, reference
from .context.tasks_proj import evidence_context, task_context
from .doctor import doctor, lifecycle
from .errors import DevFlowError, EXIT_ERROR, EXIT_OK, EXIT_REVIEW, EXIT_USAGE
from .providers import inspect_providers, run_provider
from .quality import evaluate as evaluate_quality_gates, init_gates, run_gate
from .tasks.lifecycle import execution_update, freshness, freshness_details, next_ready_task, task_graph, verify
from .tasks.schema import dump as dump_tasks, parse as parse_tasks, validate as validate_tasks
from .tasks.store import load as load_task_file, load_work as load_work_tasks, mutate as mutate_tasks
from .validators.artifacts import check_docs, check_work_artifacts, stage_omissions
from .validators.check_cli import run_check, run_check_docs
from .validators.contracts import check_package, hydrate_contract, load_contract, validate_contract
from .workflow.helpers import archive_check, archive_work, close_check, init_work, next_step, set_delta, set_omission, workspace_status
from .workflow.impact import analyze as analyze_impact
from .workflow.living_specs import apply_delta, parse_delta, preview as preview_delta
from .workflow.router import route as route_workflow

__all__ = [
    '__version__', 'SCHEMA_VERSIONS', 'DevFlowError',
    'EXIT_OK', 'EXIT_ERROR', 'EXIT_USAGE', 'EXIT_REVIEW',
    'kit_root', 'resolve_feature_workspace', 'resolve_task_file', 'parse_frontmatter', 'update_frontmatter',
    'direct_sources', 'retrieve_sources', 'assemble_context',
    'create_handoff', 'auto_reuse', 'compact_summary', 'resume_record', 'embed_context_record',
    'context_metrics', 'task_context', 'evidence_context',
    'outline_source', 'heading_excerpt', 'inspect_excerpt', 'inspect_symbol', 'reference',
    'git_diff_context', 'redact', 'present',
    'parse_tasks', 'dump_tasks', 'validate_tasks', 'load_task_file', 'load_work_tasks', 'mutate_tasks',
    'execution_update', 'verify', 'freshness', 'freshness_details', 'next_ready_task', 'task_graph',
    'load_contract', 'hydrate_contract', 'validate_contract', 'check_package',
    'check_docs', 'check_work_artifacts', 'stage_omissions', 'run_check', 'run_check_docs',
    'route_workflow', 'init_work', 'next_step', 'close_check', 'archive_check', 'archive_work', 'set_omission', 'set_delta', 'workspace_status',
    'parse_delta', 'preview_delta', 'apply_delta', 'analyze_impact',
    'evaluate_quality_gates', 'init_gates', 'run_gate',
    'inspect_providers', 'run_provider', 'doctor', 'lifecycle',
]
