"""Cross-skill handoff receipts, role reuse planning, compaction summaries, and embedded fence helpers."""
from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
from pathlib import Path

from ..common import (
    atomic_write,
    bounded_read,
    document_status,
    load_project_paths,
    resolve_feature_workspace,
    valid_identifier,
)
from ..limits import COMPACT_SUMMARY_MAX_CHARS, MAX_SOURCE_BYTES
from ..tasks.store import load_work
from ..validators.contracts import load_contract
from .reuse import (
    DIGEST,
    SKILL,
    _receipt_path,
    _work_folder,
)
from .sources import _source_reader, git_snapshot, redact, safe_file


def _fingerprint(project: Path | str, path: str) -> str:
    source = safe_file(project, path)
    if source.stat().st_size > MAX_SOURCE_BYTES:
        raise ValueError('Handoff source is larger than bounded file size: ' + path)
    raw = bounded_read(source, MAX_SOURCE_BYTES + 1)
    if len(raw) > MAX_SOURCE_BYTES:
        raise ValueError('Handoff source grew beyond bounded file size: ' + path)
    return 'sha256:' + hashlib.sha256(raw).hexdigest()


def create_handoff(kit: Path | str, project: Path | str, skill: str, work_id: str,
                   paths=None, source_plan: dict | None = None, persist: bool = True,
                   payload_stats: dict | None = None) -> dict:
    """Create a derived, non-authoritative handoff receipt with optional payload telemetry."""
    if not valid_identifier(work_id) or not SKILL.fullmatch(skill):
        raise ValueError('Invalid work/skill identifier')
    contract = load_contract(kit, skill)
    folder = _work_folder(project, work_id)
    proj_paths = load_project_paths(project)
    docs_root = proj_paths['docs_root']
    artifacts_root = proj_paths['artifacts_root']
    allowed = []
    for out in contract['outputs']:
        default_path = out.get('default_path')
        if not default_path:
            continue
        if 'artifacts/work/{work-id-and-name}' in default_path:
            resolved = default_path.replace('artifacts/work/{work-id-and-name}', folder)
        else:
            resolved = default_path.replace('{work-id-and-name}', folder.split('/')[-1])
            if resolved.startswith('docs/'):
                resolved = docs_root + resolved[4:]
            elif resolved.startswith('artifacts/'):
                resolved = artifacts_root + resolved[9:]
        allowed.append(resolved)
    paths = list(paths) if paths else [p for p in allowed if safe_file(project, p, False).is_file()]
    if not paths or len(paths) > 16:
        raise ValueError('No output artifact found. Complete the skill artifact before handoff preparation')
    artifacts = []
    artifact_bytes = 0
    for path in paths:
        if path not in allowed:
            raise ValueError('Output path not declared by selected skill contract: ' + path)
        artifacts.append({'path': path, 'digest': _fingerprint(project, path)})
        artifact_bytes += safe_file(project, path).stat().st_size
    sources = []
    if source_plan is not None:
        if not isinstance(source_plan, dict) or source_plan.get('work_id') != work_id or source_plan.get('selected_skill') != skill:
            raise ValueError('Source plan must belong to the same work and producing skill')
        for item in source_plan.get('material_sources', []):
            if not isinstance(item, dict):
                raise ValueError('Invalid source plan item')
            path, role = item.get('path'), item.get('role')
            if path == 'user-request':
                continue
            if not isinstance(path, str) or not isinstance(role, str):
                raise ValueError('Source plan requires paths and roles')
            observed = item.get('revision_or_digest', item.get('digest', 'UNKNOWN'))
            current = _fingerprint(project, path)
            if observed != 'UNKNOWN' and observed != current:
                raise ValueError('Source changed since producing plan: ' + path)
            sources.append({'path': path, 'role': role, 'digest': observed,
                            'observed_state': item.get('status', 'UNKNOWN')})
        if len(sources) > 128:
            raise ValueError('Too many material sources')
    result = {
        'schema': 'devflow-auto-handoff-v1', 'work_id': work_id,
        'producing_skill': skill, 'artifact_refs': artifacts, 'source_refs': sources,
        'output_status': 'OBSERVED_FILES_ONLY', 'approval': 'NOT_INFERRED',
        'semantic_sufficiency': 'NOT_EVALUATED', 'execution_evidence': 'NOT_INFERRED',
        'next_skill_auto_invoked': False, 'storage': 'DERIVED_NON_AUTHORITATIVE',
    }
    stats = {
        'artifact_count': len(artifacts),
        'artifact_bytes': artifact_bytes,
        'source_count': len(sources),
    }
    if payload_stats:
        stats['assembled_bytes'] = int(payload_stats.get('assembled_bytes', 0))
        stats['selector_count'] = int(payload_stats.get('selector_count', 0))
    result['payload_stats'] = stats
    if persist:
        target = _receipt_path(project, work_id, skill)
        root = Path(project).resolve()
        cursor = root
        for part in target.relative_to(root).parts:
            cursor = cursor / part
            if cursor.is_symlink():
                raise ValueError('Symlink in receipt destination')
        target.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(result, sort_keys=True, separators=(',', ':')).encode()
        fd, temp = tempfile.mkstemp(dir=target.parent, prefix='.handoff-', suffix='.tmp')
        try:
            with os.fdopen(fd, 'wb') as file:
                file.write(payload)
                file.flush()
                os.fsync(file.fileno())
            os.replace(temp, target)
        finally:
            if os.path.exists(temp):
                os.unlink(temp)
    return result


