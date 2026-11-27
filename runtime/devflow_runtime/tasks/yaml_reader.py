"""Pure-stdlib YAML reader for closed schema-v2 task files.

Supports mappings, sequences, quoted/unquoted scalars, comments, inline [] / {},
and multiline block scalars (| / >). Explicitly rejects anchors (&), aliases (*),
custom tags (!), tabs for indentation, and duplicate mapping keys.
"""
from __future__ import annotations

import json
import re

_ANCHOR_OR_ALIAS = re.compile(r'^[&*][A-Za-z0-9_-]+')
_CUSTOM_TAG = re.compile(r'^![^\s]*')


def _strip_inline_comment(text: str) -> str:
    in_single = False
    in_double = False
    escaped = False
    for idx, ch in enumerate(text):
        if escaped:
            escaped = False
            continue
        if in_double and ch == '\\':
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == '#' and not in_single and not in_double:
            if idx == 0 or text[idx - 1].isspace():
                return text[:idx].rstrip()
    return text.rstrip()


def _parse_scalar(raw: str):
    val = _strip_inline_comment(raw).strip()
    if not val:
        return None
    if _ANCHOR_OR_ALIAS.match(val) or _CUSTOM_TAG.match(val):
        raise ValueError('YAML aliases, anchors and custom tags are not supported')
    if val in ('null', 'Null', 'NULL', '~'):
        return None
    if val in ('true', 'True', 'TRUE'):
        return True
    if val in ('false', 'False', 'FALSE'):
        return False
    if val == '[]':
        return []
    if val == '{}':
        return {}
    if val.startswith('[') and val.endswith(']'):
        return _parse_flow_list(val)
    if val.startswith('{') and val.endswith('}'):
        return _parse_flow_dict(val)
    if val.startswith('"') and val.endswith('"') and len(val) >= 2:
        try:
            return json.loads(val)
        except ValueError as exc:
            raise ValueError('Invalid double-quoted YAML string: ' + str(exc)) from exc
    if val.startswith("'") and val.endswith("'") and len(val) >= 2:
        return val[1:-1].replace("''", "'")
    if re.fullmatch(r'-?(?:0|[1-9][0-9]*)', val):
        return int(val)
    return val


def _split_flow(inner: str) -> list[str]:
    items, buf = [], []
    in_s = in_d = False
    esc = False
    depth = 0
    for ch in inner:
        if esc:
            buf.append(ch)
            esc = False
            continue
        if in_d and ch == '\\':
            buf.append(ch)
            esc = True
            continue
        if ch == "'" and not in_d:
            in_s = not in_s
            buf.append(ch)
        elif ch == '"' and not in_s:
            in_d = not in_d
            buf.append(ch)
        elif not in_s and not in_d:
            if ch in '[{':
                depth += 1
                buf.append(ch)
            elif ch in ']}':
                depth -= 1
                buf.append(ch)
            elif ch == ',' and depth == 0:
                items.append(''.join(buf).strip())
                buf = []
            else:
                buf.append(ch)
        else:
            buf.append(ch)
    tail = ''.join(buf).strip()
    if tail:
        items.append(tail)
    return items


def _parse_flow_list(val: str) -> list:
    inner = val[1:-1].strip()
    if not inner:
        return []
    return [_parse_scalar(part) for part in _split_flow(inner)]


def _parse_flow_dict(val: str) -> dict:
    inner = val[1:-1].strip()
    if not inner:
        return {}
    out = {}
    for part in _split_flow(inner):
        key_raw, sep, val_raw = _split_key_value(part)
        if not sep:
            raise ValueError('Invalid inline YAML mapping entry: ' + part)
        key = _unquote_key(key_raw)
        if key in out:
            raise ValueError('Duplicate YAML key: ' + str(key))
        out[key] = _parse_scalar(val_raw)
    return out


def _unquote_key(raw: str) -> str:
    k = raw.strip()
    if _ANCHOR_OR_ALIAS.match(k) or _CUSTOM_TAG.match(k):
        raise ValueError('YAML aliases, anchors and custom tags are not supported')
    if k.startswith('"') and k.endswith('"') and len(k) >= 2:
        return json.loads(k)
    if k.startswith("'") and k.endswith("'") and len(k) >= 2:
        return k[1:-1].replace("''", "'")
    return k


def _split_key_value(line: str) -> tuple[str, bool, str]:
    in_s = in_d = False
    esc = False
    for idx, ch in enumerate(line):
        if esc:
            esc = False
            continue
        if in_d and ch == '\\':
            esc = True
            continue
        if ch == "'" and not in_d:
            in_s = not in_s
        elif ch == '"' and not in_s:
            in_d = not in_d
        elif ch == ':' and not in_s and not in_d:
            if idx + 1 == len(line) or line[idx + 1].isspace():
                return line[:idx], True, line[idx + 1:].strip()
    return line, False, ''


