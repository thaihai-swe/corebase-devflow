"""Canonical workspace layout, identity, allocation and explicit declarations."""
from __future__ import annotations

import json
import re
from pathlib import Path
from ..common import atomic_write, bounded_read, file_lock, load_project_paths, project_file, valid_identifier
from ..context.sources import read_source, redact, safe_file
from ..limits import MAX_SOURCE_BYTES


WORKSPACE_DIRS = ('work', 'milestones', 'releases', 'archive')
WORK_TYPES = ('FEAT', 'BUG', 'EN')
_SLUG = r'[a-z0-9][a-z0-9-]{0,60}'
_PREFIX = '(?:' + '|'.join(WORK_TYPES) + ')'
WORK_ID = re.compile(_PREFIX + r'-(?:[0-9]{3}|[1-9][0-9]{3,})')
WORK_FOLDER = re.compile(rf'({WORK_ID.pattern})-{_SLUG}')
_WORK_LIKE = re.compile(rf'({_PREFIX}-[0-9]+)(?:-|$)')


def resolve_task_file(work: Path | str) -> Path:
    return project_file(work, 'implementation-tasks.json')


def workspace_inventory(parent: Path):
    """Only immediate children of work/ and archive/ can own an identity.

    Report misplaced folders without ever loading their ledgers or evidence.
    """
    active, archived, issues = [], [], {}
    if not parent.exists():
        return active, archived, issues
    for entry in sorted(parent.iterdir()):
        match = _WORK_LIKE.match(entry.name)
        if match and (entry.is_symlink() or entry.is_dir()):
            issues[match[1]] = f'Noncanonical workspace {entry.name}; expected work/{{ID}}-{{slug}}. Review with owner.'
    seen = {}
    for name, items in (('work', active), ('archive', archived)):
        root = project_file(parent, name)
        if not root.exists():
            continue
        for entry in sorted(root.iterdir()):
            identity = _WORK_LIKE.match(entry.name)
            if not identity and not entry.is_symlink() and not entry.is_dir():
                continue
            match = WORK_FOLDER.fullmatch(entry.name)
            if not match or entry.is_symlink() or not entry.is_dir():
                key = identity[1] if identity else entry.name
                issues[key] = f'Unsafe or noncanonical workspace: {name}/{entry.name}; expected {{ID}}-{{slug}}'
                continue
            wid = match[1]
            if wid in seen:
                issues[wid] = f'Ambiguous work workspace for {wid}: {seen[wid]} and {name}/{entry.name}'
            seen[wid] = f'{name}/{entry.name}'
            items.append((wid, entry))
    return active, archived, issues


def layout_issues(parent: Path) -> list[str]:
    """Check coordination folders only for diagnostics, never for work lookup."""
    _, _, issues = workspace_inventory(parent)
    problems = list(issues.values())
    for name in ('milestones', 'releases'):
        collection = project_file(parent, name)
        if not collection.is_dir():
            continue
        for group in sorted(collection.iterdir()):
            if group.is_symlink() or not group.is_dir():
                continue
            for child in sorted(group.iterdir()):
                if _WORK_LIKE.match(child.name) and (child.is_symlink() or child.is_dir()):
                    problems.append('Nested work is not supported: ' + child.relative_to(parent).as_posix())
    return problems


def active_workspaces(parent: Path):
    active, _, issues = workspace_inventory(parent)
    if issues:
        raise ValueError(next(iter(issues.values())))
    return active


def resolve_work(root: Path | str, work_id: str) -> Path:
    if not isinstance(work_id, str) or not WORK_ID.fullmatch(work_id):
        raise ValueError('Unsafe work ID; expected FEAT-001, BUG-001 or EN-001')
    parent = project_file(root, load_project_paths(root)['artifacts_root'])
    active, _, issues = workspace_inventory(parent)
    if work_id in issues:
        raise ValueError(issues[work_id])
    for wid, entry in active:
        if wid == work_id:
            return entry
    raise ValueError('Work workspace not found for ' + work_id)


def check_milestone(base: Path, selected: Path, work_id: str, milestone_id: str) -> None:
    if not valid_identifier(milestone_id):
        raise ValueError('Unsafe milestone ID')
    parent = project_file(base, load_project_paths(base)['artifacts_root'])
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
    text = read_source(base, plan.relative_to(base).as_posix())[0]
    if not re.search(r'(?<![A-Za-z0-9_-])' + re.escape(work_id) + r'(?![A-Za-z0-9_-])', text):
        raise ValueError('Milestone plan does not reference work ID ' + work_id)
    if selected.relative_to(base).as_posix() not in text:
        raise ValueError('Milestone plan does not reference canonical work path')


