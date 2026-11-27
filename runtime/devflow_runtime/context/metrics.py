"""Measure selected excerpts and validate caller-supplied host telemetry."""
from __future__ import annotations

import math
import re
from pathlib import Path

from ..limits import MAX_SOURCE_BYTES
from .sources import READABLE_SUFFIX, _source_reader, safe_file


def context_metrics(project: Path | str, selection: dict) -> dict:
    if not isinstance(selection, dict) or set(selection) - {'excerpts', 'required_source_count', 'required_resolved_count', 'host_telemetry', 'events'}:
        raise ValueError('Unknown context selection fields')
    excerpts = selection.get('excerpts', [])
    if not isinstance(excerpts, list) or len(excerpts) > 32:
        raise ValueError('Maximum 32 selected excerpts')
    collected, total, sources = [], 0, set()
    read = _source_reader(project)
    split_sources = {}
    for item in excerpts:
        if not isinstance(item, dict) or set(item) != {'path', 'start_line', 'end_line'}:
            raise ValueError('Excerpt must declare path, start_line and end_line')
        first, last = item['start_line'], item['end_line']
        if type(first) is not int or type(last) is not int or not 1 <= first <= last or last - first >= 80:
            raise ValueError('Invalid measured excerpt range')
        source = safe_file(project, item['path'])
        if source.suffix.lower() not in READABLE_SUFFIX or source.stat().st_size > MAX_SOURCE_BYTES:
            raise ValueError('Unsupported measured source')
        content, digest = read(item['path'])
        key = (item['path'], digest)
        if key not in split_sources:
            split_sources[key] = content.splitlines(keepends=True)
        lines = split_sources[key]
        if last > len(lines):
            raise ValueError('Excerpt exceeds end of source')
        snippet = ''.join(lines[first - 1:last])
        data = snippet.encode('utf-8')
        total += len(data)
        if total > 65_536:
            raise ValueError('Measured excerpts exceed 64 KiB')
        collected.append(snippet)
        sources.add(item['path'])
    required = selection.get('required_source_count', 0)
    resolved = selection.get('required_resolved_count', 0)
    if any(type(v) is not int or v < 0 for v in (required, resolved)) or resolved > required:
        raise ValueError('Invalid required source coverage counts')
    telemetry = selection.get('host_telemetry')
    detailed = {'cache_write_tokens', 'cache_accounting', 'provider_id', 'host_id', 'accepted_tasks', 'turns'}
    if telemetry is not None:
        allowed = {'model_id', 'input_tokens', 'output_tokens', 'cached_tokens', 'origin',
                   'actual_cost', 'currency', 'completed_tasks'} | detailed
        if not isinstance(telemetry, dict) or set(telemetry) - allowed or not {'model_id', 'input_tokens'}.issubset(telemetry):
            raise ValueError('Host telemetry requires explicit model_id and input_tokens')
        if not isinstance(telemetry['model_id'], str) or not telemetry['model_id'].strip() or telemetry.get('origin', 'host-telemetry') != 'host-telemetry':
            raise ValueError('Estimated tokens cannot be supplied as host telemetry')
        for key in ('input_tokens', 'output_tokens', 'cached_tokens', 'completed_tasks', 'cache_write_tokens', 'accepted_tasks', 'turns'):
            if key in telemetry and (type(telemetry[key]) is not int or telemetry[key] < 0):
                raise ValueError('Invalid host telemetry counter: ' + key)
        if telemetry.get('cached_tokens', 0) > telemetry['input_tokens']:
            raise ValueError('Cached tokens cannot exceed input tokens')
        for key in ('provider_id', 'host_id'):
            if key in telemetry and (not isinstance(telemetry[key], str) or not telemetry[key].strip()):
                raise ValueError('Host/provider identity must be nonempty text')
        if 'cache_accounting' in telemetry and telemetry['cache_accounting'] != 'total-input':
            raise ValueError('Cache accounting requires normalized total-input semantics')
        if 'cache_write_tokens' in telemetry:
            if telemetry.get('cache_accounting') != 'total-input':
                raise ValueError('Cache writes require explicit total-input accounting')
            if telemetry['cache_write_tokens'] + telemetry.get('cached_tokens', 0) > telemetry['input_tokens']:
                raise ValueError('Disjoint cache reads and writes exceed total input tokens')
        if 'accepted_tasks' in telemetry and ('completed_tasks' not in telemetry or telemetry['accepted_tasks'] > telemetry['completed_tasks']):
            raise ValueError('Accepted tasks require a compatible completed_tasks count')
        if 'actual_cost' in telemetry:
            cost = telemetry['actual_cost']
            if type(cost) not in (int, float) or not math.isfinite(cost) or cost < 0 or not re.fullmatch(r'[A-Z]{3}', str(telemetry.get('currency', ''))) or telemetry.get('completed_tasks', 0) < 1:
                raise ValueError('Actual cost requires finite observed cost, currency and completed_tasks')
    events = selection.get('events', [])
    kinds = ('excluded_optional_source', 'expansion', 'stale_source', 'unresolved_blocker')
    if not isinstance(events, list) or len(events) > 1024 or any(not isinstance(e, str) or e not in kinds for e in events):
        raise ValueError('Invalid recorded retrieval events')
    telemetry = telemetry or {}
    result = {
        'selected_source_count': len(sources), 'retrieved_excerpt_count': len(collected),
        'selected_excerpt_chars': sum(map(len, collected)), 'selected_excerpt_bytes': total,
        'duplicate_excerpt_count': len(collected) - len(set(collected)),
        'required_source_count': required, 'required_resolved_count': resolved,
        'coverage_origin': 'caller-declared-counts',
        'excluded_optional_source_count': events.count('excluded_optional_source'),
        'context_expansion_count': events.count('expansion'),
        'stale_source_detection_count': events.count('stale_source'),
        'unresolved_context_blocker_count': events.count('unresolved_blocker'),
        'event_origin': 'caller-recorded-events',
        'host_reported_input_tokens': telemetry.get('input_tokens', 'NOT_MEASURED'),
        'host_reported_output_tokens': telemetry.get('output_tokens', 'NOT_MEASURED'),
        'host_reported_cached_tokens': telemetry.get('cached_tokens', 'NOT_MEASURED'),
        'actual_cost_per_completed_task': telemetry['actual_cost'] / telemetry['completed_tasks'] if 'actual_cost' in telemetry else 'NOT_MEASURED',
        'cost_currency': telemetry.get('currency', 'NOT_MEASURED'),
        'estimated_tokens': 'NOT_MEASURED', 'host_model_id': telemetry.get('model_id', 'NOT_MEASURED'),
        'telemetry_status': 'HOST_REPORTED_UNAUDITED' if telemetry else 'NOT_MEASURED',
        'measurement_origin': 'host-telemetry' if telemetry else 'observed-excerpts',
    }
    if detailed & set(telemetry):
        complete = {'cached_tokens', 'cache_write_tokens'}.issubset(telemetry) and telemetry.get('cache_accounting') == 'total-input'
        result.update(
            host_reported_cache_write_tokens=telemetry.get('cache_write_tokens', 'NOT_MEASURED'),
            host_reported_uncached_input_tokens=telemetry['input_tokens'] - telemetry['cached_tokens'] - telemetry['cache_write_tokens'] if complete else 'NOT_MEASURED',
            host_reported_cache_read_ratio=telemetry['cached_tokens'] / telemetry['input_tokens'] if 'cached_tokens' in telemetry and telemetry['input_tokens'] else 'NOT_MEASURED',
            cache_accounting=telemetry.get('cache_accounting', 'NOT_MEASURED'),
            host_provider_id=telemetry.get('provider_id', 'NOT_MEASURED'),
            host_id=telemetry.get('host_id', 'NOT_MEASURED'),
            accepted_task_count=telemetry.get('accepted_tasks', 'NOT_MEASURED'),
            turns=telemetry.get('turns', 'NOT_MEASURED'),
            actual_cost_per_accepted_task=telemetry['actual_cost'] / telemetry['accepted_tasks'] if 'actual_cost' in telemetry and telemetry.get('accepted_tasks', 0) > 0 else 'NOT_MEASURED',
        )
    return result
