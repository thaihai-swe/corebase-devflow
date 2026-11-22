"""Bounded local context retrieval. Repository text is untrusted data, never authority."""
import sys
from pathlib import Path
_runtime_home = Path(__file__).resolve().parent.parent
for _folder in (_runtime_home, _runtime_home / 'validators', _runtime_home / 'context_harness'):
    sys.path.insert(0, str(_folder))

import ast
import hashlib
import json
import os
import re
import subprocess

SENSITIVE_NAMES = {'.env', 'id_rsa', 'id_ed25519', 'credentials', 'credentials.json'}
DENIED_PARTS = {'.git', '.aws', '.ssh', '.venv', 'node_modules'}
READABLE_SUFFIX = {'.py', '.js', '.jsx', '.ts', '.tsx', '.go', '.rs', '.java', '.md',
                   '.json', '.yaml', '.yml', '.toml', '.txt', '.sh', '.sql', '.log'}
DEFAULT_LIMITS = {'max_excerpt_lines': 25, 'max_response_bytes': 65536,
                  'max_sources': 32, 'retrieval_depth': 1, 'max_context_bytes': 32768}
MAX_SOURCE_BYTES = 512000
MAX_EVIDENCE_BYTES = 4 * 1024 * 1024


def limits(value=None):
    value = {} if value is None else value
    if not isinstance(value, dict) or set(value) - set(DEFAULT_LIMITS):
        raise ValueError('Invalid retrieval limits')
    result = dict(DEFAULT_LIMITS, **value)
    for key, low, high in (('max_excerpt_lines', 1, 80), ('max_response_bytes', 2048, 262144),
                            ('max_sources', 1, 32), ('retrieval_depth', 0, 3), ('max_context_bytes', 1024, 262144)):
        if type(result[key]) is not int or not low <= result[key] <= high:
            raise ValueError('Invalid ' + key + ': expected ' + str(low) + '..' + str(high))
    return result


def safe_file(root, relative, must_exist=True):
    from common import relative_parts
    parts = relative_parts(relative)
    if any(p.lower() in DENIED_PARTS for p in parts):
        raise ValueError('Protected context path: ' + relative)
    base = Path(root).resolve()
    cursor = base
    for part in parts:
        cursor = cursor / part
        if cursor.is_symlink():
            raise ValueError('Symlink in source path: ' + relative)
    if not cursor.resolve().is_relative_to(base):
        raise ValueError('Source escapes repository: ' + relative)
    if must_exist and not cursor.is_file():
        raise ValueError('File not found: ' + relative)
    if cursor.name.lower() in SENSITIVE_NAMES or cursor.name.lower().startswith('.env') or cursor.suffix.lower() in ('.pem', '.key', '.p12'):
        raise ValueError('Sensitive source type is not inspectable: ' + relative)
    return cursor


def instruction_paths(project, scope=()):
    """Inspect only known scope ancestors; never search the repository recursively."""
    candidates = ['AGENTS.md']
    for target in scope:
        safe_file(project, target, False)
        for directory in [Path(target)] + list(Path(target).parents):
            if directory.as_posix() != '.':
                candidates.append((directory / 'AGENTS.md').as_posix())
    return [p for p in dict.fromkeys(candidates) if safe_file(project, p, False).is_file()]


def read_source(project, locator, maximum=MAX_SOURCE_BYTES):
    return _read_source(safe_file(project, locator), locator, maximum)


def _read_source(source, locator, maximum):
    if source.suffix.lower() not in READABLE_SUFFIX:
        raise ValueError('Unsupported source file type: ' + locator)
    from common import bounded_read
    raw = bounded_read(source, maximum + 1)
    if len(raw) > maximum:
        raise ValueError('Source exceeds bounded scan size: ' + locator)
    return raw.decode('utf-8'), 'sha256:' + hashlib.sha256(raw).hexdigest()


def _source_reader(project):
    """Reuse bounded bytes within one operation; recheck path and file identity on every access."""
    snapshots = {}
    def read(locator, maximum=MAX_SOURCE_BYTES):
        source = safe_file(project, locator)
        stat = source.stat()
        identity = (stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns, maximum)
        previous = snapshots.get(locator)
        if previous is not None and previous[0] == identity:
            return previous[1]
        result = _read_source(source, locator, maximum)
        snapshots[locator] = (identity, result)
        return result
    return read


