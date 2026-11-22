"""Read-only living specification delta validation and exact-line preview.

Project maintainers own the SRS; this tool never writes it or infers approval.
One inline delta per work item; no second specification store.
"""
import hashlib
import difflib
import json
import re
from pathlib import Path
from common import document_status, document_placeholders
from context_sources import read_source, safe_file

SRS = 'docs/requirements/software-requirements.md'
BLOCK = re.compile(r'^```devflow-requirement-delta-json[ \t]*\n(.*?)\n```[ \t]*$', re.M | re.S)
DIGEST = re.compile(r'sha256:[0-9a-f]{64}')
REQ = re.compile(r'REQ-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*')


def declaration_pattern(rid):
    return re.compile(r'^(?:[-*] +(?:\*\*)?' + re.escape(rid) + r'(?![A-Za-z0-9_-])|\|\s*' + re.escape(rid) + r'\s*\|)')


def parse_delta(text, work_id):
    blocks = BLOCK.findall(text)
    if not blocks:
        if re.search(r'^```devflow-requirement-delta-json\b', text, re.M):
            raise ValueError('Unclosed or malformed requirement delta fence')
        return None
    if len(blocks) != 1 or len(blocks[0].encode()) > 65536:
        raise ValueError('Expected one requirement delta of at most 64 KiB')
    data = json.loads(blocks[0])
    if not isinstance(data, dict) or not {'schema', 'work_id', 'base_digest', 'changes'}.issubset(data) or set(data) - {'schema', 'work_id', 'base_digest', 'changes', 'reconciliation'} or data['schema'] != 'devflow-requirement-delta-v1' or data['work_id'] != work_id:
        raise ValueError('Invalid delta identity or schema')
    if not isinstance(data['base_digest'], str) or not DIGEST.fullmatch(data['base_digest']):
        raise ValueError('Observed base SRS SHA-256 required')
    if 'reconciliation' in data:
        rec = data['reconciliation']
        if (not isinstance(rec, dict) or set(rec) != {'target_digest', 'review_refs'} or
                not isinstance(rec['target_digest'], str) or not DIGEST.fullmatch(rec['target_digest']) or
                not isinstance(rec['review_refs'], list) or not 1 <= len(rec['review_refs']) <= 16 or
                not all(isinstance(p, str) for p in rec['review_refs'])):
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
                    raise ValueError('Inapplicable line must be null')
            elif (not isinstance(value, str) or len(value) > 2048 or '\n' in value or '\r' in value or
                  not declaration_pattern(rid).match(value) or
                  set(REQ.findall(value)) != {rid} or document_placeholders(value)):
                raise ValueError('Use one exact requirement bullet or table row with the same ID and no placeholders')
        for value in (c['before'], c['after']):
            if value is not None and value.startswith('|') and (not value.endswith('|') or value.count('|') != 7):
                raise ValueError('Default SRS table requires six cells; use unescaped simple rows')
        if op == 'modify' and c['before'].startswith('|') != c['after'].startswith('|'):
            raise ValueError('Modification must preserve declaration format')
        if op == 'modify' and c['before'] == c['after']:
            raise ValueError('Modification must change the requirement')
    return data


