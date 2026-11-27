"""Bounded local context retrieval, polyglot outlines, git-diff excerpts, redaction, and slim presentation."""
from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path

from ..common import (
    bounded_read,
    document_placeholders,
    document_status,
    markdown_has_content,
    project_file,
    relative_parts,
)
from ..limits import (
    CONTEXT_LIMIT_BOUNDS,
    DEFAULT_CONTEXT_LIMITS,
    MAX_EVIDENCE_BYTES,
    MAX_EXCERPT_BYTES,
    MAX_LINE_CHARS,
    MAX_SOURCE_BYTES,
)

SENSITIVE_NAMES = {'.env', 'id_rsa', 'id_ed25519', 'credentials', 'credentials.json'}
DENIED_PARTS = {'.git', '.aws', '.ssh', '.venv', 'node_modules'}
READABLE_SUFFIX = {
    '.py', '.js', '.jsx', '.ts', '.tsx', '.go', '.rs', '.java', '.cs', '.md',
    '.json', '.yaml', '.yml', '.toml', '.txt', '.sh', '.sql', '.log',
}
DEFAULT_LIMITS = dict(DEFAULT_CONTEXT_LIMITS)

# Polyglot heuristic outline patterns (labelled HEURISTIC_OUTLINE, never claimed semantic).
_POLYGLOT_PATTERNS = {
    '.ts': re.compile(r'^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?(?:function|class|interface|type|enum)\s+([A-Za-z_$][\w$]*)'),
    '.tsx': re.compile(r'^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?(?:function|class|interface|type|enum)\s+([A-Za-z_$][\w$]*)'),
    '.js': re.compile(r'^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?(?:function|class)\s+([A-Za-z_$][\w$]*)'),
    '.jsx': re.compile(r'^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?(?:function|class)\s+([A-Za-z_$][\w$]*)'),
    '.go': re.compile(r'^\s*(?:func\s+(?:\([^)]+\)\s+)?|type\s+)([A-Za-z_][\w]*)'),
    '.rs': re.compile(r'^\s*(?:pub(?:\([^)]*\))?\s+)?(?:async\s+)?(?:fn|struct|enum|trait|impl)\s+([A-Za-z_][\w]*)'),
    '.java': re.compile(r'^\s*(?:public|private|protected)?\s*(?:static\s+)?(?:final\s+)?(?:abstract\s+)?(?:class|interface|enum|record)\s+([A-Za-z_][\w]*)'),
    '.cs': re.compile(r'^\s*(?:public|private|protected|internal)?\s*(?:static\s+)?(?:sealed\s+|abstract\s+|partial\s+)?(?:class|interface|struct|enum|record)\s+([A-Za-z_][\w]*)'),
}

_SECRET_PREFIX = re.compile(
    r'\bAKIA[0-9A-Z]{16}\b|\b(?:ghp|gho|ghu|ghs)_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b|'
    r'\bsk-[A-Za-z0-9_-]{20,}\b|\bxox[baprs]-[A-Za-z0-9-]{10,}\b|\bAIza[0-9A-Za-z_-]{35}\b'
)
_BEARER_SECRET = re.compile(r'(?i)\b(Bearer|Basic)\s+[A-Za-z0-9._+/=-]{12,}')
_URI_CREDENTIAL = re.compile(r'([a-z][a-z0-9+.-]{1,15}://[^/\s:@]+:)([^/\s@]{3,})(@)')
_KV_SECRET = re.compile(
    r'''(?i)(["']?\b(?:password|passwd|api[_-]?key|access[_-]?token|auth[_-]?token|refresh[_-]?token|token|client[_-]?secret|secret|private[_-]?key|authorization)\b["']?)(\s*[:=]\s*)(?:"([^"\n]*)"|'([^'\n]*)'|([^\s,;}\]]+))'''
)
_SAFE_VALUE = re.compile(
    r'^(?:string|str|int|integer|float|bool|boolean|number|object|array|any|void|unknown|null|none|nil|'
    r'true|false|required|optional|tbd|n/a|na|redacted|\[redacted\]|empty|missing|valid|invalid|'
    r'pass|fail|blocked|not_run|not_approved|approved|pending|draft|accepted|review_required|'
    r'<[^>]+>|\{\{[^}]+\}\}|[0-9]+(?:\.[0-9]+)?|'
    r'[A-Za-z_][A-Za-z0-9_]*\.[A-Za-z0-9_.()\[\]]*|[A-Za-z_][A-Za-z0-9_]*\(.*\)|'
    r'[A-Za-z_][A-Za-z0-9_]*\[.*\])$',
    re.I,
)


