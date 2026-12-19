"""Shared contract identities, path containment, config loaders, and document metadata."""
from __future__ import annotations

import json
import os
import re
import tempfile
from pathlib import Path

from .commands import CommandCapture, bounded_command
from .limits import MAX_JSON_INPUT_BYTES, MAX_PATH_DEPTH, MAX_PATH_LEN

IDENTIFIER = r'[A-Za-z0-9][A-Za-z0-9_.-]{0,100}'
CHECK_RESULTS = ('NOT_RUN', 'PASS', 'FAIL', 'BLOCKED', 'DEFERRED', 'WAIVED')
TASK_FILENAME = 'implementation-tasks.json'
MANAGED_GITIGNORE = (
    b'# Managed by CoreBase DevFlow - ignore local environment, caches, and machine-local overrides.\n'
    b'.venv/\n'
    b'cache/\n'
    b'local.json\n'
    b'__pycache__/\n'
    b'*.pyc\n'
    b'.*.tmp\n'
    b'.devflow-*\n'
)
_SCHEMA_TYPES = {
    'object': dict, 'array': list, 'string': str,
    'integer': int, 'null': type(None), 'boolean': bool,
}

# Source template, installed project path and maintaining workflow.
PROJECT_DOCUMENTS = {
    'docs-index.md': ('docs/index.md', 'project documentation index'),
    'docs-log.md': ('docs/log.md', 'project maintainers'),
    'docs-readme.md': ('docs/README.md', 'project documentation index'),
    'project-profile.md': ('docs/project/project-profile.md', 'devflow-product-discover'),
    'conventions.md': ('docs/engineering/conventions.md', 'project maintainers'),
    'glossary.md': ('docs/project/glossary.md', 'project maintainers'),
    'product-definition.md': ('docs/product/product-definition.md', 'devflow-product-define'),
    'requirements.md': ('docs/requirements/functional-requirements.md', 'devflow-product-define'),
    'architecture-overview.md': ('docs/architecture/overview.md', 'devflow-architecture-design'),
    'config-readme.md': ('.corebase-devflow/config/README.md', 'project maintainers'),
    'repository-map.md': ('docs/project/repository-map.md', 'project maintainers'),
    'development-setup.md': ('docs/project/development-setup.md', 'project maintainers'),
    'requirements-index.md': ('docs/requirements/index.md', 'devflow-product-define'),
    'non-functional-requirements.md': ('docs/requirements/non-functional-requirements.md', 'devflow-product-define'),
    'design-overview.md': ('docs/design/overview.md', 'project maintainers'),
    'code-design.md': ('docs/engineering/code-design.md', 'project maintainers'),
    'testing.md': ('docs/engineering/testing.md', 'project maintainers'),
}

SPECIALIZED_DOCUMENTS = {
    'tool-providers.md': ('docs/project/tool-providers.md', 'project maintainers'),
    'discovery.md': ('docs/product/discovery.md', 'devflow-product-discover'),
    'domain-model.md': ('docs/product/domain-model.md', 'project maintainers'),
    'business-rules.md': ('docs/product/business-rules.md', 'project maintainers'),
    'user-journeys.md': ('docs/product/user-journeys.md', 'project maintainers'),
    'constraints.md': ('docs/requirements/constraints.md', 'devflow-product-define'),
    'system-context.md': ('docs/architecture/system-context.md', 'devflow-architecture-design'),
    'components.md': ('docs/architecture/components.md', 'devflow-architecture-design'),
    'integrations.md': ('docs/architecture/integrations.md', 'devflow-architecture-design'),
    'deployment.md': ('docs/architecture/deployment.md', 'devflow-architecture-design'),
    'api-design.md': ('docs/design/api-design.md', 'project maintainers'),
    'data-design.md': ('docs/design/data-design.md', 'project maintainers'),
    'security-design.md': ('docs/design/security-design.md', 'project maintainers'),
    'error-handling.md': ('docs/design/error-handling.md', 'project maintainers'),
    'security.md': ('docs/engineering/security.md', 'project maintainers'),
    'performance.md': ('docs/engineering/performance.md', 'project maintainers'),
    'dependencies.md': ('docs/engineering/dependencies.md', 'project maintainers'),
    'version-control.md': ('docs/engineering/version-control.md', 'project maintainers'),
    'roadmap.md': ('docs/delivery/roadmap.md', 'devflow-planning-roadmap'),
    'release-process.md': ('docs/delivery/release-process.md', 'project maintainers'),
    'environments.md': ('docs/delivery/environments.md', 'project maintainers'),
    'deployment-guide.md': ('docs/operations/deployment-guide.md', 'project maintainers'),
    'observability.md': ('docs/operations/observability.md', 'project maintainers'),
    'troubleshooting.md': ('docs/operations/troubleshooting.md', 'project maintainers'),
    'knowledge-index.md': ('docs/knowledge/index.md', 'devflow-system-knowledge'),
}

