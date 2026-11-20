"""Shared contract identities, document metadata and observed-result semantics."""
import re
import json
from pathlib import Path

IDENTIFIER = r'[A-Za-z0-9][A-Za-z0-9_.-]{0,100}'
CHECK_RESULTS = ('NOT_RUN', 'PASS', 'FAIL', 'BLOCKED', 'DEFERRED', 'WAIVED')
_SCHEMA_TYPES = {'object': dict, 'array': list, 'string': str,
                 'integer': int, 'null': type(None), 'boolean': bool}

# Source template, installed project path and maintaining workflow. Project files
# remain outside managed ownership; this is a package contract, not project state.
PROJECT_DOCUMENTS = {
    'docs-readme.md': ('docs/README.md', 'project documentation index'),
    'project-profile.md': ('docs/project/project-profile.md', 'devflow-product-init'),
    'engineering-conventions.md': ('docs/project/engineering-conventions.md', 'project maintainers'),
    'code-design.md': ('docs/project/code-design.md', 'project maintainers'),
    'glossary.md': ('docs/project/glossary.md', 'project maintainers'),
    'tool-providers.md': ('docs/project/tool-providers.md', 'project maintainers'),
    'product-definition.md': ('docs/product/product-definition.md', 'devflow-product-define'),
    'software-requirements.md': ('docs/requirements/software-requirements.md', 'devflow-product-define'),
    'architecture-overview.md': ('docs/architecture/architecture-overview.md', 'devflow-architecture-design'),
    'design-overview.md': ('docs/design/design-overview.md', 'project documentation index'),
    'milestone-roadmap.md': ('docs/delivery/milestone-roadmap.md', 'devflow-planning-roadmap'),
}


def document_status(content):
    """Read conventional document metadata, without interpreting prose as approval."""
    if content.startswith('---\n'):
        header = content.split('---\n', 2)
        if len(header) == 3:
            match = re.search(r'(?m)^status:\s*([A-Za-z_]+)\s*$', header[1])
            if match:
                return match.group(1).upper()
    fenced = False
    for line in content.splitlines()[:80]:
        if re.match(r'^\s*(```|~~~)', line):
            fenced = not fenced
        if fenced:
            continue
        if re.match(r'^#{2,6}\s', line):
            break  # A status example inside a document section is not metadata.
        match = re.match(r'^(?:Status:\s*|\*\*Status:\*\*\s*)([A-Z][A-Z_]*)(?=\s|$)', line)
        if match:
            return match.group(1)
    return None


def document_placeholders(content):
    """Recognize explicit template markers; do not infer semantic completeness."""
    return bool(re.search(r'\{\{[^{}]+\}\}|To be completed|\[NOT YET DOCUMENTED\]|'
                          r'(?m:^\s*(?:_?UNKNOWN\b|_?TBD\b))|'
                          r'(?m:^\s*(?:[-*]\s+)?[^:\n]+:\s*(?:UNKNOWN|TBD)\b)', content))


def markdown_has_content(content):
    """Exclude headings, metadata and empty table headers, not semantic gaps."""
    if content.startswith('---\n'):
        parts = content.split('---\n', 2)
        if len(parts) == 3:
            content = parts[2]
    lines = content.splitlines()
    for index, line in enumerate(lines):
        text = line.strip()
        if not text or re.match(r'^#{1,6}\s|^<!--.*-->$|^---+$', text):
            continue
        if re.match(r'^(?:\*\*)?(?:Status|Owner|Source|Approval):', text, re.I):
            continue
        if re.fullmatch(r'\|[\s:|\-]+\|', text):
            continue
        if text.startswith('|') and index + 1 < len(lines) and re.fullmatch(r'\|[\s:|\-]+\|', lines[index + 1].strip()):
            continue
        return True
    return False


def valid_identifier(value):
    return isinstance(value, str) and re.fullmatch(IDENTIFIER, value) is not None


def is_integer(value):
    return isinstance(value, int) and not isinstance(value, bool)


def execution_result(result, exit_code):
    if result not in CHECK_RESULTS:
        raise ValueError('Invalid check result')
    if exit_code is not None and not is_integer(exit_code):
        raise ValueError('Exit code must be an integer or null')
    if result == 'PASS' and exit_code != 0:
        raise ValueError('PASS requires exit code 0')
    if result == 'FAIL' and (exit_code is None or exit_code == 0):
        raise ValueError('FAIL requires nonzero exit code')


