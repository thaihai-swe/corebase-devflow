"""Open Knowledge Format (OKF v0.3) stdlib YAML parser, trust/freshness derivation, validator, and exporter."""
from __future__ import annotations

import argparse
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote

from .errors import EXIT_ERROR, EXIT_OK, EXIT_REVIEW, INFO, MUST_BLOCK, SHOULD_WARN, classify_error, log_telemetry

OKF_VERSION = '0.3'
SUPPORTED_OKF_VERSIONS = ('0.1', '0.2', '0.3')
NON_OKF_FILES = frozenset({'README.md', 'AGENTS.md', 'CHANGELOG.md', 'CONTRIBUTING.md', 'LICENSE.md'})
OKF_STATUSES = frozenset({'draft', 'stable', 'deprecated'})

DEVFLOW_TO_OKF_STATUS = {
    'NOT_STARTED': 'draft', 'DRAFT': 'draft', 'IN_REVIEW': 'draft', 'BLOCKED': 'draft', 'STALE': 'draft',
    'ACCEPTED': 'stable', 'APPROVED': 'stable', 'COMPLETED': 'stable', 'DONE': 'stable', 'ACTIVE': 'stable', 'STABLE': 'stable',
    'SUPERSEDED': 'deprecated', 'DEPRECATED': 'deprecated',
}
OKF_TO_DEVFLOW_STATUS = {'draft': 'DRAFT', 'stable': 'ACCEPTED', 'deprecated': 'SUPERSEDED'}

_ISO_DATE_RE = re.compile(r'^(\d{4})-(\d{2})-(\d{2})$')
_RFC3339_RE = re.compile(r'^(\d{4})-(\d{2})-(\d{2})[Tt](\d{2}):(\d{2}):(\d{2})(?:\.\d+)?(?:[Zz]|[+-]\d{2}:\d{2})$')
_LOG_DATE_RE = re.compile(r'^##\s+(\d{4}-\d{2}-\d{2})\b', re.M)
_LINK_RE = re.compile(r'\[[^\]]*\]\((<[^>]+>|[^)]+)\)')
_FOOTNOTE_REF_RE = re.compile(r'\[\^([A-Za-z0-9_-]+)\](?!:)')
_FOOTNOTE_DEF_RE = re.compile(r'^\[\^([A-Za-z0-9_-]+)\]:', re.M)
_KEY_RE = re.compile(r'^([A-Za-z0-9_-]+):(?:\s+(.*)|\s*)$')
_QUOTE_FIRST = frozenset('-?:,[]{}#&*!|>\'"%@`')

_PATH_TYPE_HINTS = (
    ('project/project-profile.md', 'ProjectProfile'), ('project/conventions.md', 'Conventions'),
    ('project/glossary.md', 'Glossary'), ('product/discovery.md', 'DiscoveryReport'),
    ('product/product-definition.md', 'ProductDefinition'), ('product/requirements.md', 'ProductRequirements'),
    ('architecture/overview.md', 'ArchitectureOverview'), ('architecture/decisions/', 'ArchitectureDecision'),
    ('delivery/milestone-roadmap.md', 'MilestoneRoadmap'), ('project/memory/', 'KnowledgeRecord'),
    ('project/maintenance/', 'SkillDiagnostics'), ('investigation.md', 'Investigation'),
    ('requirements.md', 'WorkRequirements'), ('technical-design.md', 'TechnicalDesign'),
    ('test-specification.md', 'TestSpecification'), ('verification-report.md', 'VerificationReport'),
    ('milestone-plan.md', 'MilestonePlan'), ('milestone-requirements.md', 'MilestoneRequirements'),
    ('milestone-verification.md', 'MilestoneVerification'), ('release-readiness.md', 'ReleaseReadiness'),
)


def parse_iso_datetime(value: object) -> datetime | None:
    """Parse RFC 3339 datetime or ISO 8601 date (treated as end-of-day UTC)."""
    if not isinstance(value, str) or not value.strip():
        return None
    raw = value.strip()
    m = _ISO_DATE_RE.fullmatch(raw)
    if m:
        try:
            return datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)), 23, 59, 59, tzinfo=timezone.utc)
        except ValueError:
            return None
    if not _RFC3339_RE.fullmatch(raw):
        return None
    try:
        dt = datetime.fromisoformat(raw[:-1] + '+00:00' if raw[-1] in 'Zz' else raw)
        return dt.astimezone(timezone.utc) if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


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