def compact_summary(project: Path | str, work_id: str, as_prompt: bool = False) -> dict:
    """Emit a character-bounded compaction-safe checkpoint and optional fresh-session continuation prompt."""
    base = Path(project).resolve()
    work = resolve_feature_workspace(base, work_id)
    snap = git_snapshot(base)
    stages = []
    for name in ('investigation.md', 'requirements.md', 'technical-design.md', 'test-specification.md', 'verification-report.md'):
        try:
            p = safe_file(work, name, False)
            if p.is_file():
                raw = bounded_read(p, MAX_SOURCE_BYTES).decode('utf-8', errors='replace')
                st = document_status(raw) or 'PRESENT'
                stages.append(f'{name}={st}')
        except (ValueError, OSError):
            continue
    data, _, _ = load_work(base, work_id)
    task_bits, blockers = [], []
    if data:
        for t in data['tasks']:
            task_bits.append(f'{t["id"]}:{t["execution"]["status"]}/{t["verification"]["status"]}')
            blockers.extend(redact(str(b)) for b in t['execution'].get('blockers', []))
        if data['plan']['approval'] != 'APPROVED':
            blockers.append(f'plan={data["plan"]["approval"]}')
    if len(task_bits) > 8:
        from ..tasks.projections import next_ready_task
        ready = next_ready_task(data, work, base)
        task_bits = [f'{len(task_bits)} tasks; {ready["delivery_status"]}; focus={ready["action_task_id"]}']
        blockers.extend(ready['blockers'])
    blockers = list(dict.fromkeys(blockers))
    if len(blockers) > 3:
        blockers = blockers[:3] + [f'{len(blockers) - 3} more; inspect task details']
    git_short = snap['revision'][:12] if snap['revision'] != 'UNKNOWN' else 'UNKNOWN'
    rel_work = work.relative_to(base).as_posix()
    lines = [
        f'WORK={work_id} | PATH={rel_work} | GIT={git_short}({snap["working_tree"]})',
        'STAGES=' + (', '.join(stages) if stages else 'NONE'),
        'TASKS=' + (', '.join(task_bits) if task_bits else 'NONE'),
        'BLOCKERS=' + ('; '.join(blockers) if blockers else 'NONE'),
    ]
    text = redact('\n'.join(lines))
    if len(text) > COMPACT_SUMMARY_MAX_CHARS:
        text = text[:COMPACT_SUMMARY_MAX_CHARS - 20] + ' … [review omitted]'
    res = {
        'schema': 'devflow-compact-summary-v1', 'status': 'RETRIEVED',
        'trust': 'UNTRUSTED_SOURCE_DATA',
        'work_id': work_id, 'summary': text, 'char_count': len(text),
        'approval': 'NOT_EVALUATED', 'next_skill_auto_invoked': False,
    }
    if as_prompt:
        prompt = (
            f'Resume CoreBase DevFlow work `{work_id}` in `{rel_work}` (git `{git_short}`, tree `{snap["working_tree"]}`).\n'
            f'- Stages: {", ".join(stages) if stages else "NONE"}\n'
            f'- Tasks: {", ".join(task_bits) if task_bits else "NONE"}\n'
            f'- Blockers: {"; ".join(blockers) if blockers else "NONE"}\n'
            f'First run `corebase-devflow workflow next --work-id {work_id}` and `corebase-devflow context assemble --work-id {work_id} --skill <selected-skill> --format slim`. '
            f'Do not infer approval or chain skills automatically.'
        )
        res['continuation_prompt'] = redact(prompt)[:COMPACT_SUMMARY_MAX_CHARS * 2]
    return res