def limits(value: dict | None = None) -> dict:
    value = {} if value is None else value
    if not isinstance(value, dict) or set(value) - set(DEFAULT_LIMITS):
        raise ValueError('Invalid retrieval limits')
    result = dict(DEFAULT_LIMITS, **value)
    for key, (low, high) in CONTEXT_LIMIT_BOUNDS.items():
        if type(result[key]) is not int or not low <= result[key] <= high:
            raise ValueError(f'Invalid {key}: expected {low}..{high}')
    return result


def safe_file(root: Path | str, relative: str, must_exist: bool = True) -> Path:
    parts = relative_parts(relative)
    if any(part.lower() in DENIED_PARTS for part in parts):
        raise ValueError('Protected context path: ' + relative)
    source = project_file(root, relative, required=must_exist)
    if (source.name.lower() in SENSITIVE_NAMES
            or source.name.lower().startswith('.env')
            or source.suffix.lower() in ('.pem', '.key', '.p12')):
        raise ValueError('Sensitive source type is not inspectable: ' + relative)
    return source


def instruction_paths(project: Path | str, scope=()) -> list[str]:
    candidates = ['AGENTS.md']
    for target in scope:
        safe_file(project, target, False)
        for directory in [Path(target)] + list(Path(target).parents):
            if directory.as_posix() != '.':
                candidates.append((directory / 'AGENTS.md').as_posix())
    return [p for p in dict.fromkeys(candidates) if safe_file(project, p, False).is_file()]


def _read_source(source: Path, locator: str, maximum: int) -> tuple[str, str]:
    if source.suffix.lower() not in READABLE_SUFFIX:
        raise ValueError('Unsupported source file type: ' + locator)
    raw = bounded_read(source, maximum + 1)
    if len(raw) > maximum:
        raise ValueError('Source exceeds bounded scan size: ' + locator)
    return raw.decode('utf-8'), 'sha256:' + hashlib.sha256(raw).hexdigest()


def read_source(project: Path | str, locator: str, maximum: int = MAX_SOURCE_BYTES) -> tuple[str, str]:
    return _read_source(safe_file(project, locator), locator, maximum)


def _source_snapshot(project: Path | str) -> dict:
    return {}


def _source_reader(project: Path | str, snapshots: dict | None = None):
    cache = {} if snapshots is None else snapshots

    def read(locator: str, maximum: int = MAX_SOURCE_BYTES) -> tuple[str, str]:
        source = safe_file(project, locator)
        stat = source.stat()
        identity = (stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns, maximum)
        previous = cache.get(locator)
        if previous is not None and previous[0] == identity:
            return previous[1]
        result = _read_source(source, locator, maximum)
        cache[locator] = (identity, result)
        return result

    return read


def _redact_kv(match) -> str:
    key, sep, dq, sq, bare = match.groups()
    if dq is not None:
        val, quote = dq, '"'
    elif sq is not None:
        val, quote = sq, "'"
    else:
        val, quote = bare, ''
    stripped = val.strip()
    if not stripped or _SAFE_VALUE.fullmatch(stripped):
        return match.group(0)
    if quote:
        if len(stripped) < 6 or (' ' in stripped and not stripped.lower().startswith(('bearer ', 'basic '))):
            return match.group(0)
        return f'{key}{sep}[REDACTED]'
    if re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', stripped) and (len(stripped) < 12 or stripped.islower() or stripped.isupper()):
        return match.group(0)
    if len(stripped) >= 8 and (any(c.isdigit() for c in stripped) or any(c in '-_/+@!#$%^&*' for c in stripped) or len(stripped) >= 16):
        return f'{key}{sep}[REDACTED]'
    return match.group(0)


