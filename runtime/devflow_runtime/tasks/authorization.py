"""Issue and validate local decision receipts. The host controls actual permission."""
from __future__ import annotations

import json
import re
import uuid
from pathlib import Path

from ..common import bounded_json
from ..errors import DevFlowError
from ..limits import MAX_RECEIPT_BYTES
from .schema import local, shape, strings, text
from .store import atomic, digest

_IMMUTABLE_REF = re.compile(r'^(?:https://[^\s]+|git:[A-Za-z0-9_./@-]+)$')


def receipt(project: Path | str, ref: str) -> dict:
    path = local(project, ref, True)
    return bounded_json(path, MAX_RECEIPT_BYTES)


def authorize(data: dict, task_id: str, project: Path | str, ref: str, operation: str, skill: str) -> dict:
    record = receipt(project, ref)
    shape(record, ('work_id', 'plan_revision', 'tasks', 'skill', 'operations', 'authority', 'actor', 'evidence'),
          ('pr_url', 'git_ref', 'rework_basis'))
    strings(record['tasks'], 'authorization.tasks')
    strings(record['operations'], 'authorization.operations')
    if type(record['plan_revision']) is not int:
        raise ValueError('Authorization plan revision must be an integer')
    for key in ('authority', 'actor', 'evidence'):
        text(record.get(key), 'authorization.' + key)
    for opt in ('pr_url', 'git_ref'):
        if opt in record:
            text(record[opt], 'authorization.' + opt)
            if not _IMMUTABLE_REF.fullmatch(record[opt]):
                raise ValueError(f'authorization.{opt} must be an HTTPS URL or git:<ref>')
    if not local(project, record['evidence'], True).stat().st_size:
        raise ValueError('Authorization decision evidence is empty')
    if (record.get('work_id') != data['work_id'] or record.get('plan_revision') != data['plan']['revision']
            or task_id not in record.get('tasks', []) or record.get('skill') != skill
            or operation not in record.get('operations', [])):
        raise DevFlowError('DF_ERR_AUTHORIZATION', 'Authorization does not cover task, skill, operation and current plan revision',
                           'Confirm explicit permission and obtain a current scoped receipt.')
    return record


def rework_basis(task: dict) -> str:
    return digest(json.dumps(task, sort_keys=True).encode('utf-8'))


def issue_authorization(data, token, project, work, *, skill, actor, note, task_ids=(),
                        all_tasks=False, rework=False, pr_url=None, git_ref=None):
    skill_ops = {
        'devflow-development-implement': ['start', 'progress', 'check', 'finish', 'block'],
        'devflow-quality-verify': ['verify', 'refresh'],
        'devflow-development-tasks': ['revise'],
        'reviewer': ['approve'],
    }
    if skill not in skill_ops or (task_ids and all_tasks):
        raise ValueError('Choose a valid skill and one authorization scope')
    if not (actor or "").strip() or not (note or "").strip():
        raise ValueError('Authorization requires a named actor and decision note')
    if skill != 'devflow-development-tasks' and not task_ids and not all_tasks:
        raise ValueError('Choose explicit --task-id ID or --all-tasks')
    by_id = {t['id']: t for t in data['tasks']}
    if any(tid not in by_id for tid in task_ids):
        raise ValueError('Unknown task_id for authorization')
    if rework:
        if skill != 'devflow-development-implement' or not task_ids:
            raise ValueError('Rework requires implementation authorization for named --task-id values')
        if any(by_id[tid]['execution']['status'] != 'implemented' for tid in task_ids):
            raise ValueError('Rework requires implemented tasks')
        skill_ops[skill].append('rework')
    target_tasks = list(task_ids) if task_ids else [t['id'] for t in data['tasks']]
    if not task_ids and skill in ('devflow-development-tasks', 'devflow-quality-verify'):
        target_tasks.append('*')
    for ref in (pr_url, git_ref):
        if ref and not _IMMUTABLE_REF.fullmatch(ref):
            raise ValueError('Expected an HTTPS URL or git:<ref>')
    ev_dir = work / 'evidence'
    if ev_dir.is_symlink():
        raise ValueError('Unsafe evidence directory symlink')
    ev_dir.mkdir(parents=True, exist_ok=True)
    tag = uuid.uuid4().hex
    note_path = ev_dir / f'auth-note-{tag}.txt'
    atomic(note_path, f'actor: {actor}\nskill: {skill}\nnote: {note}\n'.encode('utf-8'))
    auth_obj = {
        'work_id': data['work_id'],
        'plan_revision': data['plan']['revision'],
        'tasks': target_tasks,
        'skill': skill,
        'operations': skill_ops[skill],
        'authority': f'explicit user authorization ({skill})',
        'actor': actor,
        'evidence': note_path.relative_to(project).as_posix(),
    }
    if rework:
        auth_obj['rework_basis'] = {tid: rework_basis(by_id[tid]) for tid in target_tasks}
    if pr_url:
        auth_obj['pr_url'] = pr_url
    if git_ref:
        auth_obj['git_ref'] = git_ref
    auth_path = ev_dir / f'auth-{skill.split("-")[-1]}-{tag}.json'
    atomic(auth_path, (json.dumps(auth_obj, indent=2) + '\n').encode('utf-8'))
    return {
        'status': 'AUTHORIZED',
        'work_id': data['work_id'],
        'skill': skill,
        'tasks': target_tasks, 'operations': auth_obj['operations'],
        'expected': token,
        'authorization_path': auth_path.relative_to(project).as_posix(),
        'evidence_path': note_path.relative_to(project).as_posix(),
    }
