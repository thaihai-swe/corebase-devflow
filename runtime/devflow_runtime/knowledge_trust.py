"""Derive status and freshness signals from knowledge metadata."""
from __future__ import annotations

import re
from datetime import datetime, timezone

from .errors import SHOULD_WARN

OKF_STATUSES = frozenset({'draft', 'stable', 'deprecated'})

DEVFLOW_TO_OKF_STATUS = {
    'NOT_STARTED': 'draft', 'DRAFT': 'draft', 'IN_REVIEW': 'draft', 'BLOCKED': 'draft', 'STALE': 'draft',
    'ACCEPTED': 'stable', 'APPROVED': 'stable', 'COMPLETED': 'stable', 'DONE': 'stable', 'ACTIVE': 'stable', 'STABLE': 'stable',
    'SUPERSEDED': 'deprecated', 'DEPRECATED': 'deprecated',
}
OKF_TO_DEVFLOW_STATUS = {'draft': 'DRAFT', 'stable': 'ACCEPTED', 'deprecated': 'SUPERSEDED'}

_ISO_DATE_RE = re.compile(r'^(\d{4})-(\d{2})-(\d{2})$')
_RFC3339_RE = re.compile(r'^(\d{4})-(\d{2})-(\d{2})[Tt](\d{2}):(\d{2}):(\d{2})(?:\.\d+)?(?:[Zz]|[+-]\d{2}:\d{2})$')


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
