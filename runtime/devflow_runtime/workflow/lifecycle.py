"""Closure and explicit archival."""
from __future__ import annotations

from pathlib import Path
from .workspace import active_workspaces, resolve_task_file, resolve_work, work_lock
from ..context.sources import read_source
from .applicability import planning_needs
from ..common import load_project_paths, project_file
from ..validators.artifacts import check_work_artifacts
from .overview import resume_details
from .readiness import observation_blockers, lightweight_issue


def close_check(project: Path | str, work_id: str, *, engineering=False) -> dict:
    """Pre-merge closure check: all tasks implemented, fresh passing verifications, reconciled deltas, clean workspace (5.7)."""
    base = Path(project).resolve()
    work = resolve_work(base, work_id)
    blockers = []
    observed = {}
    findings = check_work_artifacts(base, work_id, observed=observed)
    for f in findings:
        if f['severity'] == 'MUST_BLOCK':
            blockers.append(f'{f["path"]}: {f["message"]}')
    data = observed.get('ledger')
    if data is None and resolve_task_file(work).is_file():
        blockers.append('Cannot validate existing task ledger')
    if data is not None:
        if data['plan']['approval'] != 'APPROVED':
            blockers.append('Task plan is not APPROVED')
        for t in data['tasks']:
            if t['execution']['status'] != 'implemented':
                blockers.append(f'{t["id"]}: execution status is {t["execution"]["status"]}')
            # Artifact validation already blocks stale verification, including prerequisite drift.
            if t['verification']['status'] != 'passed':
                blockers.append(f'{t["id"]}: verification not current passed ({t["verification"]["status"]})')
    elif not (work / 'verification-report.md').is_file():
        blockers.append('Missing verification-report.md')
    else:
        issue = lightweight_issue(base, work, work_id, findings)
        if issue:
            blockers.append(issue)
    states, issues = planning_needs(base, work)
    blockers.extend(issues)
    blockers.extend('Unresolved applicability: ' + name for name, state in states.items() if state == 'UNRESOLVED')
    blockers.extend(observation_blockers(resume_details(base, work, work_id, data, None)))
    extra = {}
    if engineering:
        from ..validators.check_cli import run_check_docs
        from .overview import reconciliation
        extra['reconciliation'] = reconciliation(run_check_docs(base, knowledge_map=True))
    return {
        **extra, 'applicability': states, 'schema': 'devflow-close-check',
        'status': 'READY_FOR_HUMAN_MERGE_REVIEW' if not blockers else 'REVIEW_REQUIRED',
        'work_id': work_id, 'blockers': blockers,
        'approval': 'NOT_EVALUATED', 'tests_executed': False, 'state_mutated': False,
    }


def _archive_references(base: Path, artifacts: Path, work: Path) -> list[str]:
    """Flag direct path references in active plans; never rewrite historical evidence."""
    current = work.relative_to(base).as_posix()
    blockers = []
    records = [folder / 'requirements.md' for _, folder in active_workspaces(artifacts) if folder != work]
    for group, names in (('milestones', ('milestone-plan.md', 'milestone-requirements.md')),
                         ('releases', ('release-readiness.md',))):
        root = project_file(artifacts, group)
        if root.is_dir():
            for folder in sorted(root.iterdir()):
                if folder.is_symlink():
                    blockers.append('Unsafe coordination directory: ' + folder.relative_to(base).as_posix())
                elif folder.is_dir():
                    records.extend(folder / name for name in names)
    for record in records:
        if not record.is_file() and not record.is_symlink():
            continue
        locator = record.relative_to(base).as_posix()
        try:
            text, _ = read_source(base, locator)
        except (OSError, ValueError):
            blockers.append('Cannot check workspace references in ' + locator)
            continue
        if current in text or '../work/' + work.name in text:
            blockers.append('Review active workspace path before archiving: ' + locator)
    return blockers


def archive_check(project: Path | str, work_id: str) -> dict:
    """Verify whether a work item is eligible to be moved to artifacts/archive/ by its owner (6.7)."""
    res = close_check(project, work_id)
    base = Path(project).resolve()
    work = resolve_work(base, work_id)
    artifacts_rel = load_project_paths(base)['artifacts_root']
    dest = f'{artifacts_rel}/archive/{work.name}'
    res['blockers'].extend(_archive_references(base, base / artifacts_rel, work))
    return {
        'schema': 'devflow-archive-check',
        'status': 'ELIGIBLE_FOR_ARCHIVE' if not res['blockers'] else 'REVIEW_REQUIRED',
        'work_id': work_id, 'current_path': work.relative_to(base).as_posix(),
        'target_archive_path': dest, 'blockers': res['blockers'],
        'state_mutated': False, 'approval': 'NOT_EVALUATED',
    }


def archive_work(project: Path | str, work_id: str, actor: str, apply: bool = False) -> dict:
    """Verify archive eligibility and, with explicit --apply and --actor, move work to artifacts/archive/."""
    from datetime import datetime, timezone

    if not isinstance(actor, str) or not actor.strip():
        raise ValueError('archive requires an explicit human --actor')
    chk = archive_check(project, work_id)
    if chk['status'] != 'ELIGIBLE_FOR_ARCHIVE':
        return dict(chk, archived=False)
    if not apply:
        return dict(chk, archived=False, ready_to_apply=True)
    base = Path(project).resolve()
    with work_lock(base):
        src = resolve_work(base, work_id)
        if src.relative_to(base).as_posix() != chk['current_path']:
            raise ValueError('Workspace changed during archive; review again')
        dst = project_file(base, chk['target_archive_path'])
        if dst.exists():
            raise ValueError('Archive destination already exists: ' + chk['target_archive_path'])
        dst.parent.mkdir(parents=True, exist_ok=True)
        src.rename(dst)
    return {
        'schema': 'devflow-archive',
        'status': 'ARCHIVED',
        'archived': True,
        'work_id': work_id,
        'actor': actor.strip(),
        'archived_at': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'from_path': chk['current_path'],
        'to_path': chk['target_archive_path'],
        'state_mutated': True,
    }