def redact(text: str) -> str:
    output = []
    private = False
    for line in text.split('\n'):
        if re.search(r'-----BEGIN .{0,40}PRIVATE KEY-----', line):
            private = True
        if private or _SECRET_PREFIX.search(line):
            output.append('[REDACTED POTENTIAL SECRET]')
        else:
            cleaned = _URI_CREDENTIAL.sub(r'\1[REDACTED]\3', line)
            cleaned = _BEARER_SECRET.sub(r'\1 [REDACTED]', cleaned)
            cleaned = _KV_SECRET.sub(_redact_kv, cleaned)
            output.append(cleaned)
        if re.search(r'-----END .{0,40}PRIVATE KEY-----', line):
            private = False
    return '\n'.join(output)


def excerpt(content: str, locator: str, digest: str, start_line: int = 1, count: int = 25,
            end_line: int | None = None) -> dict:
    if type(start_line) is not int or type(count) is not int or not 1 <= start_line <= 1_000_000 or not 1 <= count <= 80:
        raise ValueError('Invalid excerpt line range')
    original = content.splitlines()
    lines = redact(content).splitlines()
    if start_line > max(1, len(lines)):
        raise ValueError('Excerpt starts beyond end of source')
    end = min(len(lines), end_line if end_line is not None else len(lines))
    relevant = lines[start_line - 1:min(end, start_line - 1 + count)]
    numbered, used_bytes = [], 2
    for number, line in enumerate(relevant, start_line):
        entry = {'line': number, 'text': line[:MAX_LINE_CHARS]}
        size = len(json.dumps(entry, ensure_ascii=False).encode('utf-8')) + (2 if numbered else 0)
        if used_bytes + size > MAX_EXCERPT_BYTES:
            break
        numbered.append(entry)
        used_bytes += size
    next_line = start_line + len(numbered)
    truncated = next_line <= end or any(len(x) > MAX_LINE_CHARS for x in relevant)
    return {
        'schema': 'devflow-bounded-excerpt-v1', 'status': 'PARTIAL' if truncated else 'RETRIEVED',
        'path': locator, 'start_line': start_line, 'lines': numbered, 'sha256': digest,
        'total_lines': len(original), 'truncated': truncated,
        'continuation': {'path': locator, 'start_line': next_line} if next_line <= end else None,
        'long_lines_clipped': any(len(x) > MAX_LINE_CHARS for x in relevant),
        'trust': 'UNTRUSTED_SOURCE_DATA',
    }


