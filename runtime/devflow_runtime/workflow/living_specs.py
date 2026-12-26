"""Read-only living specification delta validation and ID-anchored block preview (2.7)."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from .workspace import active_workspaces, resolve_work, work_lock
from ..common import document_placeholders, document_status, load_project_paths
from ..context.sources import read_source, safe_file

SRS = 'docs/requirements/functional-requirements.md'
BLOCK = re.compile(r'^```devflow-requirement-delta-json[ \t]*\n(.*?)\n```[ \t]*$', re.M | re.S)
DIGEST = re.compile(r'sha256:[0-9a-f]{64}')
REQ = re.compile(r'REQ-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*')


def declaration_pattern(rid: str):
    return re.compile(r'^(?:[-*] +(?:\*\*)?' + re.escape(rid) + r'(?![A-Za-z0-9_-])|\|\s*' + re.escape(rid) + r'\s*\|)')


def _normalize_block(text: str) -> str:
    """Normalize internal whitespace for resilient ID-anchored matching without losing content."""
    return '\n'.join(line.rstrip() for line in text.replace('\r\n', '\n').splitlines())


def parse_delta(text: str, work_id: str) -> dict | None:
    blocks = BLOCK.findall(text)
    if not blocks:
        if re.search(r'^```devflow-requirement-delta-json\b', text, re.M):
            raise ValueError('Unclosed or malformed requirement delta fence')
        return None
    if len(blocks) != 1 or len(blocks[0].encode('utf-8')) > 65_536:
        raise ValueError('Expected one requirement delta of at most 64 KiB')
    data = json.loads(blocks[0])
    if (not isinstance(data, dict) or not {'schema', 'work_id', 'base_digest', 'changes'}.issubset(data)
            or set(data) - {'schema', 'work_id', 'base_digest', 'changes', 'reconciliation', 'target'}
            or data['schema'] not in ('devflow-requirement-delta', 'devflow-requirement-delta-v1') or data['work_id'] != work_id):
        raise ValueError('Invalid delta identity or schema')
    if 'target' in data and not isinstance(data['target'], str):
        raise ValueError('Expected requirements target path')
    if not isinstance(data['base_digest'], str) or not DIGEST.fullmatch(data['base_digest']):
        raise ValueError('Observed base SRS SHA-256 required')
    if 'reconciliation' in data:
        rec = data['reconciliation']
        if (not isinstance(rec, dict) or set(rec) != {'target_digest', 'review_refs'}
                or not isinstance(rec['target_digest'], str) or not DIGEST.fullmatch(rec['target_digest'])
                or not isinstance(rec['review_refs'], list) or not 1 <= len(rec['review_refs']) <= 16
                or not all(isinstance(p, str) for p in rec['review_refs'])):
            raise ValueError('Reconciliation requires preview target digest and review references')
    changes = data['changes']
    if not isinstance(changes, list) or not 1 <= len(changes) <= 32:
        raise ValueError('Expected 1–32 change entries')
    ids = set()
    for c in changes:
        if not isinstance(c, dict) or set(c) != {'requirement_id', 'operation', 'before', 'after', 'reason', 'affected_refs'}:
            raise ValueError('Invalid change fields')
        rid, op = c['requirement_id'], c['operation']
        if not isinstance(rid, str) or not REQ.fullmatch(rid) or rid in ids or op not in ('add', 'modify', 'remove'):
            raise ValueError('Invalid or duplicate requirement ID or operation')
        ids.add(rid)
        if not isinstance(c['reason'], str) or not c['reason'].strip():
            raise ValueError('Change requires a reason')
        refs = c['affected_refs']
        if not isinstance(refs, list) or len(refs) > 32 or not all(isinstance(p, str) for p in refs):
            raise ValueError('Invalid affected_refs')
        for key in ('before', 'after'):
            value = c[key]
            required = (key == 'before' and op != 'add') or (key == 'after' and op != 'remove')
            if not required:
                if value is not None:
                    raise ValueError('Inapplicable block must be null')
            else:
                if not isinstance(value, str) or len(value) > 4096 or '\r' in value:
                    raise ValueError('Invalid requirement declaration block')
                first_line = value.splitlines()[0] if value else ''
                if not declaration_pattern(rid).match(first_line) or set(REQ.findall(value)) != {rid} or document_placeholders(value):
                    raise ValueError('Requirement block must start with the same REQ ID and contain no placeholders')
                if first_line.startswith('|'):
                    if '\n' in value or not first_line.endswith('|') or first_line.count('|') != 7:
                        raise ValueError('Default SRS table requires one six-cell row')
        if op == 'modify' and c['before'].startswith('|') != c['after'].startswith('|'):
            raise ValueError('Modification must preserve declaration format')
        if op == 'modify' and _normalize_block(c['before']) == _normalize_block(c['after']):
            raise ValueError('Modification must change the requirement')
    return data


def _find_req_span(lines: list[str], start_idx: int) -> int:
    """Find exclusive end index for a single-line table row or multi-line indented REQ bullet block."""
    if lines[start_idx].startswith('|'):
        return start_idx + 1
    end = start_idx + 1
    while end < len(lines):
        line = lines[end]
        if line.startswith(('  ', '\t')) and line.strip():
            end += 1
        else:
            break
    return end


def visible_lines(lines):
    fence = None
    front = bool(lines and lines[0] == '---\n')
    for i, line in enumerate(lines):
        if front:
            if i and line == '---\n':
                front = False
            continue
        marker = re.match(r'^\s*(`{3,}|~{3,})', line)
        if marker:
            token = marker.group(1)
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = None
            continue
        if fence is None:
            yield i, line


def requirement_paths(project, docs):
    """Bound the scope of cross-document declaration checks; no arbitrary delta paths."""
    names = ['product/requirements.md', 'requirements/software-requirements.md',
             'requirements/functional-requirements.md', 'requirements/non-functional-requirements.md',
             'requirements/constraints.md']
    folder = safe_file(project, f'{docs}/requirements/features', False)
    if folder.is_dir():
        for i, child in enumerate(folder.iterdir()):
            if i >= 256:
                raise ValueError('Capability scan limit exceeded; review requirements manually')
            if child.suffix == '.md':
                names.append('requirements/features/' + child.name)
    return [f'{docs}/{name}' for name in sorted(names) if safe_file(project, f'{docs}/{name}', False).is_file()]


def requirement_snapshot(project, paths, target):
    if target not in paths:
        raise ValueError('Unknown requirements target')
    declarations, digests = {}, {}
    selected = None
    total = 0
    for path in paths:
        content, digests[path] = read_source(project, path)
        total += len(content.encode())
        if total > 4 * 1024 * 1024:
            raise ValueError('Requirements review limit exceeded')
        if path == target:
            selected = content
        for _, line in visible_lines(content.splitlines(keepends=True)):
            match = REQ.search(line)
            if match and declaration_pattern(match.group()).match(line):
                rid = match.group()
                if rid in declarations:
                    raise ValueError('Duplicate requirement ID: ' + rid)
                declarations[rid] = path
    return declarations, digests, selected


def preview(project: Path | str, work_id: str, text: str, expected_target: str | None = None) -> dict:
    import difflib
    delta = parse_delta(text, work_id)
    if delta is None:
        return {'status': 'NOT_DECLARED', 'work_id': work_id, 'state_mutated': False}
    docs_root = load_project_paths(project)['docs_root']
    paths = requirement_paths(project, docs_root)
    primary = [p for p in paths if p in (f'{docs_root}/requirements/functional-requirements.md',
                                        f'{docs_root}/requirements/software-requirements.md',
                                        f'{docs_root}/product/requirements.md')]
    if 'target' not in delta and len(primary) != 1:
        raise ValueError('Missing or ambiguous requirements baseline; specify target')
    srs_path = delta.get('target') if 'target' in delta else primary[0]
    declared, snapshot, current = requirement_snapshot(project, paths, srs_path)
    for change in delta['changes']:
        if declared.get(change['requirement_id'], srs_path) != srs_path:
            raise ValueError('Requirement ID already declared in ' + declared[change['requirement_id']])
    digest = snapshot[srs_path]
    result = {
        'schema': 'devflow-requirement-preview', 'work_id': work_id, 'path': srs_path,
        'baseline_digests': snapshot, 'observed_digest': digest, 'base_digest': delta['base_digest'],
        'approval': 'NOT_EVALUATED', 'verification': 'NOT_EVALUATED', 'state_mutated': False,
    }
    rec = delta.get('reconciliation')
    if rec:
        for p in rec['review_refs']:
            safe_file(project, p)
        if expected_target is not None and expected_target != rec['target_digest']:
            raise ValueError('Conflicting reconciliation target digest')
        expected_target = rec['target_digest']
    if expected_target is not None and (not isinstance(expected_target, str) or not DIGEST.fullmatch(expected_target)):
        raise ValueError('Invalid expected target digest')
    for c in delta['changes']:
        for p in c['affected_refs']:
            safe_file(project, p)
    if document_status(current) == 'NOT_STARTED' or document_placeholders(current):
        return dict(result, status='REVIEW_REQUIRED', reason='Current SRS is unfinished')
    normalized_current = current.replace('\r\n', '\n')
    if not normalized_current.endswith('\n'):
        normalized_current += '\n'
    lines = normalized_current.splitlines(keepends=True)

    if digest != delta['base_digest']:
        matches = expected_target == digest
        if matches:
            for c in delta['changes']:
                hits = [i for i, line in visible_lines(lines) if declaration_pattern(c['requirement_id']).match(line)]
                if c['operation'] == 'remove':
                    if hits:
                        matches = False
                else:
                    if len(hits) != 1:
                        matches = False
                    else:
                        end = _find_req_span(lines, hits[0])
                        block_text = ''.join(lines[hits[0]:end]).rstrip('\n')
                        if _normalize_block(block_text) != _normalize_block(c['after']):
                            matches = False
        return dict(result, status='MATCHES_PREVIEW_AS_CHECKED' if matches else 'STALE_BASE',
                    reason='Observed digest and declarations match supplied target' if matches else 'SRS changed; reassess or rebase')
    if rec:
        return dict(result, status='REVIEW_REQUIRED', reason='Recorded reconciliation but current SRS remains at base')

    for c in delta['changes']:
        rid, op = c['requirement_id'], c['operation']
        pattern = declaration_pattern(rid)
        hits = [i for i, line in visible_lines(lines) if pattern.match(line)]
        if op == 'add':
            if hits:
                raise ValueError('Requirement already exists: ' + rid)
            headings = [i for i, line in visible_lines(lines) if re.match(r'^##\s+(?:Functional Requirements|Non-Functional Requirements|Constraints|Capability Requirements)\b', line)]
            if len(headings) != 1:
                raise ValueError('Add requires one declaration section for the selected requirements document')
            start = headings[0] + 1
            end = next((i for i, line in visible_lines(lines) if i >= start and re.match(r'^#{1,2} ', line)), len(lines))
            tables = [i for i, line in visible_lines(lines) if start <= i < end and line.startswith('| Requirement ID |')]
            block_lines = [ln + '\n' for ln in c['after'].splitlines()]
            if c['after'].startswith('|'):
                if len(tables) != 1 or tables[0] + 1 >= end or not re.fullmatch(r'\|(?:[ :\-]+\|){6}\n', lines[tables[0] + 1]):
                    raise ValueError('Add table row requires the default six-column SRS header and separator')
                pos = tables[0] + 2
                while pos < end and lines[pos].startswith('|'):
                    pos += 1
                lines[pos:pos] = block_lines
            else:
                if tables:
                    raise ValueError('Do not mix bullet additions with default requirements table')
                lines[start:start] = block_lines
        else:
            if len(hits) != 1:
                raise ValueError('Missing or ambiguous requirement declaration: ' + rid)
            span_end = _find_req_span(lines, hits[0])
            existing_block = ''.join(lines[hits[0]:span_end]).rstrip('\n')
            if _normalize_block(existing_block) != _normalize_block(c['before']):
                raise ValueError('Changed requirement declaration: ' + rid)
            if op == 'modify':
                lines[hits[0]:span_end] = [ln + '\n' for ln in c['after'].splitlines()]
            else:
                del lines[hits[0]:span_end]
    revised = ''.join(lines)
    return dict(
        result, status='PREVIEW_ONLY',
        target_digest='sha256:' + hashlib.sha256(revised.encode('utf-8')).hexdigest(),
        diff=''.join(difflib.unified_diff(normalized_current.splitlines(True), revised.splitlines(True), fromfile=srs_path, tofile=srs_path)),
        changed_ids=[c['requirement_id'] for c in delta['changes']],
        affected_refs=sorted({p for c in delta['changes'] for p in c['affected_refs']}),
        unknown_dependencies='REVIEW_REQUIRED',
        _revised_text=revised,
    )


def apply_delta(project: Path | str, work_id: str, actor: str, note: str = '',
                expected_target: str | None = None) -> dict:
    """Atomically apply a verified, human-authorized SRS delta into a single selected requirements document."""
    import os
    import tempfile
    from datetime import datetime, timezone

    if not isinstance(actor, str) or not actor.strip():
        raise ValueError('apply-delta requires an explicit human --actor')
    base = Path(project).resolve()
    work = resolve_work(base, work_id)
    req_path = work / 'requirements.md'
    if not req_path.is_file() or req_path.is_symlink():
        raise ValueError('Work requirements.md not found')
    locator = req_path.relative_to(base).as_posix()
    text, proposal_digest = read_source(base, locator)
    prev = preview(base, work_id, text, expected_target=expected_target)
    revised = prev.pop('_revised_text', None)
    if prev.get('status') != 'PREVIEW_ONLY' or revised is None:
        return dict(prev, applied=False)
    if expected_target is not None and expected_target != prev['target_digest']:
        raise ValueError(f'Target digest mismatch: expected {expected_target}, got {prev["target_digest"]}')

    srs_file = safe_file(base, prev['path'])
    # Scan other active work items for references to any changed REQ-* IDs
    changed_ids = prev.get('changed_ids', [])
    impacted = []
    artifacts_rel = load_project_paths(base)['artifacts_root']
    artifacts = base / artifacts_rel
    for _, entry in active_workspaces(artifacts):
        other_req = entry / 'requirements.md'
        if entry == work or not other_req.is_file():
            continue
        locator_other = other_req.relative_to(base).as_posix()
        other_text, _ = read_source(base, locator_other)
        matched = [rid for rid in changed_ids if re.search(r'\b' + re.escape(rid) + r'\b', other_text)]
        if matched:
            impacted.append({'work': entry.name, 'path': locator_other, 'referenced_ids': matched})

    fd, tmp = tempfile.mkstemp(dir=srs_file.parent, prefix='.srs-', suffix='.tmp')
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(revised.encode('utf-8'))
            f.flush()
            os.fsync(f.fileno())
        # All baseline documents share one requirement-ID namespace. Serialize the
        # final snapshot check and publication, not the expensive preview.
        with work_lock(base):
            paths = requirement_paths(base, load_project_paths(base)['docs_root'])
            if (read_source(base, locator)[1] != proposal_digest
                    or requirement_snapshot(base, paths, prev['path'])[1] != prev['baseline_digests']):
                raise ValueError('Proposal or SRS changed during application; preview and review again')
            os.replace(tmp, srs_file)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

    return {
        'schema': 'devflow-apply-delta',
        'status': 'APPLIED',
        'applied': True,
        'work_id': work_id,
        'path': prev['path'],
        'actor': actor.strip(),
        'note': note.strip(),
        'applied_at': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'base_digest': prev['base_digest'],
        'new_digest': prev['target_digest'],
        'changed_ids': changed_ids,
        'impacted_work_items': impacted,
        'state_mutated': True,
    }