def work_lock(project: Path):
    """Use one stable per-project lock, ignored by the installed kit's Git rules."""
    path = project_file(project, '.corebase-devflow/.devflow-work.lock')
    path.parent.mkdir(exist_ok=True)
    return file_lock(path)


def _seed_requirements_from_incident(work_id: str, kind: str, incident_rel: str, incident_sha: str, excerpt: str) -> str:
    kind_label = {'FEAT': 'feature', 'BUG': 'defect', 'EN': 'enabler'}[kind]
    return (
        f'---\ntype: WorkRequirements\nwork_id: {work_id}\nstatus: DRAFT\n'
        f'owner_skill: devflow-engineering-specify\n'
        f'sources:\n  - id: "1"\n    uri: {incident_rel}\n\n---\n\n'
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
    )


def init_work(project: Path | str, kind: str, slug: str, from_incident: str | None = None) -> dict:
    """Allocate the next unused FEAT/BUG/EN ID and create its canonical workspace folder (5.3)."""
    prefix = kind.upper()
    if prefix not in WORK_TYPES:
        raise ValueError('Work type must be FEAT, BUG, or EN')
    if not re.fullmatch(_SLUG, slug):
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
    work_dir = project_file(artifacts_dir, 'work')
    with work_lock(base):
        active, archived, issues = workspace_inventory(artifacts_dir)
        if issues:
            raise ValueError(next(iter(issues.values())))
        work_dir.mkdir(parents=True, exist_ok=True)
        numbers = (int(wid.split('-')[1]) for wid, _ in active + archived if wid.startswith(prefix + '-'))
        work_id = f'{prefix}-{max(numbers, default=0) + 1:03d}'
        folder = work_dir / f'{work_id}-{slug}'
        folder.mkdir(exist_ok=False)
    rel = folder.relative_to(base).as_posix()
    result = {
        'schema': 'devflow-init-work', 'status': 'CREATED',
        'work_id': work_id, 'workspace': rel,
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


def _update_requirements(base, req, text, digest, pattern, fence):
    if pattern.search(text):
        updated = pattern.sub(lambda _: fence, text, count=1)
    else:
        updated = text.rstrip('\n') + '\n\n' + fence + '\n'
    raw = updated.encode('utf-8')
    if len(raw) > MAX_SOURCE_BYTES:
        raise ValueError('Updated requirements exceed bounded scan size')
    with work_lock(base):
        if read_source(base, req.relative_to(base).as_posix())[1] != digest:
            raise ValueError('Requirements changed during update; review and retry')
        atomic_write(req, raw)


def set_omission(project: Path | str, work_id: str, stage: str | list[str], reason: str, source_refs: list[str]) -> dict:
    """CLI fence generator for ```devflow-stage-applicability-json``` inside requirements.md (2.3)."""
    base = Path(project).resolve()
    work = resolve_work(base, work_id)
    req = project_file(work, 'requirements.md', required=True)
    text, digest = read_source(base, req.relative_to(base).as_posix())
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    from ..validators.artifacts import APPLICABILITY_BLOCK, stage_omissions
    existing = stage_omissions(base, text)
    candidate = dict(existing)
    for name in [stage] if isinstance(stage, str) else stage:
        candidate[name] = {'reason': reason, 'source_refs': list(source_refs)}
    fence = '```devflow-stage-applicability-json\n' + json.dumps(candidate, indent=2, ensure_ascii=False) + '\n```'
    stage_omissions(base, fence)  # Validate atomically before writing
    _update_requirements(base, req, text, digest, APPLICABILITY_BLOCK, fence)
    return {'status': 'UPDATED', 'path': req.relative_to(base).as_posix(), 'omissions': candidate}


def set_delta(project: Path | str, work_id: str, delta_file: str) -> dict:
    """CLI fence generator for ```devflow-requirement-delta-json``` inside requirements.md (2.3)."""
    base = Path(project).resolve()
    work = resolve_work(base, work_id)
    req = project_file(work, 'requirements.md', required=True)
    from .living_specs import BLOCK as DELTA_BLOCK, parse_delta
    raw_path = safe_file(base, delta_file, must_exist=True)
    raw = bounded_read(raw_path, MAX_SOURCE_BYTES + 1)
    if len(raw) > MAX_SOURCE_BYTES:
        raise ValueError('Delta file exceeds bounded scan size')
    delta_obj = json.loads(raw.decode('utf-8'))
    fence = '```devflow-requirement-delta-json\n' + json.dumps(delta_obj, indent=2, ensure_ascii=False) + '\n```'
    parse_delta(fence, work_id)  # Validate strictly before writing
    text, digest = read_source(base, req.relative_to(base).as_posix())
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    _update_requirements(base, req, text, digest, DELTA_BLOCK, fence)
    return {'status': 'UPDATED', 'path': req.relative_to(base).as_posix(), 'work_id': work_id}
