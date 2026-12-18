"""Read-only advice from current work observations."""
from __future__ import annotations

from pathlib import Path
from .baseline import baseline_issue
from .applicability import OWNERS, planning_needs
from ..context.sources import read_source
from ..tasks.projections import next_ready_task
from ..tasks.store import load_work
from ..validators.artifacts import check_work_artifacts
from .overview import resume_details


def observation_blockers(details):
    issues = [tid + ': confirm current actor, approval and start authorization'
              for tid, state in details['start_receipts'].items() if state == 'REVIEW_REQUIRED']
    stray = [entry['path'] for entry in details['recovery'] if entry['blocking']]
    if stray:
        issues.append('Interrupted or unsafe writes in workspace: ' + ', '.join(sorted(stray)))
    if details['delta'] not in ('NOT_DECLARED', 'MATCHES_PREVIEW_AS_CHECKED', 'MISSING_REQUIREMENTS'):
        issues.append('Living requirement delta not reconciled (' + details['delta'] + ')')
    return issues


def next_step(project: Path | str, work_id: str) -> dict:
    base = Path(project).resolve()
    data, token, work = load_work(base, work_id)
    ready = next_ready_task(data, work, base, token) if data else None
    return advise(base, work, work_id, ready, resume_details(base, work, work_id, data, ready))


def advise(base, work, work_id, ready, details):
    verif = work / 'verification-report.md'
    states, issues = planning_needs(base, work)
    unresolved = [name for name, state in states.items() if state == 'UNRESOLVED']
    blockers = []
    delivery, action_id = 'NOT_READY', None
    if unresolved:
        skill = OWNERS[unresolved[0]] if len(unresolved) == 1 else 'devflow-engineering-specify'
        reason = 'Resolve applicability or provide current sources: ' + ', '.join(unresolved)
    else:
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

    issues.extend(observation_blockers(details))
    if issues:
        blockers = issues + blockers
        delivery, skill, action_id, reason = 'REVIEW_REQUIRED', None, None, issues[0]
    cmd = None
    if skill and skill.startswith('devflow-'):
        task_arg = f' --task-id {action_id}' if action_id else ''
        cmd = f'corebase-devflow context assemble --work-id {work_id} --skill {skill}{task_arg} --format slim'
    elif skill == 'human-plan-approval':
        cmd = ready['suggested_commands'][0]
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