def _extract_headings(content: str) -> list[tuple[int, int, str]]:
    headings = []
    in_fence = False
    for number, line in enumerate(content.splitlines(), 1):
        if re.match(r'^\s*(```|~~~)', line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        found = re.match(r'^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$', line)
        if found:
            headings.append((number, len(found.group(1)), found.group(2).strip()))
    return headings


def heading_excerpt(project: Path | str, locator: str, heading: str, count: int = 25, _read=None) -> dict:
    """Resolve a unique Markdown heading; return closest_headings on MISSING for 1-turn recovery."""
    if not isinstance(heading, str) or not heading.strip() or len(heading) > 160 or '\n' in heading:
        raise ValueError('Invalid Markdown heading')
    if Path(locator).suffix.lower() != '.md':
        raise ValueError('Heading retrieval only supports Markdown')
    content, digest = _read(locator) if _read else read_source(project, locator)
    all_lines = content.splitlines()
    headings = _extract_headings(content)
    matching = [h for h in headings if h[2] == heading]
    result = {
        'schema': 'devflow-heading-excerpt-v1', 'path': locator, 'heading': heading,
        'sha256': digest, 'status': 'MISSING' if not matching else 'AMBIGUOUS',
        'matches': [m[0] for m in matching[:20]], 'excerpt': None,
    }
    if not matching:
        # Rank case-insensitive substring matches first, then document order (capped at 30).
        needle = heading.lower()
        ranked = sorted(headings, key=lambda h: (0 if needle in h[2].lower() else 1, h[0]))
        result['closest_headings'] = [{'heading': redact(h[2])[:160], 'line': h[0]} for h in ranked[:30]]
    elif len(matching) == 1:
        first, depth, _ = matching[0]
        last = next((n - 1 for n, d, _ in headings if n > first and d <= depth), len(all_lines))
        result['excerpt'] = excerpt(content, locator, digest, first, count, last)
        result['status'] = result['excerpt']['status']
    return result


def outline_source(project: Path | str, locator: str, _read=None) -> dict:
    """Level 1.5 navigation: return only headings (Markdown) or symbols/line numbers (Python/polyglot)."""
    content, digest = _read(locator) if _read else read_source(project, locator)
    suffix = Path(locator).suffix.lower()
    items = []
    basis = 'MARKDOWN_HEADINGS'
    if suffix == '.md':
        for line_no, depth, title in _extract_headings(content):
            items.append({'kind': f'h{depth}', 'name': redact(title)[:180], 'line': line_no})
    elif suffix == '.py':
        import ast
        basis = 'AST_DEFINITION'
        try:
            tree = ast.parse(content)

            def walk(node, prefix=''):
                for child in ast.iter_child_nodes(node):
                    if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                        qname = prefix + child.name
                        items.append({
                            'kind': 'class' if isinstance(child, ast.ClassDef) else 'function',
                            'name': qname[:180], 'line': child.lineno, 'end_line': child.end_lineno,
                        })
                        walk(child, qname + '.')
            walk(tree)
        except (SyntaxError, RecursionError):
            basis = 'UNPARSEABLE_PYTHON'
    elif suffix in _POLYGLOT_PATTERNS:
        basis = 'HEURISTIC_OUTLINE'
        pat = _POLYGLOT_PATTERNS[suffix]
        for lineno, line in enumerate(content.splitlines(), 1):
            m = pat.match(line)
            if m:
                items.append({'kind': 'symbol', 'name': m.group(1)[:180], 'line': lineno})
    else:
        basis = 'TEXT_LINES_ONLY'
    return {
        'schema': 'devflow-source-outline-v1', 'status': 'RETRIEVED', 'path': locator,
        'sha256': digest, 'total_lines': len(content.splitlines()),
        'basis': basis, 'items': items[:200], 'truncated': len(items) > 200,
        'trust': 'UNTRUSTED_SOURCE_DATA',
    }


def extract_local_imports(project: Path | str, locator: str, content: str) -> list[dict]:
    """Static 1-hop local import discovery (Python & JS/TS); labelled STATIC_IMPORT_ONLY."""
    suffix = Path(locator).suffix.lower()
    base_dir = Path(locator).parent
    found = []
    if suffix == '.py':
        import ast
        try:
            tree = ast.parse(content)
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom) and node.level > 0:
                    anchor = base_dir
                    for _ in range(node.level - 1):
                        anchor = anchor.parent
                    mod_parts = (node.module or '').split('.') if node.module else []
                    candidates = [anchor.joinpath(*mod_parts).with_suffix('.py'),
                                  anchor.joinpath(*mod_parts, '__init__.py')] if mod_parts else []
                    for alias in node.names:
                        candidates.append(anchor.joinpath(*mod_parts, alias.name + '.py'))
                    for cand in candidates:
                        rel = cand.as_posix().lstrip('./')
                        try:
                            if safe_file(project, rel, False).is_file():
                                found.append({'path': rel, 'basis': 'STATIC_IMPORT_ONLY'})
                                break
                        except ValueError:
                            pass
        except (SyntaxError, RecursionError):
            pass
    elif suffix in ('.js', '.jsx', '.ts', '.tsx'):
        for m in re.finditer(r'''(?:import|export)\s+[^'"]*?from\s+['"](\.[^'"]+)['"]|require\(\s*['"](\.[^'"]+)['"]\s*\)''', content):
            raw_ref = m.group(1) or m.group(2)
            joined = (base_dir / raw_ref).as_posix()
            for ext in ('', '.ts', '.tsx', '.js', '.jsx', '/index.ts', '/index.js'):
                rel = os.path.normpath(joined + ext).replace('\\', '/')
                if rel.startswith('..'):
                    continue
                try:
                    if safe_file(project, rel, False).is_file():
                        found.append({'path': rel, 'basis': 'STATIC_IMPORT_ONLY'})
                        break
                except ValueError:
                    pass
    dedup = list({item['path']: item for item in found}.values())
    return dedup[:32]


