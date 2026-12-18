"""E2E workflow helpers: init-work, next, close-check, archive-check, and fence generators (2.3, 5.3, 5.5, 5.7, 6.7)."""
from __future__ import annotations

import json
import re
from pathlib import Path

from .baseline import baseline_issue
from .applicability import OWNERS, planning_needs
from ..common import (
    atomic_write,
    load_project_paths,
    project_file,
    resolve_feature_workspace,
    resolve_task_file,
)
from ..context.sources import git_snapshot, read_source, redact, safe_file
from ..limits import MAX_SOURCE_BYTES
from ..tasks.lifecycle import freshness_details
from ..tasks.projections import next_ready_task, parallel_ready
from ..tasks.store import load as load_task_file, load_work
from ..validators.artifacts import APPLICABILITY_BLOCK, check_work_artifacts, stage_omissions
from .overview import resume_details
from .living_specs import BLOCK as DELTA_BLOCK, parse_delta, preview as delta_preview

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


def observation_blockers(details):
    issues = [tid + ': confirm current actor, approval and start authorization'
              for tid, state in details['start_receipts'].items() if state == 'REVIEW_REQUIRED']
    stray = [entry['path'] for entry in details['recovery'] if entry['blocking']]
    if stray:
        issues.append('Interrupted or unsafe writes in workspace: ' + ', '.join(sorted(stray)))
    if details['delta'] not in ('NOT_DECLARED', 'MATCHES_PREVIEW_AS_CHECKED', 'MISSING_REQUIREMENTS'):
        issues.append('Living requirement delta not reconciled (' + details['delta'] + ')')
    return issues


def next_step(project: Path | str, work_id: str, *, _readiness=None, _details=None) -> dict:
    """Read-only advisor inspecting artifacts, tasks, and freshness to recommend the exact next manual skill."""
    base = Path(project).resolve()
    work = resolve_feature_workspace(base, work_id)
    if _details is None:
        data, token, _ = load_work(base, work_id)
        _readiness = next_ready_task(data, work, base, token) if data else None
        _details = resume_details(base, work, work_id, data, _readiness)
    verif = work / 'verification-report.md'
    states, issues = planning_needs(base, work)
    unresolved = [name for name, state in states.items() if state == 'UNRESOLVED']
    blockers = []
    delivery, action_id = 'NOT_READY', None
    if unresolved:
        skill = OWNERS[unresolved[0]] if len(unresolved) == 1 else 'devflow-engineering-specify'
        reason = 'Resolve applicability or provide current sources: ' + ', '.join(unresolved)
    else:
        ready = _readiness
        if ready:
            delivery, action_id = ready['delivery_status'], ready['action_task_id']
            skill, reason, blockers = ready['recommended_next_manual_skill'], ready['reason'], ready['blockers']
            if delivery == 'VERIFIED' and not verif.is_file():
                delivery, skill, reason = 'VERIFICATION_BLOCKED', 'devflow-quality-verify', 'Restore missing verification-report.md'
                blockers = [reason]
        else:
            if not verif.is_file():
                skill = 'devflow-development-implement'
                delivery = 'READY'
                reason = 'Lightweight route without task ledger: implement bounded change, then verify'
            else:
                issue = lightweight_issue(base, work, work_id)
                if issue:
                    delivery, skill = 'VERIFICATION_BLOCKED', 'devflow-quality-verify'
                    reason = issue
                    blockers = [reason]
                else:
                    delivery, skill = 'AWAITING_HUMAN_REVIEW', None
                    reason = 'Lightweight route: passing evidence recorded; release not authorized'

    issues.extend(observation_blockers(_details))
    if issues:
        blockers = issues + blockers
        delivery, skill, action_id, reason = 'REVIEW_REQUIRED', None, None, issues[0]
    cmd = None
    if skill and skill.startswith('devflow-'):
        task_arg = f' --task-id {action_id}' if action_id else ''
        cmd = f'corebase-devflow context assemble --work-id {work_id} --skill {skill}{task_arg} --format slim'
    elif skill == 'human-plan-approval':
        cmd = _readiness['suggested_commands'][0]
    return {
        'schema': 'devflow-workflow-next-v1', 'status': 'REVIEW_REQUIRED' if blockers else 'ADVISORY',
        'delivery_status': delivery, 'action_task_id': action_id, 'applicability': states,
        'work_id': work_id, 'recommended_next_manual_skill': skill, 'reason': reason,
        'suggested_command': cmd, 'blockers': blockers,
        'approval': 'NOT_EVALUATED', 'next_skill_auto_invoked': False,
    }