OPTIONAL_DOCUMENTS = {path for path, _ in SPECIALIZED_DOCUMENTS.values()}
PROJECT_DOCUMENTS.update(SPECIALIZED_DOCUMENTS)
DOCUMENT_FOLDERS = ('requirements/features', 'architecture/decisions', 'architecture/diagrams',
                    'design/components', 'design/flows', 'operations/runbooks',
                    'knowledge/lessons', 'knowledge/patterns', 'knowledge/incidents')
LEGACY_DOCUMENTS = {
    'docs/requirements/functional-requirements.md': ('docs/product/requirements.md', 'docs/requirements/software-requirements.md'),
    'docs/engineering/conventions.md': ('docs/project/conventions.md', 'docs/project/engineering-conventions.md'),
    'docs/architecture/overview.md': ('docs/architecture/architecture-overview.md',),
    'docs/design/overview.md': ('docs/design/design-overview.md',),
    'docs/engineering/code-design.md': ('docs/project/code-design.md',),
    'docs/delivery/roadmap.md': ('docs/delivery/milestone-roadmap.md',),
    'docs/knowledge/index.md': ('docs/project/memory/index.md', 'docs/project/memory/INDEX.md'),
}


def kit_root() -> Path:
    """Resolve either the source kit root or the installed .corebase-devflow directory."""
    pkg = Path(__file__).resolve().parent  # .../devflow_runtime
    parent = pkg.parent                    # .../runtime or .../.corebase-devflow
    return parent.parent if parent.name == 'runtime' else parent


def runtime_project_root() -> Path:
    """Default project root: enclosing project when installed, else cwd."""
    pkg = Path(__file__).resolve().parent
    parent = pkg.parent
    if parent.name == '.corebase-devflow':
        return parent.parent
    return Path.cwd()


def shared_dir() -> Path:
    base = kit_root()
    return base / 'shared'


def load_project_paths(root: Path | str) -> dict:
    """Read optional project-owned .corebase-devflow/paths.json overrides."""
    base = Path(root).resolve()
    defaults = {'docs_root': 'docs', 'artifacts_root': 'artifacts'}
    cfg = base / '.corebase-devflow' / 'paths.json'
    if not cfg.is_file() or cfg.is_symlink():
        return defaults
    try:
        data = bounded_json(cfg, 16_384)
        for key in ('docs_root', 'artifacts_root'):
            val = data.get(key)
            if isinstance(val, str) and val.strip():
                relative_parts(val.strip().rstrip('/'))
                defaults[key] = val.strip().rstrip('/')
    except (ValueError, OSError):
        pass
    return defaults


def load_local_settings(root: Path | str) -> dict:
    """Read optional gitignored .corebase-devflow/local.json machine-local preferences."""
    base = Path(root).resolve()
    cfg = base / '.corebase-devflow' / 'local.json'
    if not cfg.is_file() or cfg.is_symlink():
        return {}
    try:
        data = bounded_json(cfg, 16_384)
        return data if isinstance(data, dict) else {}
    except (ValueError, OSError):
        return {}