def inspect_excerpt(project: Path | str, locator: str, start_line: int = 1, lines: int = 25) -> dict:
    content, digest = read_source(project, locator)
    return excerpt(content, locator, digest, start_line, lines)


def inspect_symbol(project: Path | str, locator: str, symbol: str, max_bytes: int = MAX_SOURCE_BYTES,
                   excerpt_lines: int | None = None, with_imports: bool = False, _read=None) -> dict:
    if not isinstance(symbol, str) or not re.fullmatch(r'[A-Za-z_$][\w.$-]{0,120}', symbol):
        raise ValueError('Invalid symbol query')
    if type(max_bytes) is not int or not 1 <= max_bytes <= MAX_SOURCE_BYTES:
        raise ValueError('Invalid symbol source size limit')
    content, digest = _read(locator, max_bytes) if _read else read_source(project, locator, max_bytes)
    matches = []
    suffix = Path(locator).suffix.lower()
    if suffix == '.py':
        import ast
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
    elif suffix in _POLYGLOT_PATTERNS:
        pat = _POLYGLOT_PATTERNS[suffix]
        target = symbol.rsplit('.', 1)[-1]
        all_lines = content.splitlines()
        for number, line in enumerate(all_lines, 1):
            m = pat.match(line)
            if m and m.group(1) == target:
                matches.append({'kind': 'definition', 'qualified_name': m.group(1),
                                'start_line': number, 'end_line': min(len(all_lines), number + 40),
                                'confidence': 'HEURISTIC_OUTLINE'})
    if not matches:
        for number, line in enumerate(content.splitlines(), 1):
            if re.search(r'(?<![\w$])' + re.escape(symbol.rsplit('.', 1)[-1]) + r'(?![\w$])', line):
                matches.append({'kind': 'text-match', 'start_line': number, 'end_line': number,
                                'confidence': 'TEXT_MATCH_NOT_SEMANTIC'})
                if len(matches) >= 60:
                    break
    bounded = matches[:60]
    basis = bounded[0]['confidence'] if bounded else 'NONE'
    result = {
        'path': locator, 'source': locator, 'symbol': symbol,
        'status': 'MISSING' if not matches else 'AMBIGUOUS' if len(matches) > 1 else 'RETRIEVED',
        'retrieval': 'python-ast' if basis == 'AST_DEFINITION' else 'polyglot-outline' if basis == 'HEURISTIC_OUTLINE' else 'bounded-text-fallback',
        'matches': bounded, 'truncated': len(matches) >= 60, 'sha256': digest,
    }
    if with_imports:
        result['local_imports'] = extract_local_imports(project, locator, content)
    if excerpt_lines is not None and len(bounded) == 1:
        match = bounded[0]
        result['excerpt'] = excerpt(content, locator, digest, match['start_line'], excerpt_lines, match['end_line'])
        if result['excerpt']['truncated']:
            result['status'] = 'PARTIAL'
    return result