def _prepare_lines(text: str) -> list[tuple[int, str]]:
    prepared = []
    for lineno, raw in enumerate(text.splitlines(), 1):
        if raw.startswith('\t') or '\t' in raw[:len(raw) - len(raw.lstrip(' \t'))]:
            raise ValueError(f'Line {lineno}: tab indentation is not supported in YAML')
        stripped = raw.strip()
        if not stripped or stripped.startswith('#') or stripped in ('---', '...'):
            continue
        indent = len(raw) - len(raw.lstrip(' '))
        prepared.append((indent, raw[indent:]))
    return prepared


def load_yaml_subset(raw: bytes | str):
    """Parse a closed schema-v2 YAML document using Python's standard library only."""
    text = raw.decode('utf-8') if isinstance(raw, (bytes, bytearray)) else raw
    if text.lstrip().startswith('{'):
        from ..common import json_object
        return json_object(text)
    if len(text.encode('utf-8')) > 524_288:
        raise ValueError('YAML document exceeds 512 KiB size limit')
    lines = _prepare_lines(text)
    if not lines:
        raise ValueError('Empty YAML document')

    def parse_block(index: int, min_indent: int, depth: int = 0):
        if depth > 16:
            raise ValueError('YAML nesting exceeds maximum depth (16)')
        indent, content = lines[index]
        if indent < min_indent:
            raise ValueError('Unexpected YAML indentation')
        if content == '-' or content.startswith('- '):
            return parse_seq(index, indent, depth + 1)
        return parse_map(index, indent, depth=depth + 1)

    def parse_seq(index: int, base_indent: int, depth: int = 0):
        if depth > 16:
            raise ValueError('YAML nesting exceeds maximum depth (16)')
        items = []
        while index < len(lines):
            indent, content = lines[index]
            if indent < base_indent:
                break
            if indent > base_indent:
                raise ValueError('Unexpected sequence indentation')
            if not (content == '-' or content.startswith('- ')):
                break
            rest = content[1:].strip()
            index += 1
            if not rest:
                if index < len(lines) and lines[index][0] > base_indent:
                    val, index = parse_block(index, lines[index][0], depth + 1)
                    items.append(val)
                else:
                    items.append(None)
                continue
            key_raw, has_colon, val_raw = _split_key_value(rest)
            if has_colon and not rest.startswith(('{', '[')):
                entry_indent = base_indent + 2
                item_map = {}
                key = _unquote_key(key_raw)
                if val_raw:
                    item_map[key] = _parse_scalar(val_raw)
                elif index < len(lines) and lines[index][0] > entry_indent:
                    val, index = parse_block(index, lines[index][0], depth + 1)
                    item_map[key] = val
                elif index < len(lines) and lines[index][0] == entry_indent and (lines[index][1] == '-' or lines[index][1].startswith('- ')):
                    val, index = parse_seq(index, entry_indent, depth + 1)
                    item_map[key] = val
                else:
                    item_map[key] = None
                if index < len(lines) and lines[index][0] >= entry_indent:
                    extra, index = parse_map(index, lines[index][0], seed=item_map, depth=depth + 1)
                    item_map = extra
                items.append(item_map)
            else:
                items.append(_parse_scalar(rest))
        return items, index

    def parse_map(index: int, base_indent: int, seed: dict | None = None, depth: int = 0):
        if depth > 16:
            raise ValueError('YAML nesting exceeds maximum depth (16)')
        mapping = dict(seed) if seed is not None else {}
        while index < len(lines):
            indent, content = lines[index]
            if indent < base_indent:
                break
            if indent > base_indent:
                raise ValueError('Unexpected mapping indentation')
            if content == '-' or content.startswith('- '):
                break
            key_raw, has_colon, val_raw = _split_key_value(content)
            if not has_colon:
                raise ValueError('Expected YAML key: value pair near: ' + content)
            key = _unquote_key(key_raw)
            if key in mapping:
                raise ValueError('Duplicate YAML key: ' + str(key))
            index += 1
            cleaned_val = _strip_inline_comment(val_raw).strip()
            if cleaned_val in ('|', '|-', '>', '>-'):
                block_lines = []
                while index < len(lines) and lines[index][0] > base_indent:
                    block_lines.append(lines[index][1])
                    index += 1
                sep = '\n' if cleaned_val.startswith('|') else ' '
                mapping[key] = sep.join(block_lines)
            elif cleaned_val:
                mapping[key] = _parse_scalar(val_raw)
            else:
                if index < len(lines) and lines[index][0] > base_indent:
                    val, index = parse_block(index, lines[index][0], depth + 1)
                    mapping[key] = val
                elif index < len(lines) and lines[index][0] == base_indent and (lines[index][1] == '-' or lines[index][1].startswith('- ')):
                    val, index = parse_seq(index, base_indent, depth + 1)
                    mapping[key] = val
                else:
                    mapping[key] = None
        return mapping, index

    result, consumed = parse_block(0, lines[0][0])
    if consumed != len(lines):
        raise ValueError('Trailing unexpected YAML content')
    if not isinstance(result, dict):
        raise ValueError('Task YAML root must be a mapping')
    return result