def okf_status_of(meta: dict) -> str | None:
    raw = meta.get('status')
    if not isinstance(raw, str) or not raw.strip():
        return None
    low = raw.strip().lower()
    return low if low in OKF_STATUSES else DEVFLOW_TO_OKF_STATUS.get(raw.strip().upper())


def derive_trust(meta: dict, now_utc: datetime | None = None) -> dict:
    """Derive OKF trust tier, verification state, and stale_after freshness from frontmatter."""
    now = now_utc or datetime.now(timezone.utc)
    gen = meta.get('generated')
    gen_at = parse_iso_datetime(gen.get('at')) if isinstance(gen, dict) else None
    ver_raw = meta.get('verified')
    if isinstance(ver_raw, list):
        entries, trust_source = [e for e in ver_raw if isinstance(e, dict)], 'okf_verified' if ver_raw else 'none'
    elif isinstance(ver_raw, dict):
        entries, trust_source = [ver_raw], 'okf_verified'
    elif meta.get('reviewed_by') and meta.get('reviewed_at'):
        entries = [{'by': f'human:{meta["reviewed_by"]}', 'at': str(meta['reviewed_at'])}]
        trust_source = 'devflow_legacy'
    else:
        entries, trust_source = [], 'none'

    valid_human = valid_machine = has_any = False
    latest_ver: datetime | None = None
    for entry in entries:
        actor = str(entry.get('by') or '').strip()
        at_dt = parse_iso_datetime(entry.get('at'))
        if not actor or at_dt is None:
            continue
        has_any = True
        if latest_ver is None or at_dt > latest_ver:
            latest_ver = at_dt
        if gen_at is not None and at_dt < gen_at:
            continue
        if actor.startswith('human:'):
            valid_human = True
        else:
            valid_machine = True

    tier = 'human-reviewed' if valid_human else 'machine-confirmed' if valid_machine else 'stale-verification' if has_any else 'unverified'
    stale_raw = meta.get('stale_after')
    if not stale_raw:
        freshness = 'unspecified'
    else:
        stale_dt = parse_iso_datetime(stale_raw)
        freshness = 'invalid' if stale_dt is None else ('expired' if stale_dt < now else 'fresh')

    return {
        'trust_tier': tier,
        'trust_source': trust_source,
        'freshness': freshness,
        'stale_after': stale_raw if isinstance(stale_raw, str) and stale_raw else None,
        'generated_at': gen.get('at') if isinstance(gen, dict) and gen.get('at') else None,
        'latest_verified_at': latest_ver.strftime('%Y-%m-%dT%H:%M:%SZ') if latest_ver else None,
        'okf_status': okf_status_of(meta),
    }


def compact_trust_signal(meta: dict, rel: str, now_utc: datetime | None = None) -> dict | None:
    """Return a minimal non-null OKF signal dict only when actionable trust or staleness info exists."""
    sig = derive_trust(meta, now_utc=now_utc)
    if sig['freshness'] not in ('expired', 'invalid') and sig['trust_tier'] == 'unverified':
        return None
    out: dict = {'path': rel, 'trust_tier': sig['trust_tier'], 'freshness': sig['freshness']}
    if meta.get('type'):
        out['type'] = meta['type']
    if sig['stale_after'] and sig['freshness'] in ('expired', 'invalid'):
        out['stale_after'] = sig['stale_after']
    return out


def trust_findings(meta: dict, rel: str, now_utc: datetime | None = None) -> tuple[list[dict], dict]:
    """Emit freshness and stale-verification warnings shared by okf validate and check --docs."""
    trust = derive_trust(meta, now_utc=now_utc)
    findings: list[dict] = []
    if trust['freshness'] == 'invalid':
        findings.append({'severity': SHOULD_WARN, 'code': 'OKF_INVALID_STALE_AFTER', 'path': rel,
                         'message': f'stale_after must be ISO 8601 date or RFC 3339 timestamp: {meta.get("stale_after")}'})
    elif trust['freshness'] == 'expired':
        findings.append({'severity': SHOULD_WARN, 'code': 'OKF_STALE_AFTER', 'path': rel,
                         'message': f'Concept passed stale_after review deadline ({meta.get("stale_after")})'})
    if trust['trust_tier'] == 'stale-verification':
        findings.append({'severity': SHOULD_WARN, 'code': 'OKF_STALE_VERIFICATION', 'path': rel,
                         'message': 'Latest verified.at predates generated.at; re-verification recommended'})
    return findings, trust