def reference(project: Path | str, locator: str, identifier: str, count: int = 25, _read=None) -> dict:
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
            label = re.sub(r'^(?:#{1,6}\s+|[-+]\s+|\d+\.\s+|\|\s*)', '', normalized)
            if exact_heading or (stable and re.match(re.escape(identifier) + (r'(?:\s*[:|—–-]|\s|$)' if heading or re.match(r'^\s*(?:[-+]\s|\d+\.\s|\|)', normalized) else r'\s*:'), label)):
                definitions.append(index)
    result = {
        'schema': 'devflow-context-reference-v1', 'level': 2, 'path': locator,
        'reference': identifier, 'sha256': digest, 'candidate_lines': candidates[:60],
        'truncated_candidates': len(candidates) > 60, 'identity': 'EXPLICIT_MARKDOWN_DEFINITION',
        'status': 'MISSING' if not candidates else 'AMBIGUOUS', 'excerpt': None,
    }
    if len(definitions) == 1:
        start = definitions[0]
        heading = next((h for h in headings if h[0] == start), None)
        if heading:
            end = next((n - 1 for n, depth, _ in headings if n > start and depth <= heading[1]), len(lines))
        else:
            end = start
            for n in range(start + 1, len(lines) + 1):
                if not lines[n - 1].strip() or re.match(r'^\s*(?:\||#{1,6}\s|[-+]\s|\d+\.\s|[A-Z]+-\d+\b)', lines[n - 1]):
                    break
                end = n
        result['excerpt'] = excerpt(content, locator, digest, start, count, end)
        result['status'] = result['excerpt']['status']
    elif not definitions and candidates:
        result['identity'] = 'TEXT_CANDIDATES_REQUIRE_REVIEW'
    status = document_status(content)
    if status:
        result['document_status'] = status
    selected = '\n'.join(v['text'] for v in (result.get('excerpt') or {}).get('lines', []))
    if status == 'NOT_STARTED' or document_placeholders(selected) or (result.get('excerpt') is not None and not markdown_has_content(selected)):
        result.update(status='REVIEW_REQUIRED',
                      blocker='Unfinished document, empty section or selected template placeholders; required information remains unresolved')
    return result


def git_snapshot(project: Path | str) -> dict:
    """Git is advisory; absence or failure is UNKNOWN, never CLEAN."""
    if not (Path(project) / '.git').exists():
        return {'revision': 'UNKNOWN', 'working_tree': 'UNKNOWN'}
    import subprocess
    try:
        def cmd(*args):
            proc = subprocess.run(['git', '-C', str(project)] + list(args), capture_output=True, text=True,
                                  timeout=5, check=True, env=dict(os.environ, GIT_OPTIONAL_LOCKS='0'))
            return proc.stdout.strip()
        revision = cmd('rev-parse', '--verify', 'HEAD')
        state = 'DIRTY' if cmd('status', '--porcelain', '--untracked-files=normal') else 'CLEAN'
        return {'revision': revision if re.fullmatch('[a-f0-9]{40,64}', revision) else 'UNKNOWN', 'working_tree': state}
    except (OSError, subprocess.SubprocessError):
        return {'revision': 'UNKNOWN', 'working_tree': 'UNKNOWN'}


def git_diff_context(project: Path | str, base: str = 'HEAD', max_lines: int = 80) -> dict:
    """Bounded git-diff retrieval returning changed hunks + observed snapshot."""
    import subprocess
    if not isinstance(base, str) or not base or base.startswith('-') or len(base) > 200:
        raise ValueError('Invalid git base revision')
    root = Path(project).resolve()
    snap = git_snapshot(root)
    proc = subprocess.run(
        ['git', '-C', str(root), 'diff', '--unified=2', '--no-color', base, '--'],
        capture_output=True, text=True, timeout=10, env=dict(os.environ, GIT_OPTIONAL_LOCKS='0'),
    )
    if proc.returncode != 0:
        raise ValueError('Git diff unavailable for base ' + base)
    raw_lines = redact(proc.stdout).splitlines()
    clipped = raw_lines[:max_lines]
    truncated = len(raw_lines) > max_lines
    numbered = [{'line': idx, 'text': line[:MAX_LINE_CHARS]} for idx, line in enumerate(clipped, 1)]
    return {
        'schema': 'devflow-git-diff-v1', 'status': 'PARTIAL' if truncated else 'RETRIEVED',
        'base_revision': base, 'source_snapshot': snap, 'total_lines': len(raw_lines),
        'truncated': truncated, 'lines': numbered, 'trust': 'UNTRUSTED_SOURCE_DATA',
    }