def parse_frontmatter(content: str) -> dict:
    """Parse leading YAML 1.2 subset frontmatter (flat scalars, lists, and nested OKF mappings)."""
    from .frontmatter import parse_yaml_frontmatter

    meta, _, err = parse_yaml_frontmatter(content)
    if err or not isinstance(meta, dict):
        return {}
    return {k.lower(): v for k, v in meta.items()}


def update_frontmatter(content: str, updates: dict) -> str:
    """Update or insert keys inside leading YAML frontmatter, preserving nested blocks and unknown keys."""
    from .frontmatter import update_yaml_frontmatter

    return update_yaml_frontmatter(content, updates)


def document_status(content: str, *, metadata: dict | None = None) -> str | None:
    """Read document status metadata from YAML frontmatter (DevFlow or OKF status) or top-header Status."""
    from .knowledge_trust import OKF_TO_DEVFLOW_STATUS

    meta = parse_frontmatter(content) if metadata is None else metadata
    df_status = meta.get('devflow_status')
    if isinstance(df_status, str) and df_status.strip():
        return df_status.strip().upper()
    raw_status = meta.get('status')
    if isinstance(raw_status, str) and raw_status.strip():
        low = raw_status.strip().lower()
        if low in OKF_TO_DEVFLOW_STATUS:
            return OKF_TO_DEVFLOW_STATUS[low]
        return raw_status.strip().upper()
    fenced = False
    for line in content.splitlines()[:80]:
        if re.match(r'^\s*(```|~~~)', line):
            fenced = not fenced
        if fenced:
            continue
        if re.match(r'^#{2,6}\s', line):
            break
        match = re.match(r'^(?:Status:\s*|\*\*Status:\*\*\s*)([A-Z][A-Z_]*)(?=\s|$)', line)
        if match:
            return match.group(1)
    return None


def document_placeholders(content: str) -> bool:
    """Recognize explicit template markers; do not infer semantic completeness."""
    return bool(re.search(
        r'\{\{[^{}]+\}\}|To be completed|\[NOT YET DOCUMENTED\]|'
        r'(?m:^\s*(?:_?UNKNOWN\b|_?TBD\b))|'
        r'(?m:^\s*(?:[-*]\s+)?[^:\n]+:\s*(?:UNKNOWN|TBD)\b)',
        content,
    ))


def markdown_has_content(content: str) -> bool:
    """Exclude headings, metadata and empty table headers, not semantic gaps."""
    if content.startswith('---\n'):
        parts = content.split('---\n', 2)
        if len(parts) == 3:
            content = parts[2]
    lines = content.splitlines()
    for index, line in enumerate(lines):
        text = line.strip()
        if not text or re.match(r'^#{1,6}\s|^<!--.*-->$|^---+$', text):
            continue
        if re.match(r'^(?:\*\*)?(?:Status|Owner|Source|Approval):', text, re.I):
            continue
        if re.fullmatch(r'\|[\s:|\-]+\|', text):
            continue
        if text.startswith('|') and index + 1 < len(lines) and re.fullmatch(r'\|[\s:|\-]+\|', lines[index + 1].strip()):
            continue
        return True
    return False


def valid_identifier(value) -> bool:
    return isinstance(value, str) and re.fullmatch(IDENTIFIER, value) is not None