def relative_parts(value):
    """Validate portable lexical paths; callers enforce domain access policies."""
    if not isinstance(value, str) or not value or len(value) > 4096 or value.startswith('/') or '\\' in value:
        raise ValueError('Unsafe relative path')
    parts = value.split('/')
    if len(parts) > 64 or any(part in ('', '.', '..') or ':' in part for part in parts):
        raise ValueError('Unsafe relative path components')
    return parts


def validate_structure(value, rule, location="artifact"):
    # Supports only the closed schema subset shipped by this kit.
    if 'const' in rule and (value != rule['const'] or isinstance(value, bool) != isinstance(rule['const'], bool)):
        raise ValueError(location + ': invalid constant')
    if 'enum' in rule and not any(value == item and isinstance(value, bool) == isinstance(item, bool) for item in rule['enum']):
        raise ValueError(location + ': invalid state/result')
    types = rule.get('type', [])
    if isinstance(types, str):
        types = [types]
    if types and not any(t in _SCHEMA_TYPES and isinstance(value, _SCHEMA_TYPES[t])
                         and (t != 'integer' or not isinstance(value, bool)) for t in types):
        raise ValueError(location + ': invalid field type')
    if isinstance(value, dict):
        missing = set(rule.get('required', [])) - set(value)
        if missing:
            raise ValueError(location + ': missing ' + ', '.join(sorted(missing)))
        properties = rule.get('properties', {})
        for key, item in value.items():
            if not isinstance(key, str):
                raise ValueError(location + ': mapping keys must be strings')
            child = properties.get(key, rule.get('additionalProperties', {}))
            if child is False:
                raise ValueError(location + ': unknown field ' + key)
            if isinstance(child, dict):
                validate_structure(item, child, location + '.' + key)
    elif isinstance(value, list):
        if len(value) < rule.get('minItems', 0) or len(value) > rule.get('maxItems', len(value)):
            raise ValueError(location + ': array size outside bounds')
        if rule.get('uniqueItems') and len(set(map(repr, value))) != len(value):
            raise ValueError(location + ': duplicate entries')
        for index, item in enumerate(value):
            validate_structure(item, rule.get('items', {}), location + '[' + str(index) + ']')
    elif isinstance(value, str):
        if len(value.strip()) < rule.get('minLength', 0) or len(value) > rule.get('maxLength', len(value)) or ('pattern' in rule and not re.fullmatch(rule['pattern'], value)):
            raise ValueError(location + ': invalid string')
    elif is_integer(value) and (value < rule.get('minimum', value) or value > rule.get('maximum', value)):
        raise ValueError(location + ': integer outside bounds')



def bounded_read(path, maximum):
    """Read at most maximum bytes without allocating the limit up front."""
    if not is_integer(maximum) or maximum < 0:
        raise ValueError('Read bound must be a nonnegative integer')
    path = path if isinstance(path, Path) else Path(path)
    with path.open('rb') as stream:
        first_size = min(65536, maximum)
        first = stream.read(first_size)
        if len(first) < first_size or maximum <= first_size:
            return first
        chunks = [first]
        remaining = maximum - len(first)
        while remaining:
            chunk = stream.read(min(65536, remaining))
            if not chunk:
                break
            chunks.append(chunk)
            remaining -= len(chunk)
    return b''.join(chunks)



def bounded_json(path, maximum=262144):
    """Read a user-supplied request or receipt with a strict byte bound."""
    path = Path(path)
    if path.is_symlink() or not path.is_file() or path.stat().st_size > maximum:
        raise ValueError('JSON input missing or exceeds size limit')
    raw = bounded_read(path, maximum + 1)
    if len(raw) > maximum:
        raise ValueError('JSON input exceeds size limit')
    return json_object(raw)


def json_object(raw):
    """Decode one JSON object and reject duplicate fields."""
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError('Duplicate JSON key: ' + key)
            result[key] = value
        return result
    data = json.loads(raw, object_pairs_hook=unique)
    if not isinstance(data, dict):
        raise ValueError('JSON input must be an object')
    return data