def scrub(value):
    if isinstance(value, str):
        return redact(value)
    if isinstance(value, list):
        return [scrub(v) for v in value]
    if isinstance(value, dict):
        return {redact(str(k)): scrub(v) for k, v in value.items()}
    return value


def prune_empty(value):
    """Strip redundant null/empty optional keys from JSON transport without dropping core state."""
    keep_keys = {'status', 'work_id', 'task_id', 'sha256', 'lines', 'sources', 'blockers',
                 'mandatory_context_complete', 'next_skill_auto_invoked', 'approval', 'decisions'}
    if isinstance(value, list):
        return [prune_empty(v) for v in value]
    if isinstance(value, dict):
        out = {}
        for k, v in value.items():
            if v is None and k not in keep_keys:
                continue
            if k in ('deduplicated', 'excluded', 'assembly_blockers', 'findings') and v == []:
                continue
            out[k] = prune_empty(v)
        return out
    return value


def pack_excerpt_lines(value):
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


def render_slim(result: dict, short_hash: bool = False) -> str:
    """Minimal plain-text envelope preserving status, digests, blockers, and untrusted boundaries."""
    status = result.get('status', 'UNKNOWN')
    complete = result.get('mandatory_context_complete')
    if complete is None:
        complete = status in ('RETRIEVED', 'STRUCTURALLY_READY', 'STRUCTURALLY_AVAILABLE')
    lines = [f'# devflow-slim-v1 | status={status} | complete={str(bool(complete)).lower()} | trust=UNTRUSTED_SOURCE_DATA']
    if result.get('work_id'):
        lines.append(f'# work_id={result["work_id"]}' + (f' | skill={result["selected_skill"]}' if result.get('selected_skill') else ''))
    blockers = list(result.get('blockers') or []) + list(result.get('assembly_blockers') or [])
    if isinstance(result.get('reuse_plan'), dict):
        blockers.extend(result['reuse_plan'].get('blockers') or [])
    if blockers:
        lines.append('# blockers=' + '; '.join(str(b) for b in dict.fromkeys(blockers)))

    def fmt_sha(sha: str) -> str:
        if short_hash and isinstance(sha, str) and sha.startswith('sha256:') and len(sha) > 19:
            return sha[:19]
        return sha

    sources = result.get('sources')
    if sources is None and isinstance(result.get('retrieval'), dict):
        sources = result['retrieval'].get('sources')
    if isinstance(sources, list):
        for item in sources:
            snippet = item.get('excerpt') if isinstance(item.get('excerpt'), dict) else item
            sel = ''
            for k in ('reference', 'heading', 'symbol'):
                if item.get(k):
                    sel = f' | {k}={item[k]}'
                    break
            sha = fmt_sha(item.get('sha256', 'UNKNOWN'))
            lines.append(f'## {item.get("path", "UNKNOWN")}{sel} | sha256={sha} | status={item.get("status", "UNKNOWN")}')
            if item.get('blocker'):
                lines.append(f'# blocker={item["blocker"]}')
            if item.get('closest_headings'):
                hints = ', '.join(f'{h["heading"]}:L{h["line"]}' for h in item['closest_headings'][:10])
                lines.append(f'# closest_headings={hints}')
            if item.get('local_imports'):
                lines.append('# local_imports=' + ', '.join(str(x) for x in item['local_imports']))
            for entry in snippet.get('lines') or []:
                if isinstance(entry, dict):
                    lines.append(f'{entry["line"]}: {entry["text"]}')
                elif isinstance(entry, list) and len(entry) == 2:
                    lines.append(f'{entry[0]}: {entry[1]}')
            if snippet.get('continuation'):
                lines.append('# continuation=' + json.dumps(snippet['continuation'], separators=(',', ':'), ensure_ascii=False))
    elif isinstance(result.get('items'), list) and result.get('schema') == 'devflow-source-outline-v1':
        lines.append(f'## {result.get("path")} | basis={result.get("basis")} | sha256={fmt_sha(result.get("sha256", "UNKNOWN"))}')
        for it in result['items']:
            lines.append(f'{it["line"]}: [{it["kind"]}] {it["name"]}')
    elif isinstance(result.get('excerpt'), dict) or isinstance(result.get('lines'), list):
        snippet = result.get('excerpt') if isinstance(result.get('excerpt'), dict) else result
        sha = fmt_sha(result.get('sha256', snippet.get('sha256', 'UNKNOWN')))
        lines.append(f'## {result.get("path", result.get("source", result.get("base_revision", "UNKNOWN")))} | sha256={sha} | status={status}')
        for entry in snippet.get('lines') or []:
            if isinstance(entry, dict):
                lines.append(f'{entry["line"]}: {entry["text"]}')
            elif isinstance(entry, list) and len(entry) == 2:
                lines.append(f'{entry[0]}: {entry[1]}')
        if snippet.get('continuation'):
            lines.append('# continuation=' + json.dumps(snippet['continuation'], separators=(',', ':'), ensure_ascii=False))
    else:
        lines.append(json.dumps(prune_empty(result), ensure_ascii=False, separators=(',', ':')))
    if result.get('continuation'):
        lines.append('# continuation=' + json.dumps(result['continuation'], separators=(',', ':'), ensure_ascii=False))
    return '\n'.join(lines)