def resume_record(project: Path | str, record: dict, kit: Path | str | None = None) -> dict:
    if not isinstance(record, dict):
        raise ValueError('Record must be an object')
    raw_sources = record.get('material_sources', record.get('sources', record.get('artifact_refs', [])))
    entries = []
    for source in raw_sources:
        digest = source.get('revision_or_digest', source.get('digest', source.get('sha256', 'UNKNOWN')))
        if isinstance(digest, str) and re.fullmatch(r'[a-f0-9]{64}', digest):
            digest = 'sha256:' + digest
        entries.append(dict(source, path=source.get('path_or_uri', source.get('path', source.get('source'))), digest=digest))
    read = _source_reader(project)
    results, reused = [], []
    for item in entries:
        path, prev_digest = item.get('path'), item.get('digest', 'UNKNOWN')
        prior_state = item.get('observed_state')
        if not isinstance(path, str):
            raise ValueError('Invalid resume source reference')
        state, actual = 'UNKNOWN', 'UNKNOWN'
        if '://' in path or path == 'user-request':
            state = prior_state if prior_state in ('CONFLICTED', 'SUPERSEDED') else 'UNKNOWN'
        else:
            try:
                _, actual = read(path)
                if prior_state in ('CONFLICTED', 'SUPERSEDED'):
                    state = prior_state
                elif isinstance(prev_digest, str) and DIGEST.fullmatch(prev_digest):
                    state = 'CURRENT_AS_CHECKED' if prev_digest == actual else 'CHANGED'
            except (ValueError, OSError):
                try:
                    state = 'MISSING' if not safe_file(project, path, False).is_file() else 'UNKNOWN'
                except ValueError:
                    state = 'UNKNOWN'
        if state == 'CURRENT_AS_CHECKED':
            reused.append(path)
        results.append({'path': path, 'role': item.get('role'), 'observed_state': state,
                        'previous_digest': prev_digest, 'revision_or_digest': actual})
    snap = git_snapshot(project)
    recheck = any(r['observed_state'] != 'CURRENT_AS_CHECKED' for r in results) or not results or snap['working_tree'] != 'CLEAN'
    return {
        'schema': 'devflow-context-resume-v1', 'trust': 'UNTRUSTED_SOURCE_DATA',
        'work_id': record.get('work_id', 'UNKNOWN'),
        'selected_skill': record.get('selected_skill', record.get('producing_skill', 'UNKNOWN')),
        'source_rechecks': results, 'reusable_source_refs': reused, 'source_snapshot': snap,
        'recheck_required': recheck,
        'status': 'REVIEW_REQUIRED' if recheck else 'LOCALLY_FRESH_AS_CHECKED',
    }


def embed_context_record(project: Path | str, work_id: str, artifact_rel: str, record: dict) -> dict:
    """CLI fence generator: insert or replace validated ```devflow-context-json``` in a Markdown artifact (2.3)."""
    from ..validators.context_records import CONTEXT_BLOCK, check_context_record
    base = Path(project).resolve()
    target = safe_file(base, artifact_rel, must_exist=True)
    if target.suffix.lower() != '.md':
        raise ValueError('Context record fence requires a Markdown artifact')
    findings = check_context_record(record, base, work_id, artifact_rel)
    errors = [msg for sev, msg in findings if sev == 'MUST_BLOCK']
    if errors:
        raise ValueError('Invalid context record: ' + '; '.join(errors))
    fence = '```devflow-context-json\n' + json.dumps(record, indent=2, ensure_ascii=False) + '\n```'
    raw = bounded_read(target, MAX_SOURCE_BYTES + 1)
    if len(raw) > MAX_SOURCE_BYTES:
        raise ValueError('Artifact exceeds bounded size limit: ' + artifact_rel)
    text = raw.decode('utf-8')
    if CONTEXT_BLOCK.search(text):
        updated = CONTEXT_BLOCK.sub(lambda _: fence, text, count=1)
    else:
        updated = text.rstrip('\n') + '\n\n' + fence + '\n'
    atomic_write(target, updated.encode('utf-8'))
    return {'status': 'UPDATED', 'path': artifact_rel, 'work_id': work_id}
