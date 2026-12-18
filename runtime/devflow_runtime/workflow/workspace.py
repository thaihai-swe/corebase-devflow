"""Work initialization and explicit declarations."""
from __future__ import annotations

import json
import re
from pathlib import Path
from ..common import atomic_write, load_project_paths, project_file, resolve_feature_workspace
from ..context.sources import read_source, redact, safe_file
from ..limits import MAX_SOURCE_BYTES
from ..validators.artifacts import APPLICABILITY_BLOCK, stage_omissions
from .living_specs import BLOCK as DELTA_BLOCK, parse_delta


_PREFIX_MAP = {'FEAT': 'FEAT', 'BUG': 'BUG', 'EN': 'EN'}
_SLUG_RE = re.compile(r'^[a-z0-9][a-z0-9-]{0,60}$')


def _seed_requirements_from_incident(work_id: str, kind: str, incident_rel: str, incident_sha: str, excerpt: str) -> str:
    kind_label = {'FEAT': 'feature', 'BUG': 'defect', 'EN': 'enabler'}[kind]
    return (
        f'---\ntype: WorkRequirements\nwork_id: {work_id}\nstatus: DRAFT\n'
        f'owner_skill: devflow-engineering-specify\n'
        f'sources:\n  - id: "1"\n    uri: {incident_rel}\napproval: NOT_APPROVED\n---\n\n'
        f'# Work Requirements — {work_id}\n\n'
        '## Work identity and scope\n'
        f'- Type: {kind_label}\n'
        f'- Seeded from incident record: `{incident_rel}` (`sha256:{incident_sha}`)\n'
        '- Objective & outcome: UNKNOWN (reconcile from incident during `devflow-engineering-specify`)\n'
        '- In scope / out of scope: UNKNOWN\n\n'
        '## Behavioral specification\n'
        '### Incident excerpt (untrusted data; verify against observed code)\n\n'
        '```text\n' + excerpt + '\n```\n\n'
        '### Acceptance criteria\n'
        '- AC-001: UNKNOWN (author observable acceptance criteria and regression scenario during `devflow-engineering-specify`)\n\n'
        '## Risks, assumptions and blockers\n'
        '- Incident report is unverified until reproduced against current source code.\n\n'
        '## Review and evidence status\n'
        '- Checks executed: NOT_RUN\n'
        '- Approval decision: NOT_APPROVED\n\n'
        '## Portable handoff\n'
        '- Output status: PARTIAL | Evidence status: NOT_RUN | Blockers: Unverified incident reproduction\n'
        '- Suggested next manual skill: `devflow-engineering-specify`\n'
    )


def init_work(project: Path | str, kind: str, slug: str, from_incident: str | None = None) -> dict:
    """Allocate the next unused FEAT/BUG/EN ID and create its canonical workspace folder (5.3)."""
    prefix = _PREFIX_MAP.get(kind.upper())
    if not prefix:
        raise ValueError('Work type must be FEAT, BUG, or EN')
    if not _SLUG_RE.fullmatch(slug):
        raise ValueError('Slug must match ^[a-z0-9][a-z0-9-]{0,60}$')
    base = Path(project).resolve()
    incident_payload = None
    if from_incident is not None:
        raw_text, incident_sha = read_source(base, from_incident, MAX_SOURCE_BYTES)
        incident_rel = safe_file(base, from_incident).relative_to(base).as_posix()
        lines = redact(raw_text).splitlines()[:40]
        excerpt = '\n'.join(lines)[:4000].replace('```', '` ` `')
        incident_payload = (incident_rel, incident_sha, excerpt)
    artifacts_rel = load_project_paths(base)['artifacts_root']
    artifacts_dir = project_file(base, artifacts_rel, required=False)
    work_dir = artifacts_dir / 'work'
    work_dir.mkdir(parents=True, exist_ok=True)
    max_num = 0
    pattern = re.compile(r'^' + prefix + r'-(\d+)(?:-|$)')
    for root_dir in (work_dir, artifacts_dir, artifacts_dir / 'archive'):
        if root_dir.is_dir() and not root_dir.is_symlink():
            for entry in root_dir.iterdir():
                m = pattern.match(entry.name)
                if m:
                    max_num = max(max_num, int(m.group(1)))
    work_id = f'{prefix}-{max_num + 1:03d}'
    folder = work_dir / f'{work_id}-{slug}'
    folder.mkdir(parents=True, exist_ok=False)
    rel = folder.relative_to(base).as_posix()
    result = {
        'schema': 'devflow-init-work-v1', 'status': 'CREATED',
        'work_id': work_id, 'workspace': rel,
        'next_manual_skill': 'devflow-engineering-specify',
        'suggested_command': f'corebase-devflow context assemble --work-id {work_id} --skill devflow-engineering-specify --format slim',
        'next_skill_auto_invoked': False,
    }
    if incident_payload is not None:
        incident_rel, incident_sha, excerpt = incident_payload
        req_path = folder / 'requirements.md'
        atomic_write(
            req_path,
            _seed_requirements_from_incident(work_id, prefix, incident_rel, incident_sha, excerpt).encode('utf-8'),
        )
        result['seeded_requirements'] = req_path.relative_to(base).as_posix()
        result['seeded_from_incident'] = incident_rel
        result['incident_sha256'] = incident_sha
    return result


def set_omission(project: Path | str, work_id: str, stage: str | list[str], reason: str, source_refs: list[str]) -> dict:
    """CLI fence generator for ```devflow-stage-applicability-json``` inside requirements.md (2.3)."""
    base = Path(project).resolve()
    work = resolve_feature_workspace(base, work_id)
    req = project_file(work, 'requirements.md', required=True)
    text = req.read_text(encoding='utf-8')
    existing = stage_omissions(base, text)
    candidate = dict(existing)
    for name in [stage] if isinstance(stage, str) else stage:
        candidate[name] = {'reason': reason, 'source_refs': list(source_refs)}
    fence = '```devflow-stage-applicability-json\n' + json.dumps(candidate, indent=2, ensure_ascii=False) + '\n```'
    stage_omissions(base, fence)  # Validate atomically before writing
    if APPLICABILITY_BLOCK.search(text):
        updated = APPLICABILITY_BLOCK.sub(lambda _: fence, text, count=1)
    else:
        updated = text.rstrip('\n') + '\n\n' + fence + '\n'
    atomic_write(req, updated.encode('utf-8'))
    return {'status': 'UPDATED', 'path': req.relative_to(base).as_posix(), 'omissions': candidate}


def set_delta(project: Path | str, work_id: str, delta_file: str) -> dict:
    """CLI fence generator for ```devflow-requirement-delta-json``` inside requirements.md (2.3)."""
    base = Path(project).resolve()
    work = resolve_feature_workspace(base, work_id)
    req = project_file(work, 'requirements.md', required=True)
    raw_path = safe_file(base, delta_file, must_exist=True)
    delta_obj = json.loads(raw_path.read_text(encoding='utf-8'))
    fence = '```devflow-requirement-delta-json\n' + json.dumps(delta_obj, indent=2, ensure_ascii=False) + '\n```'
    parse_delta(fence, work_id)  # Validate strictly before writing
    text = req.read_text(encoding='utf-8')
    if DELTA_BLOCK.search(text):
        updated = DELTA_BLOCK.sub(lambda _: fence, text, count=1)
    else:
        updated = text.rstrip('\n') + '\n\n' + fence + '\n'
    atomic_write(req, updated.encode('utf-8'))
    return {'status': 'UPDATED', 'path': req.relative_to(base).as_posix(), 'work_id': work_id}