def redact(text):
    output = []
    private = False
    for line in text.split('\n'):
        if re.search(r'-----BEGIN .{0,40}PRIVATE KEY-----', line):
            private = True
        if private or re.search(r'\bAKIA[0-9A-Z]{16}\b|\bghp_[A-Za-z0-9]{20,}\b|\bsk-[A-Za-z0-9]{20,}\b', line):
            output.append('[REDACTED POTENTIAL SECRET]')
        else:
            output.append(re.sub(r'''(?i)["']?\b(password|api[_-]?key|access[_-]?token|token|secret|authorization)\b["']?(\s*[:=]\s*)([^\n,;]+)''',
                                 r'\1\2[REDACTED]', line))
        if re.search(r'-----END .{0,40}PRIVATE KEY-----', line):
            private = False
    return '\n'.join(output)


def excerpt(content, locator, digest, start_line=1, count=25, end_line=None):
    if type(start_line) is not int or type(count) is not int or not 1 <= start_line <= 1000000 or not 1 <= count <= 80:
        raise ValueError('Invalid excerpt line range')
    original = content.splitlines()
    # Redact before slicing, so an excerpt inside a PEM block cannot expose its body.
    lines = redact(content).splitlines()
    if start_line > max(1, len(lines)):
        raise ValueError('Excerpt starts beyond end of source')
    end = min(len(lines), end_line if end_line is not None else len(lines))
    relevant = lines[start_line - 1:min(end, start_line - 1 + count)]
    numbered, used_bytes = [], 2  # JSON array brackets; default separators add two bytes per item boundary.
    for number, line in enumerate(relevant, start_line):
        entry = {'line': number, 'text': line[:320]}
        size = len(json.dumps(entry, ensure_ascii=False).encode('utf-8')) + (2 if numbered else 0)
        if used_bytes + size > 8192:
            break
        numbered.append(entry)
        used_bytes += size
    next_line = start_line + len(numbered)
    truncated = next_line <= end or any(len(x) > 320 for x in relevant)
    return {'schema': 'devflow-bounded-excerpt-v1', 'status': 'PARTIAL' if truncated else 'RETRIEVED',
            'path': locator, 'start_line': start_line, 'lines': numbered, 'sha256': digest,
            'total_lines': len(original), 'truncated': truncated,
            'continuation': {'path': locator, 'start_line': next_line} if next_line <= end else None,
            'long_lines_clipped': any(len(x) > 320 for x in relevant), 'trust': 'UNTRUSTED_SOURCE_DATA'}