def find_broken_links(base: Path, md_path: Path, body: str, rel: str, code: str = 'OKF_BROKEN_LINK') -> list[dict]:
    findings = []
    for raw in _LINK_RE.findall(body):
        ref = unquote(raw.strip('<>').split('#')[0].strip())
        if not ref or '://' in ref or ref.startswith(('mailto:', '#', '{{')):
            continue
        target = (md_path.parent / ref).resolve()
        if not target.is_relative_to(base) or not target.exists():
            findings.append({'severity': SHOULD_WARN, 'code': code, 'path': rel, 'message': f'Broken relative link: {ref}'})
    return findings


def infer_okf_type(rel_path: str, meta: dict) -> str:
    existing = meta.get('type')
    if isinstance(existing, str) and existing.strip():
        return existing.strip()
    norm = rel_path.replace('\\', '/')
    for hint, concept_type in _PATH_TYPE_HINTS:
        if norm.endswith(hint) or f'/{hint}' in norm or norm.startswith(hint):
            return concept_type
    return 'Concept'


def extract_title(body: str, fallback: str) -> str:
    m = re.search(r'^#\s+(.+?)\s*$', body, re.M)
    return m.group(1).strip() if m else fallback


def validate_okf_document(meta: dict | None, body: str, rel: str, *, is_root_index: bool = False,
                          strict: bool = False, parse_error: str | None = None,
                          now_utc: datetime | None = None) -> tuple[list[dict], dict | None]:
    """Validate one Markdown document against OKF v0.3 rules (permissive on optional/extension fields)."""
    findings: list[dict] = []
    name = Path(rel).name
    rec = lambda sev, code, msg: findings.append({'severity': sev, 'code': code, 'path': rel, 'message': msg})

    if parse_error:
        rec(MUST_BLOCK, 'OKF_INVALID_YAML', parse_error)
        return findings, None
    if name == 'log.md':
        dates = _LOG_DATE_RE.findall(body)
        if not dates:
            rec(INFO, 'OKF_EMPTY_LOG', 'log.md has no ## YYYY-MM-DD date entries yet')
        elif dates != sorted(dates, reverse=True):
            rec(SHOULD_WARN, 'OKF_LOG_ORDER', 'log.md date headings should be ordered newest-first')
        return findings, None
    if name == 'index.md':
        if meta is None:
            rec(SHOULD_WARN if is_root_index else INFO, 'OKF_INDEX_NO_FRONTMATTER', 'index.md has no YAML frontmatter')
            return findings, None
        ver = str(meta.get('okf_version') or '').strip()
        if is_root_index:
            if not ver:
                rec(SHOULD_WARN, 'OKF_MISSING_VERSION', 'Root index.md should declare okf_version (e.g. "0.3")')
            elif ver not in SUPPORTED_OKF_VERSIONS:
                rec(SHOULD_WARN, 'OKF_UNKNOWN_VERSION', f'Unrecognized okf_version: {ver}')
        elif ver:
            rec(SHOULD_WARN, 'OKF_NON_ROOT_VERSION', 'Only root index.md may declare bundle okf_version')
        return findings, derive_trust(meta, now_utc=now_utc)
    if name in NON_OKF_FILES and (meta is None or not str(meta.get('type') or '').strip()):
        rec(INFO, 'OKF_NON_OKF_IGNORED', f'Non-OKF file {name} ignored by OKF consumers')
        return findings, None
    if meta is None:
        rec(MUST_BLOCK if strict else SHOULD_WARN, 'OKF_MISSING_FRONTMATTER', 'OKF concept requires YAML frontmatter with type')
        return findings, None
    if not isinstance(meta.get('type'), str) or not meta['type'].strip():
        rec(MUST_BLOCK if strict else SHOULD_WARN, 'OKF_MISSING_TYPE', 'OKF concept requires non-empty frontmatter "type"')
    if meta.get('okf_version'):
        rec(SHOULD_WARN, 'OKF_NON_ROOT_VERSION', 'Only root index.md may declare bundle okf_version')

    raw_status = meta.get('status')
    if raw_status not in (None, ''):
        if not isinstance(raw_status, str):
            rec(SHOULD_WARN, 'OKF_INVALID_STATUS', 'status must be a string (draft | stable | deprecated)')
        elif raw_status.strip().lower() not in OKF_STATUSES:
            mapped = DEVFLOW_TO_OKF_STATUS.get(raw_status.strip().upper())
            if mapped:
                rec(SHOULD_WARN if strict else INFO, 'OKF_DEVFLOW_STATUS', f'DevFlow status "{raw_status}" maps to OKF "{mapped}"')
            else:
                rec(SHOULD_WARN, 'OKF_UNKNOWN_STATUS', f'Unrecognized status value: {raw_status}')

    gen = meta.get('generated')
    if gen not in (None, '') and (not isinstance(gen, dict) or not str(gen.get('by') or '').strip() or parse_iso_datetime(gen.get('at')) is None):
        rec(SHOULD_WARN, 'OKF_INVALID_GENERATED', 'generated requires mapping with non-empty "by" and RFC 3339 "at"')

    ver_raw = meta.get('verified')
    if ver_raw not in (None, ''):
        ver_list = ver_raw if isinstance(ver_raw, list) else ([ver_raw] if isinstance(ver_raw, dict) else None)
        if ver_list is None or any(not isinstance(e, dict) or not str(e.get('by') or '').strip() or parse_iso_datetime(e.get('at')) is None for e in ver_list):
            rec(SHOULD_WARN, 'OKF_INVALID_VERIFIED', 'verified requires list of {by, at} entries with RFC 3339 timestamps')

    sources = meta.get('sources')
    if sources not in (None, ''):
        if not isinstance(sources, list):
            rec(SHOULD_WARN, 'OKF_INVALID_SOURCES', 'sources must be a YAML list')
        else:
            declared_ids: set[str] = set()
            for item in sources:
                if isinstance(item, dict):
                    if sid := str(item.get('id') or '').strip():
                        declared_ids.add(sid)
                    if not (item.get('uri') or item.get('path') or item.get('title')):
                        rec(SHOULD_WARN, 'OKF_INCOMPLETE_SOURCE', 'Source entry should include uri, path, or title')
                elif not isinstance(item, str) or not item.strip():
                    rec(SHOULD_WARN, 'OKF_INVALID_SOURCES', 'Source entries must be mappings or non-empty strings')
            if declared_ids:
                missing_refs = set(_FOOTNOTE_REF_RE.findall(body)) - declared_ids - set(_FOOTNOTE_DEF_RE.findall(body))
                for ref_id in sorted(missing_refs):
                    rec(SHOULD_WARN, 'OKF_UNDECLARED_SOURCE_REF', f'Footnote [^{ref_id}] missing from frontmatter sources')

    tf, trust = trust_findings(meta, rel, now_utc=now_utc)
    findings.extend(tf)
    return findings, trust