def preview(project, work_id, text, expected_target=None):
    delta = parse_delta(text, work_id)
    if delta is None:
        return {'status': 'NOT_DECLARED', 'work_id': work_id, 'state_mutated': False}
    current, digest = read_source(project, SRS)
    result = {'schema': 'devflow-requirement-preview-v1', 'work_id': work_id, 'path': SRS,
              'observed_digest': digest, 'base_digest': delta['base_digest'], 'approval': 'NOT_EVALUATED',
              'verification': 'NOT_EVALUATED', 'state_mutated': False}
    rec = delta.get('reconciliation')
    if rec:
        for p in rec['review_refs']: safe_file(project, p)
        if expected_target is not None and expected_target != rec['target_digest']:
            raise ValueError('Conflicting reconciliation target digest')
        expected_target = rec['target_digest']
    if expected_target is not None and (not isinstance(expected_target, str) or not DIGEST.fullmatch(expected_target)):
        raise ValueError('Invalid expected target digest')
    for c in delta['changes']:
        for p in c['affected_refs']:
            safe_file(project, p)
    if document_status(current) in ('NOT_STARTED', 'STARTER') or document_placeholders(current):
        return dict(result, status='REVIEW_REQUIRED', reason='Current SRS is unfinished')
    # Keep existing line endings and bytes; do not rewrite prose or other records.
    if '\r' in current or not current.endswith('\n'):
        raise ValueError('Preview supports LF Markdown with a final newline only')
    lines = current.splitlines(keepends=True)
    # Only ordinary Markdown lines, not fenced examples or frontmatter.
    def visible_lines():
        fence = None
        front = bool(lines and lines[0] == '---\n')
        for i, line in enumerate(lines):
            if front:
                if i and line == '---\n': front = False
                continue
            marker = re.match(r'^\s*(`{3,}|~{3,})', line)
            if marker:
                token = marker.group(1)
                if fence is None: fence = token
                elif token[0] == fence[0] and len(token) >= len(fence): fence = None
                continue
            if fence is None: yield i, line
    if digest != delta['base_digest']:
        matches = expected_target == digest
        if matches:
            for c in delta['changes']:
                hits = [line.rstrip('\n') for _, line in visible_lines() if declaration_pattern(c['requirement_id']).match(line)]
                if hits != ([] if c['operation'] == 'remove' else [c['after']]):
                    matches = False
        return dict(result, status='MATCHES_PREVIEW_AS_CHECKED' if matches else 'STALE_BASE',
                    reason='Observed digest and declarations match supplied target; no approval inferred' if matches else 'SRS changed; reassess/rebase or inspect historical reconciliation')
    if rec:
        return dict(result, status='REVIEW_REQUIRED', reason='Recorded reconciliation but current SRS remains at base')
    for c in delta['changes']:
        rid, op = c['requirement_id'], c['operation']
        # Ambiguous declarations are rejected; incidental ID references do not count.
        pattern = declaration_pattern(rid)
        hits = [i for i, line in visible_lines() if pattern.match(line)]
        if op == 'add':
            if hits: raise ValueError('Requirement already exists: ' + rid)
            headings = [i for i, line in visible_lines() if line.rstrip() == '## Functional Requirements (required)']
            if len(headings) != 1: raise ValueError('Add requires one exact ## Functional Requirements (required) heading')
            start = headings[0]+1
            end = next((i for i, line in visible_lines() if i >= start and re.match(r'^#{1,2} ',line)), len(lines))
            tables = [i for i, line in visible_lines() if start <= i < end and line.startswith('| Requirement ID |')]
            if c['after'].startswith('|'):
                if len(tables) != 1 or tables[0]+1 >= end or not re.fullmatch(r'\|(?:[ :\-]+\|){6}\n', lines[tables[0]+1]):
                    raise ValueError('Add table row requires the default six-column SRS header and separator')
                pos = tables[0]+2
                while pos < end and lines[pos].startswith('|'): pos += 1
                lines.insert(pos, c['after']+'\n')
            else:
                if tables: raise ValueError('Do not mix bullet additions with default requirements table')
                lines.insert(start, c['after']+'\n')
        else:
            if len(hits) != 1 or lines[hits[0]] != c['before']+'\n':
                raise ValueError('Missing, ambiguous or changed requirement declaration: ' + rid)
            if op == 'modify': lines[hits[0]] = c['after']+'\n'
            else: del lines[hits[0]]
    revised = ''.join(lines)
    return dict(result, status='PREVIEW_ONLY', target_digest='sha256:'+hashlib.sha256(revised.encode()).hexdigest(),
                diff=''.join(difflib.unified_diff(current.splitlines(True), revised.splitlines(True), fromfile=SRS, tofile=SRS)),
                changed_ids=[c['requirement_id'] for c in delta['changes']],
                affected_refs=sorted({p for c in delta['changes'] for p in c['affected_refs']}),
                unknown_dependencies='REVIEW_REQUIRED')
