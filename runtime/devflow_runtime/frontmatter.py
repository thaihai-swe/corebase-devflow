"""Parse and serialize the supported YAML frontmatter subset without third-party dependencies."""
from __future__ import annotations

import re

_KEY_RE = re.compile(r'^([A-Za-z0-9_-]+):(?:\s+(.*)|\s*)$')
_QUOTE_FIRST = frozenset('-?:,[]{}#&*!|>\'"%@`')


def _strip_comment(raw: str) -> str:
    in_s = in_d = esc = False
    for i, ch in enumerate(raw):
        if esc:
            esc = False
        elif ch == '\\' and in_d:
            esc = True
        elif ch == "'" and not in_d:
            in_s = not in_s
        elif ch == '"' and not in_s:
            in_d = not in_d
        elif ch == '#' and not in_s and not in_d and (i == 0 or raw[i - 1].isspace()):
            return raw[:i].rstrip()
    return raw.rstrip()


def _split_inline(inner: str) -> list[str]:
    items, buf = [], []
    in_s = in_d = esc = False
    depth = 0
    for ch in inner:
        if esc:
            buf.append(ch)
            esc = False
        elif ch == '\\' and in_d:
            buf.append(ch)
            esc = True
        elif ch == "'" and not in_d:
            in_s = not in_s
            buf.append(ch)
        elif ch == '"' and not in_s:
            in_d = not in_d
            buf.append(ch)
        elif not in_s and not in_d and ch in '[{':
            depth += 1
            buf.append(ch)
        elif not in_s and not in_d and ch in ']}':
            depth = max(0, depth - 1)
            buf.append(ch)
        elif ch == ',' and not in_s and not in_d and depth == 0:
            items.append(''.join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    if tail := ''.join(buf).strip():
        items.append(tail)
    return items


def _parse_inline(raw: str):
    text = _strip_comment(raw.strip())
    if not text:
        return ''
    if text[0] == '[' and text[-1] == ']':
        inner = text[1:-1].strip()
        return [_parse_inline(x) for x in _split_inline(inner)] if inner else []
    if text[0] == '{' and text[-1] == '}':
        inner = text[1:-1].strip()
        if not inner:
            return {}
        out = {}
        for item in _split_inline(inner):
            m = _KEY_RE.match(item)
            if not m:
                raise ValueError(f'Invalid inline YAML mapping entry: {item}')
            out[m.group(1)] = _parse_inline(m.group(2) or '')
        return out
    if len(text) >= 2 and text[0] == '"' and text[-1] == '"':
        return text[1:-1].replace('\\"', '"').replace('\\\\', '\\').replace('\\n', '\n')
    if len(text) >= 2 and text[0] == "'" and text[-1] == "'":
        return text[1:-1].replace("''", "'")
    return text


def split_frontmatter(content: str) -> tuple[str | None, str, str | None]:
    """Split leading YAML frontmatter from Markdown body. Returns (yaml_text, body, error)."""
    norm = content.replace('\r\n', '\n')
    if not norm.startswith('---\n') and norm != '---':
        return None, content, None
    lines = norm.split('\n')
    for i in range(1, len(lines)):
        if lines[i].strip() in ('---', '...'):
            body = '\n'.join(lines[i + 1:])
            if content.endswith('\n') and not body.endswith('\n') and i + 1 < len(lines):
                body += '\n'
            return '\n'.join(lines[1:i]), body, None
    return None, content, 'Unclosed YAML frontmatter block'


def _parse_block(lines: list[tuple[int, str, int]], idx: int, indent: int):
    """Recursively parse a YAML mapping or sequence block starting at (idx, indent)."""
    if lines[idx][1].startswith('- ') or lines[idx][1] == '-':
        seq = []
        while idx < len(lines) and lines[idx][0] >= indent:
            cur_ind, cur_txt, cur_ln = lines[idx]
            if cur_ind != indent or not (cur_txt.startswith('- ') or cur_txt == '-'):
                raise ValueError(f'Line {cur_ln}: invalid YAML sequence item')
            rest = cur_txt[1:].strip()
            idx += 1
            if not rest:
                if idx < len(lines) and lines[idx][0] > indent:
                    val, idx = _parse_block(lines, idx, lines[idx][0])
                    seq.append(val)
                else:
                    seq.append('')
                continue
            sm = _KEY_RE.match(rest) if not rest.startswith(('{', '[', '"', "'")) else None
            if sm:
                item = {sm.group(1): _parse_inline(sm.group(2) or '')}
                if idx < len(lines) and lines[idx][0] > indent:
                    extra, idx = _parse_block(lines, idx, lines[idx][0])
                    if not isinstance(extra, dict):
                        raise ValueError(f'Line {cur_ln}: expected mapping fields under sequence item')
                    item.update(extra)
                seq.append(item)
            else:
                seq.append(_parse_inline(rest))
        return seq, idx

    mapping: dict = {}
    while idx < len(lines) and lines[idx][0] >= indent:
        cur_ind, cur_txt, cur_ln = lines[idx]
        if cur_ind != indent:
            raise ValueError(f'Line {cur_ln}: inconsistent YAML indentation')
        m = _KEY_RE.match(cur_txt)
        if not m:
            raise ValueError(f'Line {cur_ln}: expected YAML key: value pair')
        key, val_str = m.group(1), m.group(2)
        if key in mapping:
            raise ValueError(f'Line {cur_ln}: duplicate YAML key "{key}"')
        idx += 1
        if val_str is not None and val_str.strip() != '':
            mapping[key] = _parse_inline(val_str)
        elif idx < len(lines) and lines[idx][0] > indent:
            mapping[key], idx = _parse_block(lines, idx, lines[idx][0])
        else:
            mapping[key] = ''
    return mapping, idx


def parse_yaml_frontmatter(content: str) -> tuple[dict | None, str, str | None]:
    """Parse YAML 1.2 subset frontmatter (scalars, inline/block lists, nested mappings)."""
    fm_text, body, err = split_frontmatter(content)
    if err or fm_text is None:
        return None, body, err
    lines: list[tuple[int, str, int]] = []
    for lineno, raw in enumerate(fm_text.split('\n'), start=2):
        leading = raw[: len(raw) - len(raw.lstrip(' \t'))]
        if '\t' in leading:
            return None, body, f'Line {lineno}: tabs are not valid YAML indentation'
        stripped = _strip_comment(raw).rstrip()
        if stripped.strip():
            lines.append((len(stripped) - len(stripped.lstrip(' ')), stripped.lstrip(' '), lineno))
    if not lines:
        return {}, body, None
    if lines[0][0] != 0:
        return None, body, f'Line {lines[0][2]}: unexpected indentation at top level'
    try:
        parsed, end = _parse_block(lines, 0, 0)
        if not isinstance(parsed, dict) or end != len(lines):
            return None, body, 'Top-level frontmatter must be a YAML mapping'
        return parsed, body, None
    except ValueError as exc:
        return None, body, str(exc)


def _fmt_scalar(val: object) -> str:
    if isinstance(val, bool):
        return 'true' if val else 'false'
    if isinstance(val, (int, float)):
        return str(val)
    text = '' if val is None else str(val)
    if not text:
        return '""'
    if text != text.strip() or text[0] in _QUOTE_FIRST or ': ' in text or ' #' in text or '\n' in text:
        return '"' + text.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n') + '"'
    return text


def _dump_lines(value: object, pad: int = 0) -> list[str]:
    prefix = ' ' * pad
    out: list[str] = []
    if isinstance(value, dict):
        for k, v in value.items():
            if isinstance(v, dict):
                out.append(f'{prefix}{k}: {{}}' if not v else f'{prefix}{k}:')
                if v:
                    out.extend(_dump_lines(v, pad + 2))
            elif isinstance(v, list):
                if not v:
                    out.append(f'{prefix}{k}: []')
                elif all(not isinstance(x, (dict, list)) for x in v) and len(v) <= 6 and sum(len(str(x)) for x in v) <= 60:
                    out.append(f'{prefix}{k}: [' + ', '.join(_fmt_scalar(x) for x in v) + ']')
                else:
                    out.append(f'{prefix}{k}:')
                    out.extend(_dump_lines(v, pad + 2))
            else:
                out.append(f'{prefix}{k}: {_fmt_scalar(v)}')
    elif isinstance(value, list):
        for item in value:
            if isinstance(item, dict):
                entries = list(item.items())
                if not entries:
                    out.append(f'{prefix}- {{}}')
                else:
                    out.append(f'{prefix}- {entries[0][0]}: {_fmt_scalar(entries[0][1])}')
                    for ek, ev in entries[1:]:
                        out.append(f'{prefix}  {ek}: {_fmt_scalar(ev)}')
            else:
                out.append(f'{prefix}- {_fmt_scalar(item)}')
    return out


def dump_yaml_frontmatter(data: dict) -> str:
    return '\n'.join(_dump_lines(data))


def update_yaml_frontmatter(content: str, updates: dict) -> str:
    """Update or insert keys inside leading YAML frontmatter, preserving nested blocks and unknown keys."""
    meta, body, err = parse_yaml_frontmatter(content)
    if err or meta is None:
        sep = '\n' if content.startswith('\n') else '\n\n'
        return f'---\n{dump_yaml_frontmatter(dict(updates))}\n---{sep}{content}'
    pending = {k.lower(): (k, v) for k, v in updates.items()}
    merged: dict = {}
    for k, v in meta.items():
        if k.lower() in pending:
            nk, nv = pending.pop(k.lower())
            merged[nk] = nv
        else:
            merged[k] = v
    for nk, nv in pending.values():
        merged[nk] = nv
    return f'---\n{dump_yaml_frontmatter(merged)}\n---\n{body}'