def lightweight_issue(base, work, work_id, findings=None):
    from ..tasks.verification import passing_assessment, report_rows
    from ..validators.artifacts import AC, TEST_ID

    failure = 'Lightweight verification requires both axes PASS, current evidence and complete AC coverage without FAIL, BLOCKED or NOT_RUN'
    if findings is None:
        findings = check_work_artifacts(base, work_id)
    if any(f['severity'] == 'MUST_BLOCK' for f in findings):
        return failure
    text, _ = read_source(base, (work / 'verification-report.md').relative_to(base).as_posix())
    if not passing_assessment(text):
        return failure
    covered, assessed, executed = set(), set(), set()
    for row in report_rows(text):
        key = row[0]
        if AC.fullmatch(key):
            if len(row) != 5 or key in assessed or row[3].upper() != 'PASS':
                return failure
            assessed.add(key)
        elif TEST_ID.fullmatch(key):
            if len(row) != 9 or row[2].upper() != 'PASS' or key in executed:
                return failure
            executed.add(key)
            covered.update(ac.strip() for ac in row[1].split(','))
    requirements = work / 'requirements.md'
    required = set(AC.findall(requirements.read_text(encoding='utf-8'))) if requirements.is_file() else set()
    if not required or not executed or not required.issubset(assessed) or not assessed.issubset(covered):
        return failure
    return baseline_issue(base, work, work_id, text)


def close_check(project: Path | str, work_id: str, *, engineering=False) -> dict:
    """Pre-merge closure check: all tasks implemented, fresh passing verifications, reconciled deltas, clean workspace (5.7)."""
    base = Path(project).resolve()
    work = resolve_feature_workspace(base, work_id)
    blockers = []
    findings = check_work_artifacts(base, work_id)
    for f in findings:
        if f['severity'] == 'MUST_BLOCK':
            blockers.append(f'{f["path"]}: {f["message"]}')
    data, _, _ = load_work(base, work_id)
    if data is not None:
        if data['plan']['approval'] != 'APPROVED':
            blockers.append('Task plan is not APPROVED')
        for t in data['tasks']:
            if t['execution']['status'] != 'implemented':
                blockers.append(f'{t["id"]}: execution status is {t["execution"]["status"]}')
            is_fresh, reasons = freshness_details(t, work, base, _state=(data, work))
            if t['verification']['status'] != 'passed' or not is_fresh:
                detail = '; '.join(r['path'] for r in reasons) if reasons else t['verification']['status']
                blockers.append(f'{t["id"]}: verification not current passed ({detail})')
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
        **extra, 'applicability': states, 'schema': 'devflow-close-check-v1',
        'status': 'READY_FOR_HUMAN_MERGE_REVIEW' if not blockers else 'REVIEW_REQUIRED',
        'work_id': work_id, 'blockers': blockers,
        'approval': 'NOT_EVALUATED', 'tests_executed': False, 'state_mutated': False,
    }


def archive_check(project: Path | str, work_id: str) -> dict:
    """Verify whether a work item is eligible to be moved to artifacts/archive/ by its owner (6.7)."""
    res = close_check(project, work_id)
    base = Path(project).resolve()
    work = resolve_feature_workspace(base, work_id)
    artifacts_rel = load_project_paths(base)['artifacts_root']
    dest = f'{artifacts_rel}/archive/{work.name}'
    return {
        'schema': 'devflow-archive-check-v1',
        'status': 'ELIGIBLE_FOR_ARCHIVE' if not res['blockers'] else 'REVIEW_REQUIRED',
        'work_id': work_id, 'current_path': work.relative_to(base).as_posix(),
        'target_archive_path': dest, 'blockers': res['blockers'],
        'state_mutated': False, 'approval': 'NOT_EVALUATED',
    }


def archive_work(project: Path | str, work_id: str, actor: str, apply: bool = False) -> dict:
    """Verify archive eligibility and, with explicit --apply and --actor, move work to artifacts/archive/."""
    import shutil
    from datetime import datetime, timezone

    if not isinstance(actor, str) or not actor.strip():
        raise ValueError('archive requires an explicit human --actor')
    chk = archive_check(project, work_id)
    if chk['status'] != 'ELIGIBLE_FOR_ARCHIVE':
        return dict(chk, archived=False)
    if not apply:
        return dict(chk, archived=False, ready_to_apply=True)
    base = Path(project).resolve()
    src = base / chk['current_path']
    dst = base / chk['target_archive_path']
    if dst.exists():
        raise ValueError('Archive destination already exists: ' + chk['target_archive_path'])
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), str(dst))
    return {
        'schema': 'devflow-archive-v1',
        'status': 'ARCHIVED',
        'archived': True,
        'work_id': work_id,
        'actor': actor.strip(),
        'archived_at': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'from_path': chk['current_path'],
        'to_path': chk['target_archive_path'],
        'state_mutated': True,
    }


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


