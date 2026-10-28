"""Deterministic Markdown section ranges."""
import re


def headings(text):
    result = []
    fence = None
    for index, line in enumerate(text.splitlines(keepends=True)):
        stripped = line.lstrip()
        marker = re.match(r'(`{3,}|~{3,})', stripped)
        if marker:
            char = marker.group(1)[0]
            if fence is None:fence = char
            elif fence == char:fence = None
            continue
        if fence is not None:continue
        match = re.match(r'^(#{1,6})\s+(.+?)\s*#*\s*$', line.rstrip())
        if match:result.append((index, len(match.group(1)), match.group(2)))
    return result


def slices(text, names=None):
    lines = text.splitlines(keepends=True)
    if not names:return [{'section': None, 'start_line': 1, 'end_line': len(lines), 'text': text}]
    found = headings(text)
    result = []
    for name in names:
        matches = [row for row in found if row[2] == name]
        if len(matches) != 1:
            raise ValueError('Missing or ambiguous section: ' + name)
        start, level, _ = matches[0]
        end = next((i for i, depth, title in found if i > start and depth <= level), len(lines))
        result.append({'section': name, 'start_line': start + 1, 'end_line': end, 'text': ''.join(lines[start:end])})
    return result