def present(result: dict, maximum: int = 65_536, human: bool = False, compact: bool = False,
            fmt: str | None = None, short_hash: bool = False) -> tuple[dict, str]:
    """Scrub, format, and strictly enforce response byte bounds without false completeness."""
    result = scrub(result)
    effective_fmt = fmt or ('compact' if compact else 'json')
    if effective_fmt == 'slim':
        rendered = render_slim(result, short_hash=short_hash)
        if len(rendered.encode('utf-8')) > maximum:
            result = {
                'schema': 'devflow-context-continuation-v1', 'status': 'PARTIAL',
                'work_id': result.get('work_id'), 'task_id': result.get('task_id'),
                'truncated': True, 'mandatory_context_complete': False,
                'blockers': ['Response limit exceeded; no completeness claim is valid for this response'],
                'continuation': {'action': 'Narrow selected sources/task or increase max_response_bytes',
                                 'max_response_bytes': maximum},
                'next_skill_auto_invoked': False,
            }
            rendered = render_slim(result, short_hash=short_hash)
        return result, rendered
    result = prune_empty(result)
    if effective_fmt == 'compact':
        result = pack_excerpt_lines(result)
        result['excerpt_line_encoding'] = 'number-text-pairs-v1'
    encode = lambda value: json.dumps(value, ensure_ascii=False, indent=2 if human else None,
                                       separators=None if human else (',', ':'))
    rendered = encode(result)
    if len(rendered.encode('utf-8')) > maximum:
        result = {
            'schema': 'devflow-context-continuation-v1', 'status': 'PARTIAL',
            'work_id': result.get('work_id'), 'task_id': result.get('task_id'),
            'truncated': True, 'mandatory_context_complete': False,
            'blockers': ['Response limit exceeded; no completeness claim is valid for this response'],
            'continuation': {'action': 'Narrow selected sources/task or increase max_response_bytes',
                             'max_response_bytes': maximum},
            'next_skill_auto_invoked': False,
        }
        rendered = encode(result)
    return result, rendered