def is_integer(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def execution_result(result: str, exit_code) -> None:
    if result not in CHECK_RESULTS:
        raise ValueError('Invalid check result')
    if exit_code is not None and not is_integer(exit_code):
        raise ValueError('Exit code must be an integer or null')
    if result == 'PASS' and exit_code != 0:
        raise ValueError('PASS requires exit code 0')
    if result == 'FAIL' and (exit_code is None or exit_code == 0):
        raise ValueError('FAIL requires nonzero exit code')


def relative_parts(value: str) -> list[str]:
    """Validate portable lexical paths; callers enforce domain access policies."""
    if not isinstance(value, str) or not value or len(value) > MAX_PATH_LEN or value.startswith('/') or '\\' in value:
        raise ValueError('Unsafe relative path')
    parts = value.split('/')
    if len(parts) > MAX_PATH_DEPTH or any(part in ('', '.', '..') or ':' in part for part in parts):
        raise ValueError('Unsafe relative path components')
    return parts


def project_file(root: Path | str, relative: str, required: bool = False) -> Path:
    """Resolve a portable project-local file without following symlink components."""
    parts = relative_parts(relative)
    base = Path(root).resolve()
    cursor = base
    for part in parts:
        cursor = cursor / part
        if cursor.is_symlink():
            raise ValueError('Symlink path rejected: ' + relative)
    if not cursor.resolve().is_relative_to(base):
        raise ValueError('Path escapes project: ' + relative)
    if required and not cursor.is_file():
        raise ValueError('File missing: ' + relative)
    return cursor


def validate_structure(value, rule: dict, location: str = 'artifact') -> None:
    """Validate the closed JSON Schema subset shipped by this kit."""
    if 'const' in rule and (value != rule['const'] or isinstance(value, bool) != isinstance(rule['const'], bool)):
        raise ValueError(location + ': invalid constant')
    if 'enum' in rule and not any(value == item and isinstance(value, bool) == isinstance(item, bool) for item in rule['enum']):
        raise ValueError(location + ': invalid state/result')
    types = rule.get('type', [])
    if isinstance(types, str):
        types = [types]
    if types and not any(
        t in _SCHEMA_TYPES and isinstance(value, _SCHEMA_TYPES[t])
        and (t != 'integer' or not isinstance(value, bool))
        for t in types
    ):
        raise ValueError(location + ': invalid field type')
    if isinstance(value, dict):
        missing = set(rule.get('required', [])) - set(value)
        if missing:
            raise ValueError(location + ': missing ' + ', '.join(sorted(missing)))
        properties = rule.get('properties', {})
        for key, item in value.items():
            if not isinstance(key, str):
                raise ValueError(location + ': mapping keys must be strings')
            child = properties.get(key, rule.get('additionalProperties', {}))
            if child is False:
                raise ValueError(location + ': unknown field ' + key)
            if isinstance(child, dict):
                validate_structure(item, child, location + '.' + key)
    elif isinstance(value, list):
        if len(value) < rule.get('minItems', 0) or len(value) > rule.get('maxItems', len(value)):
            raise ValueError(location + ': array size outside bounds')
        if rule.get('uniqueItems') and len(set(map(repr, value))) != len(value):
            raise ValueError(location + ': duplicate entries')
        for index, item in enumerate(value):
            validate_structure(item, rule.get('items', {}), location + '[' + str(index) + ']')
    elif isinstance(value, str):
        if len(value.strip()) < rule.get('minLength', 0) or len(value) > rule.get('maxLength', len(value)) or ('pattern' in rule and not re.fullmatch(rule['pattern'], value)):
            raise ValueError(location + ': invalid string')
    elif is_integer(value) and (value < rule.get('minimum', value) or value > rule.get('maximum', value)):
        raise ValueError(location + ': integer outside bounds')


def bounded_read(path: Path | str, maximum: int) -> bytes:
    """Read at most maximum bytes without allocating the limit up front."""
    if not is_integer(maximum) or maximum < 0:
        raise ValueError('Read bound must be a nonnegative integer')
    target = path if isinstance(path, Path) else Path(path)
    with target.open('rb') as stream:
        first_size = min(65536, maximum)
        first = stream.read(first_size)
        if len(first) < first_size or maximum <= first_size:
            return first
        chunks = [first]
        remaining = maximum - len(first)
        while remaining:
            chunk = stream.read(min(65536, remaining))
            if not chunk:
                break
            chunks.append(chunk)
            remaining -= len(chunk)
    return b''.join(chunks)


def json_object(raw: bytes | str, duplicate_label: str = 'Duplicate JSON key: ') -> dict:
    """Decode one JSON object and reject duplicate fields."""
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(duplicate_label + key)
            result[key] = value
        return result
    data = json.loads(raw, object_pairs_hook=unique)
    if not isinstance(data, dict):
        raise ValueError('JSON input must be an object')
    return data


def bounded_json(path: Path | str, maximum: int = MAX_JSON_INPUT_BYTES) -> dict:
    """Read a user-supplied JSON file with a strict byte bound."""
    target = Path(path)
    if target.is_symlink() or not target.is_file() or target.stat().st_size > maximum:
        raise ValueError('JSON input missing or exceeds size limit')
    raw = bounded_read(target, maximum + 1)
    if len(raw) > maximum:
        raise ValueError('JSON input exceeds size limit')
    return json_object(raw)


def resolve_task_file(work: Path | str, default_name: str = TASK_FILENAME) -> Path:
    """Resolve the canonical JSON task ledger path."""
    return project_file(Path(work), default_name, required=False)


def resolve_feature_workspace(root: Path | str, feature_id: str, milestone_id: str | None = None,
                              include_archive: bool = False) -> Path:
    """Resolve a standalone work item; optionally check milestone membership or archive."""
    base = Path(root).resolve()
    if not valid_identifier(feature_id) or (milestone_id is not None and not valid_identifier(milestone_id)):
        raise ValueError('Unsafe work or milestone ID')
    artifacts_rel = load_project_paths(base)['artifacts_root']
    parent = project_file(base, artifacts_rel, required=False)
    if parent.is_symlink() or not parent.is_dir():
        raise ValueError('Artifacts directory not found or unsafe')
    reserved = {'work', 'milestones', 'releases', 'archive'}
    matches = []
    work_root = parent / 'work'
    if work_root.is_dir() and not work_root.is_symlink():
        matches.extend(
            p for p in sorted(work_root.iterdir())
            if p.name == feature_id or p.name.startswith(feature_id + '-')
        )
    if not matches:
        matches = [
            p for p in sorted(parent.iterdir())
            if p.name not in reserved and (p.name == feature_id or p.name.startswith(feature_id + '-'))
        ]
    if not matches and include_archive:
        arch = parent / 'archive'
        if arch.is_dir() and not arch.is_symlink():
            matches = [
                p for p in sorted(arch.iterdir())
                if p.name == feature_id or p.name.startswith(feature_id + '-')
            ]
    if not matches:
        raise ValueError('Work workspace not found for ' + feature_id)
    if len(matches) != 1:
        raise ValueError('Ambiguous work workspace for ' + feature_id)
    selected = matches[0]
    if selected.is_symlink() or not selected.is_dir() or not selected.resolve().is_relative_to(base):
        raise ValueError('Unsafe work workspace')
    if milestone_id is not None:
        grouping = parent / 'milestones'
        if grouping.is_symlink() or not grouping.is_dir():
            raise ValueError('Selected milestone not found or unsafe')
        groups = [
            p for p in sorted(grouping.iterdir())
            if p.name == milestone_id or p.name.startswith(milestone_id + '-')
        ]
        if len(groups) != 1 or groups[0].is_symlink() or not groups[0].is_dir():
            raise ValueError('Selected milestone missing, ambiguous or unsafe')
        plan = groups[0] / 'milestone-plan.md'
        if plan.is_symlink() or not plan.is_file():
            raise ValueError('Selected milestone plan missing or unsafe')
        text = plan.read_text(encoding='utf-8')
        if not re.search(r'(?<![A-Za-z0-9_-])' + re.escape(feature_id) + r'(?![A-Za-z0-9_-])', text):
            raise ValueError('Milestone plan does not reference work ID ' + feature_id)
        if selected.relative_to(base).as_posix() not in text:
            raise ValueError('Milestone plan does not reference canonical work path')
    return selected


def atomic_write(path: Path, raw: bytes, prefix: str = '.devflow-write-') -> None:
    if path.is_symlink():
        raise ValueError('Unsafe symlink target: ' + str(path))
    if path.parent.is_symlink():
        raise ValueError('Unsafe symlink parent: ' + str(path.parent))
    fd, name = tempfile.mkstemp(prefix=prefix, dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)