def validate_bundle(project: Path | str, *, bundle_dir: str | None = None, include_work: bool = False,
                    strict: bool = False, now_utc: datetime | None = None) -> dict:
    """Validate an adopter docs/ (or custom) OKF v0.3 bundle and optional artifacts/work/ tree."""
    from .common import load_project_paths, project_file

    base = Path(project).resolve()
    paths = load_project_paths(base)
    if bundle_dir:
        cleaned = bundle_dir.strip()
        roots = [(base, '.', True)] if cleaned in ('.', './') else [(project_file(base, cleaned.rstrip('/'), False), cleaned.rstrip('/'), True)]
    else:
        docs_rel = paths['docs_root']
        roots = [(project_file(base, docs_rel, False), docs_rel, True)]
        if include_work:
            art_rel = f'{paths["artifacts_root"]}/work'
            art_dir = project_file(base, art_rel, False)
            if art_dir.is_dir():
                roots.append((art_dir, art_rel, False))

    findings: list[dict] = []
    trust_counts = {'human-reviewed': 0, 'machine-confirmed': 0, 'stale-verification': 0, 'unverified': 0}
    stats = {'concepts': 0, 'index_files': 0, 'log_files': 0, 'ignored_non_okf': 0, 'expired_concepts': 0}
    detected_ver: str | None = None

    for root_dir, root_rel, require_root_index in roots:
        if not root_dir.is_dir() or root_dir.is_symlink():
            findings.append({'severity': MUST_BLOCK, 'code': 'OKF_MISSING_BUNDLE_ROOT', 'path': root_rel, 'message': f'Bundle directory not found or unsafe: {root_rel}'})
            continue
        if require_root_index and 'index.md' not in {e.name for e in root_dir.iterdir()}:
            findings.append({'severity': SHOULD_WARN, 'code': 'OKF_MISSING_ROOT_INDEX', 'path': f'{root_rel}/index.md', 'message': 'Bundle root index.md not found'})
        for md in sorted(root_dir.rglob('*.md')):
            rel = md.relative_to(base).as_posix()
            if md.is_symlink() or not md.resolve().is_relative_to(base):
                findings.append({'severity': MUST_BLOCK, 'code': 'OKF_UNSAFE_SYMLINK', 'path': rel, 'message': 'Unsafe symlink inside OKF bundle'})
                continue
            if not md.is_file():
                continue
            meta, body, parse_err = parse_yaml_frontmatter(md.read_text(encoding='utf-8', errors='replace'))
            is_root_idx = md.parent == root_dir and md.name == 'index.md'
            if is_root_idx and isinstance(meta, dict) and meta.get('okf_version'):
                detected_ver = str(meta['okf_version'])
            doc_findings, trust = validate_okf_document(meta, body, rel, is_root_index=is_root_idx, strict=strict, parse_error=parse_err, now_utc=now_utc)
            findings.extend(doc_findings)
            findings.extend(find_broken_links(base, md, body, rel))
            if md.name == 'index.md':
                stats['index_files'] += 1
            elif md.name == 'log.md':
                stats['log_files'] += 1
            elif any(f['code'] == 'OKF_NON_OKF_IGNORED' for f in doc_findings):
                stats['ignored_non_okf'] += 1
            else:
                stats['concepts'] += 1
                if trust:
                    trust_counts[trust['trust_tier']] = trust_counts.get(trust['trust_tier'], 0) + 1
                    stats['expired_concepts'] += int(trust['freshness'] == 'expired')

    blocks = sum(f['severity'] == MUST_BLOCK for f in findings)
    warns = sum(f['severity'] == SHOULD_WARN for f in findings)
    return {
        'schema': 'devflow-okf-validate-v1',
        'okf_spec_target': OKF_VERSION,
        'detected_okf_version': detected_ver,
        'status': 'REVIEW_REQUIRED' if (blocks or (strict and warns)) else 'OKF_CONFORMANT',
        'summary': {**stats, 'trust_tiers': trust_counts},
        'counts': {MUST_BLOCK: blocks, SHOULD_WARN: warns, INFO: sum(f['severity'] == INFO for f in findings)},
        'findings': findings,
        'approval': 'NOT_EVALUATED',
        'state_mutated': False,
    }