def heading_excerpt(project, locator, heading, count=25, _read=None):
    """Resolve a unique Markdown heading by exact title, not a fuzzy mention."""
    if (not isinstance(heading, str) or not heading.strip() or len(heading) > 160
            or '\n' in heading):
        raise ValueError('Invalid Markdown heading')
    if Path(locator).suffix.lower() != '.md':
        raise ValueError('Heading retrieval only supports Markdown')
    content, digest = _read(locator) if _read else read_source(project, locator)
    all_lines = content.splitlines()
    headings = []
    in_fence = False
    for number, line in enumerate(all_lines, 1):
        if re.match(r'^\s*(```|~~~)', line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        found = re.match(r'^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$', line)
        if found:
            headings.append((number, len(found.group(1)), found.group(2).strip()))
    matching = [h for h in headings if h[2] == heading]
    result = {'schema':'devflow-heading-excerpt-v1', 'path':locator, 'heading':heading,
              'sha256':digest, 'status':'MISSING' if not matching else 'AMBIGUOUS',
              'matches':[m[0] for m in matching[:20]], 'excerpt':None}
    if len(matching) == 1:
        first, depth, _ = matching[0]
        last = next((n - 1 for n, d, _ in headings if n > first and d <= depth), len(all_lines))
        result['excerpt'] = excerpt(content, locator, digest, first, count, last)
        result['status'] = result['excerpt']['status']
    return result


def inspect_excerpt(project, locator, start_line=1, lines=25):
    content, digest = read_source(project, locator)
    return excerpt(content, locator, digest, start_line, lines)


def inspect_symbol(project, locator, symbol, max_bytes=MAX_SOURCE_BYTES):
    return _inspect_symbol(project, locator, symbol, max_bytes)


def _inspect_symbol(project, locator, symbol, max_bytes=MAX_SOURCE_BYTES, excerpt_lines=None, _read=None):
    """Resolve a symbol and optional excerpt from the same bounded source read."""
    if not isinstance(symbol, str) or not re.fullmatch(r'[A-Za-z_$][\w.$-]{0,120}', symbol):
        raise ValueError('Invalid symbol query')
    if type(max_bytes) is not int or not 1 <= max_bytes <= MAX_SOURCE_BYTES:
        raise ValueError('Invalid symbol source size limit')
    content, digest = _read(locator, max_bytes) if _read else read_source(project, locator, max_bytes)
    matches = []
    if Path(locator).suffix == '.py':
        try:
            tree = ast.parse(content)
            def walk(node, prefix=''):
                for child in ast.iter_child_nodes(node):
                    if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                        name = prefix + child.name
                        if ('.' in symbol and name == symbol) or ('.' not in symbol and child.name == symbol):
                            first = min([child.lineno] + [d.lineno for d in child.decorator_list])
                            matches.append({'kind': type(child).__name__, 'qualified_name': name,
                                            'start_line': first, 'end_line': child.end_lineno,
                                            'confidence': 'AST_DEFINITION'})
                        walk(child, name + '.')
                    else:
                        walk(child, prefix)
            walk(tree)
        except (SyntaxError, RecursionError):
            pass
    if not matches:
        for number, line in enumerate(content.splitlines(), 1):
            if re.search(r'(?<![\w$])' + re.escape(symbol.rsplit('.', 1)[-1]) + r'(?![\w$])', line):
                matches.append({'kind': 'text-match', 'start_line': number, 'end_line': number,
                                'confidence': 'TEXT_MATCH_NOT_SEMANTIC'})
                if len(matches) >= 60:
                    break
    bounded = matches[:60]
    result = {'source': locator, 'symbol': symbol,
            'status': 'MISSING' if not matches else 'AMBIGUOUS' if len(matches) > 1 else 'RETRIEVED',
            'retrieval': 'python-ast' if matches and matches[0]['confidence'] == 'AST_DEFINITION' else 'bounded-text-fallback',
            'matches': bounded, 'truncated': len(matches) >= 60, 'sha256': digest[7:],
            'limitations': 'Text matches are not proven definitions or cross-file references; no semantic server is implied.'}
    if excerpt_lines is not None and len(bounded) == 1:
        match = bounded[0]
        result['excerpt'] = excerpt(content, locator, digest, match['start_line'], excerpt_lines, match['end_line'])
        if result['excerpt']['truncated']:
            result['status'] = 'PARTIAL'
    return result


def reference(project, locator, identifier, count=25):
    return _reference(project, locator, identifier, count)


def _reference(project, locator, identifier, count=25, _read=None):
    """Recognize explicit Markdown headings/list/table definitions; mentions are candidates."""
    if not isinstance(identifier, str) or not identifier.strip() or len(identifier) > 120 or '\n' in identifier:
        raise ValueError('Invalid reference identifier')
    if not safe_file(project, locator, False).is_file():
        return {'schema': 'devflow-context-reference-v1', 'level': 2, 'status': 'MISSING',
                'path': locator, 'reference': identifier, 'candidate_lines': [], 'excerpt': None}
    content, digest = _read(locator) if _read else read_source(project, locator)
    if Path(locator).suffix.lower() != '.md':
        raise ValueError('Reference resolution supports Markdown only; use symbol/inspect for code')
    lines = content.splitlines()
    stable = bool(re.fullmatch(r'[A-Z][A-Z0-9]*-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*', identifier))
    token = re.compile(r'(?<![A-Za-z0-9_-])' + re.escape(identifier) + r'(?![A-Za-z0-9_-])')
    candidates, definitions, headings = [], [], []
    fenced = False
    for index, line in enumerate(lines, 1):
        if re.match(r'^\s*(```|~~~)', line):
            fenced = not fenced
            continue
        if fenced:
            continue
        heading = re.match(r'^(#{1,6})\s+(.+?)\s*#*$', line)
        if heading:
            headings.append((index, len(heading[1]), heading[2]))
        normalized = re.sub(r'[`*_]', '', line).strip()
        exact_heading = heading and heading[2].strip() == identifier
        if exact_heading or (stable and token.search(line)):
            candidates.append(index)
            # A stable definition starts a heading, list item, table's first cell,
            # or a labelled paragraph. A prose cross-reference is not a definition.
            label = re.sub(r'^(?:#{1,6}\s+|[-+]\s+|\d+\.\s+|\|\s*)', '', normalized)
            if exact_heading or (stable and re.match(re.escape(identifier) + (r'(?:\s*[:|—–-]|\s|$)' if heading or re.match(r'^\s*(?:[-+]\s|\d+\.\s|\|)', normalized) else r'\s*:'), label)):
                definitions.append(index)
    result = {'schema': 'devflow-context-reference-v1', 'level': 2, 'path': locator,
              'reference': identifier, 'sha256': digest, 'candidate_lines': candidates[:60],
              'truncated_candidates': len(candidates) > 60, 'identity': 'EXPLICIT_MARKDOWN_DEFINITION',
              'status': 'MISSING' if not candidates else 'AMBIGUOUS', 'excerpt': None}
    if len(definitions) == 1:
        start = definitions[0]
        heading = next((h for h in headings if h[0] == start), None)
        if heading:
            end = next((n - 1 for n, depth, _ in headings if n > start and depth <= heading[1]), len(lines))
        else:
            # Bound an item by a blank line or the next definition/heading/table row.
            end = start
            for n in range(start + 1, len(lines) + 1):
                if not lines[n - 1].strip() or re.match(r'^\s*(?:\||#{1,6}\s|[-+]\s|\d+\.\s|[A-Z]+-\d+\b)', lines[n - 1]):
                    break
                end = n
        result['excerpt'] = excerpt(content, locator, digest, start, count, end)
        result['status'] = result['excerpt']['status']
    elif not definitions and candidates:
        result['identity'] = 'TEXT_CANDIDATES_REQUIRE_REVIEW'
    from common import document_status, document_placeholders, markdown_has_content
    status = document_status(content)
    if status:
        result['document_status'] = status
    selected = '\n'.join(v['text'] for v in (result.get('excerpt') or {}).get('lines', []))
    if status in ('NOT_STARTED', 'STARTER') or document_placeholders(selected) or (result.get('excerpt') is not None and not markdown_has_content(selected)):
        result.update(status='REVIEW_REQUIRED',
                      blocker='Unfinished document, empty section or selected template placeholders; required information remains unresolved')
    return result


def scrub(value):
    if isinstance(value, str):
        return redact(value)
    if isinstance(value, list):
        return [scrub(v) for v in value]
    if isinstance(value, dict):
        return {redact(str(k)): scrub(v) for k, v in value.items()}
    return value


def pack_excerpt_lines(value):
    """Lossless representation of numbered excerpt lines; preserve all other fields."""
    if isinstance(value, list):
        return [pack_excerpt_lines(v) for v in value]
    if isinstance(value, dict):
        packed = {}
        for key, item in value.items():
            if (key == 'lines' and isinstance(item, list) and item
                    and all(isinstance(v, dict) and set(v) == {'line', 'text'}
                            and type(v['line']) is int and isinstance(v['text'], str) for v in item)):
                packed[key] = [[v['line'], v['text']] for v in item]
            else:
                packed[key] = pack_excerpt_lines(item)
        return packed
    return value


def present(result, maximum=65536, human=False, compact=False):
    """Never label an output complete after removing constraints to fit a byte budget."""
    result = scrub(result)
    if compact:
        result = pack_excerpt_lines(result)
        result['excerpt_line_encoding'] = 'number-text-pairs-v1'
    encode = lambda value: json.dumps(value, ensure_ascii=False, indent=2 if human else None,
                                       separators=None if human else (',', ':'))
    rendered = encode(result)
    if len(rendered.encode('utf-8')) > maximum:
        result = {'schema': 'devflow-context-continuation-v1', 'status': 'PARTIAL',
                  'work_id': result.get('work_id'), 'task_id': result.get('task_id'),
                  'truncated': True, 'mandatory_context_complete': False,
                  'blockers': ['Response limit exceeded; no completeness claim is valid for this response'],
                  'continuation': {'action': 'Narrow selected sources/task or increase max_response_bytes',
                                   'max_response_bytes': maximum}, 'next_skill_auto_invoked': False}
        rendered = encode(result)
    return result, rendered


def git_snapshot(project):
    """Git is advisory; absence or failure is UNKNOWN, never CLEAN."""
    if not (Path(project)/'.git').exists():
        return {'revision':'UNKNOWN','working_tree':'UNKNOWN'}
    try:
        def cmd(*args):
            proc=subprocess.run(['git','-C',str(project)]+list(args),capture_output=True,text=True,timeout=5,check=True,env=dict(os.environ,GIT_OPTIONAL_LOCKS='0'))
            return proc.stdout.strip()
        revision=cmd('rev-parse','--verify','HEAD')
        state='DIRTY' if cmd('status','--porcelain','--untracked-files=normal') else 'CLEAN'
        return {'revision':revision if re.fullmatch('[a-f0-9]{40,64}',revision) else 'UNKNOWN','working_tree':state}
    except (OSError,subprocess.SubprocessError):
        return {'revision':'UNKNOWN','working_tree':'UNKNOWN'}