def workspace_status(project: Path | str, work_id: str | None = None, *, resume=False, engineering=False, release=None) -> dict:
    """Read-only dashboard summarizing active work items, stage completeness, task progress, and stale flags."""
    base = Path(project).resolve()
    artifacts_rel = load_project_paths(base)['artifacts_root']
    artifacts_dir = base / artifacts_rel
    if engineering and (not work_id or resume):
        raise ValueError('Engineering status requires a single work ID')
    items = []
    if work_id:
        folders = [resolve_feature_workspace(base, work_id)]
    elif artifacts_dir.is_dir():
        candidates = []
        for scan_dir in (artifacts_dir / 'work', artifacts_dir):
            if scan_dir.is_dir() and not scan_dir.is_symlink():
                candidates.extend(
                    p for p in scan_dir.iterdir()
                    if p.is_dir() and not p.is_symlink() and p.name not in ('work', 'milestones', 'releases', 'archive')
                    and re.match(r'^(?:FEAT|BUG|EN)-\d+', p.name)
                )
        folders = sorted(candidates, key=lambda p: p.name)
    else:
        folders = []
    for folder in folders:
        m = re.match(r'^((?:FEAT|BUG|EN)-\d+)', folder.name)
        wid = work_id or (m.group(1) if m else folder.name)
        stages = {
            'requirements': (folder / 'requirements.md').is_file(),
            'design': (folder / 'technical-design.md').is_file(),
            'tests': (folder / 'test-specification.md').is_file(),
            'verification': (folder / 'verification-report.md').is_file(),
        }
        data, details = None, {}
        task_summary = None
        stale_tasks = []
        ready = None
        try:
            task_path = resolve_task_file(folder)
            if task_path.is_file():
                data, token = load_task_file(task_path, base)
                if data['work_id'] != wid:
                    raise ValueError('Task ledger work ID mismatch')
                ready = next_ready_task(data, folder, base, token)
                counts = {'pending': 0, 'in_progress': 0, 'implemented': 0, 'blocked': 0, 'verified_passed': 0, 'stale': 0}
                for t in data['tasks']:
                    ex = t['execution']['status']
                    counts[ex] = counts.get(ex, 0) + 1
                    state = ready['verification_states'].get(t['id'])
                    if state == 'stale':
                        counts['stale'] += 1
                        stale_tasks.append(t['id'])
                    elif state == 'passed':
                        counts['verified_passed'] += 1
                mapped = {ac for t in data['tasks'] for ac in t['spec']['ac']}
                outstanding = {ac for t in data['tasks'] if ready['verification_states'].get(t['id']) != 'passed'
                               for ac in t['spec']['ac']}
                counts.update(mapped_acs=len(mapped), mapped_acs_verified=len(mapped - outstanding))
                if not resume:
                    details['parallel'] = parallel_ready(data, folder, base, token, ready)
                task_summary = {'plan_approval': data['plan']['approval'], 'total': len(data['tasks']), **counts}
            observations = resume_details(base, folder, wid, data, ready)
            if resume:
                details = observations
            nxt = next_step(base, wid, _readiness=ready, _details=observations)
        except (ValueError, OSError) as exc:
            task_summary = {'error': str(exc)}
            nxt = {'delivery_status': 'INCONSISTENT', 'reason': str(exc), 'blockers': [str(exc)]}
        items.append({
            'work_id': wid,
            'path': folder.relative_to(base).as_posix(),
            'stages': stages, 'applicability': nxt.get('applicability', {}), **details,
            'tasks': task_summary,
            'stale_tasks': stale_tasks,
            'delivery_status': nxt['delivery_status'], 'action_task_id': nxt.get('action_task_id'),
            'blockers': nxt['blockers'], 'verification_states': ready['verification_states'] if ready else {},
            'recommended_next_manual_skill': nxt.get('recommended_next_manual_skill'),
            'reason': nxt.get('reason'),
        })
    status = 'OK'
    if engineering:
        from .overview import engineering_action, engineering_status
        item = items[0]
        if task_summary and 'error' in task_summary:
            raise ValueError(task_summary['error'])
        report = engineering_status(base, wid, data, item['verification_states'], release)
        item['engineering'] = report
        action = engineering_action(report, item)
        report['next_action'] = action or item['reason']
        if action:
            status = 'REVIEW_REQUIRED'
            item.update(delivery_status=status, recommended_next_manual_skill=None,
                        action_task_id=None, reason=action)
            if action not in item['blockers']:
                item['blockers'].append(action)
    return {
        'schema': 'devflow-workspace-status-v1',
        'status': status,
        'artifacts_root': artifacts_rel,
        'work_count': len(items),
        'items': items,
        'approval': 'NOT_EVALUATED',
        'state_mutated': False,
        'next_skill_auto_invoked': False,
    }


def resume(project, wid):
    result = workspace_status(Path(project).resolve(), wid, resume=True)
    result['git'] = git_snapshot(project)
    item = result['items'][0]
    if (item['delivery_status'] in ('INCONSISTENT', 'STALE', 'VERIFICATION_BLOCKED', 'REWORK_REQUIRED')
            or item['blockers'] or item.get('recovery') or item.get('task_issues')):
        result['status'] = 'REVIEW_REQUIRED'
    return result