def _normalize_for_export(meta: dict | None, body: str, rel_path: str) -> tuple[dict, str]:
    src = dict(meta or {})
    out: dict = {'type': infer_okf_type(rel_path, src), 'title': str(src.get('title') or extract_title(body, Path(rel_path).stem))}
    if src.get('description'):
        out['description'] = src['description']
    raw_status = str(src.get('status') or '').strip()
    out['status'] = okf_status_of(src) or 'draft'
    if raw_status and raw_status.lower() not in OKF_STATUSES:
        out['devflow_status'] = raw_status
    if isinstance(src.get('generated'), dict):
        out['generated'] = src['generated']
    if src.get('verified'):
        out['verified'] = src['verified']
    elif src.get('reviewed_by') and src.get('reviewed_at'):
        out['verified'] = [{'by': f'human:{src["reviewed_by"]}', 'at': str(src['reviewed_at'])}]
    if src.get('stale_after'):
        out['stale_after'] = src['stale_after']
    if src.get('sources'):
        out['sources'] = src['sources']
    elif isinstance(src.get('source_refs'), list) and src['source_refs']:
        out['sources'] = [{'id': str(i + 1), 'uri': str(r)} for i, r in enumerate(src['source_refs']) if str(r).strip()]
    for k, v in src.items():
        if k not in out and k != 'devflow_status':
            out[k] = v
    return out, body


def export_bundle(project: Path | str, output_dir: Path | str, *, include_work: bool = False,
                  license_id: str | None = None, now_utc: datetime | None = None) -> dict:
    """Export adopter docs/ (and optional artifacts/work/) into a standalone OKF v0.3 bundle."""
    from .common import atomic_write, load_project_paths, project_file

    base = Path(project).resolve()
    out_raw = Path(output_dir)
    out_root = out_raw.resolve() if out_raw.is_absolute() else (base / out_raw).resolve()
    paths = load_project_paths(base)
    docs_dir = project_file(base, paths['docs_root'], False)
    if not docs_dir.is_dir() or docs_dir.is_symlink():
        raise ValueError(f'Source docs directory not found or unsafe: {paths["docs_root"]}')
    if out_root in (docs_dir, base) or docs_dir.is_relative_to(out_root):
        raise ValueError('Export output directory must be distinct from project root and source docs directory')

    now = now_utc or datetime.now(timezone.utc)
    exported_at, today = now.strftime('%Y-%m-%dT%H:%M:%SZ'), now.strftime('%Y-%m-%d')

    def write_exported(rel_dest: str, raw: bytes) -> None:
        dest = out_root / rel_dest
        dest.parent.mkdir(parents=True, exist_ok=True)
        atomic_write(dest, raw)

    source_roots: list[tuple[Path, str]] = [(docs_dir, '')]
    if include_work:
        work_dir = project_file(base, f'{paths["artifacts_root"]}/work', False)
        if work_dir.is_dir() and not work_dir.is_symlink():
            source_roots.append((work_dir, 'work'))

    exported: list[dict] = []
    has_log = False
    for src_root, prefix in source_roots:
        for md in sorted(src_root.rglob('*.md')):
            if md.is_symlink() or not md.is_file() or md.name in NON_OKF_FILES:
                continue
            rel_src = md.relative_to(src_root).as_posix()
            if md.name == 'INDEX.md':
                rel_dst = f'{prefix}/{rel_src[:-8]}index.md'.lstrip('/')
                meta, body, _ = parse_yaml_frontmatter(md.read_text(encoding='utf-8', errors='replace'))
                idx_meta = dict(meta or {})
                idx_meta.setdefault('title', 'Memory Index')
                write_exported(rel_dst, f'---\n{dump_yaml_frontmatter(idx_meta)}\n---\n{body}'.encode('utf-8'))
                continue
            rel_dst = f'{prefix}/{rel_src}'.lstrip('/')
            if rel_dst == 'index.md':
                continue
            if rel_dst == 'log.md':
                has_log = True
                write_exported('log.md', md.read_bytes())
                continue
            meta, body, err = parse_yaml_frontmatter(md.read_text(encoding='utf-8', errors='replace'))
            if err:
                raise ValueError(f'Cannot export {md.relative_to(base).as_posix()}: {err}')
            norm_meta, norm_body = _normalize_for_export(meta, body, rel_dst)
            write_exported(rel_dst, f'---\n{dump_yaml_frontmatter(norm_meta)}\n---\n{norm_body}'.encode('utf-8'))
            exported.append({'path': rel_dst, 'type': norm_meta['type'], 'title': norm_meta['title'], 'status': norm_meta['status']})

    root_meta: dict = {
        'okf_version': OKF_VERSION,
        'title': f'{base.name} Knowledge Bundle',
        'generated': {'by': 'process:corebase-devflow', 'at': exported_at},
    }
    if license_id:
        root_meta['license'] = license_id
    rows = ['| Concept | Type | Status | Path |', '|---|---|---|---|']
    rows.extend(f'| {c["title"]} | `{c["type"]}` | `{c["status"]}` | [{c["path"]}]({c["path"]}) |' for c in exported)
    index_md = f'---\n{dump_yaml_frontmatter(root_meta)}\n---\n\n# {root_meta["title"]}\n\n' + '\n'.join(rows) + '\n'
    write_exported('index.md', index_md.encode('utf-8'))
    if not has_log:
        scope_note = f'`{paths["docs_root"]}/`' + (f' and `{paths["artifacts_root"]}/work/`' if include_work else '')
        write_exported('log.md', f'# Knowledge Bundle Changelog\n\n## {today}\n\n- Exported {len(exported)} OKF v{OKF_VERSION} concept(s) from {scope_note}.\n'.encode('utf-8'))

    validation = validate_bundle(out_root, bundle_dir='.', strict=False, now_utc=now)
    return {
        'schema': 'devflow-okf-export-v1',
        'okf_version': OKF_VERSION,
        'status': 'EXPORTED',
        'output_dir': str(out_root),
        'exported_concepts': len(exported),
        'include_work': include_work,
        'validation': {'status': validation['status'], 'counts': validation['counts'], 'summary': validation['summary']},
        'state_mutated': True,
    }


def main(argv=None) -> int:
    started = time.monotonic()
    parser = argparse.ArgumentParser(description='Open Knowledge Format (OKF v0.3) validator and exporter.')
    sub = parser.add_subparsers(dest='operation', required=True)
    for name, help_text in (('validate', 'Validate an OKF v0.3 bundle'), ('export', 'Export a standalone OKF v0.3 bundle')):
        sp = sub.add_parser(name, help=help_text)
        sp.add_argument('--project', default='.')
        sp.add_argument('--include-work', action='store_true')
        sp.add_argument('--format', choices=('json', 'slim'), default='json')
        sp.add_argument('--human', action='store_true')
        if name == 'validate':
            sp.add_argument('--dir', dest='bundle_dir')
            sp.add_argument('--strict', action='store_true')
        else:
            sp.add_argument('--output', required=True)
            sp.add_argument('--license', dest='license_id')

    args = parser.parse_args(argv)
    try:
        if args.operation == 'validate':
            result = validate_bundle(args.project, bundle_dir=args.bundle_dir, include_work=args.include_work, strict=args.strict)
            rc = EXIT_REVIEW if result['status'] != 'OKF_CONFORMANT' else EXIT_OK
            if args.format == 'slim':
                c, s = result['counts'], result['summary']
                lines = [f'# devflow-okf-validate-v1 | status={result["status"]} | okf={result["detected_okf_version"] or "UNDECLARED"} | concepts={s["concepts"]} blocks={c[MUST_BLOCK]} warns={c[SHOULD_WARN]}']
                lines.extend(f'{f["severity"]} | {f["code"]} | {f["path"]} | {f["message"]}' for f in result['findings'] if f['severity'] != INFO)
                rendered = '\n'.join(lines)
            else:
                rendered = json.dumps(result, indent=2 if args.human else None, separators=None if args.human else (',', ':'), ensure_ascii=False)
        else:
            result = export_bundle(args.project, args.output, include_work=args.include_work, license_id=args.license_id)
            rc = EXIT_OK
            if args.format == 'slim':
                v = result['validation']
                rendered = f'# devflow-okf-export-v1 | status={result["status"]} | okf={result["okf_version"]} | exported={result["exported_concepts"]} | validation={v["status"]} | output={result["output_dir"]}'
            else:
                rendered = json.dumps(result, indent=2 if args.human else None, separators=None if args.human else (',', ':'), ensure_ascii=False)
        print(rendered)
        log_telemetry(args.project, f'okf-{args.operation}', rc, started, len(rendered.encode('utf-8')))
        return rc
    except (ValueError, OSError, KeyError, TypeError) as exc:
        rendered = json.dumps(classify_error(exc), ensure_ascii=False, separators=(',', ':'))
        print(rendered)
        log_telemetry(args.project, f'okf-{args.operation}', EXIT_ERROR, started, len(rendered.encode('utf-8')))
        return EXIT_ERROR


if __name__ == '__main__':
    raise SystemExit(main())
