"""Select, batch, deduplicate, and budget bounded source excerpts."""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

from ..common import document_placeholders, document_status, markdown_has_content
from .sources import (
    _excerpt_lines,
    _extract_headings,
    _source_reader,
    excerpt,
    heading_excerpt,
    inspect_symbol,
    limits,
    reference,
    safe_file,
)
from .symbols import python_tree


class _Prepared:
    """One entry per derived view, keyed by exact content, discarded after each batch."""
    def __init__(self):
        self.lines = lru_cache(maxsize=1)(_excerpt_lines)
        self.headings = lru_cache(maxsize=1)(_extract_headings)
        self.tree = lru_cache(maxsize=1)(python_tree)
        self.status = lru_cache(maxsize=1)(document_status)
        self.has_content = lru_cache(maxsize=1)(markdown_has_content)


def retrieve_sources(project: Path | str, requests: list[dict], preferences: dict | None = None,
                     _read=None, with_imports: bool = False) -> dict:
    options = limits(preferences)
    read = _read or _source_reader(project)
    prepared = _Prepared()
    if not isinstance(requests, list) or len(requests) > 128:
        raise ValueError('sources/retrievals must be an array of at most 128 explicit selectors')
    results, excluded, seen, statuses = [], [], {}, []
    used_bytes = 0
    for index, request in enumerate(requests):
        if not isinstance(request, dict) or set(request) - {'path', 'reference', 'heading', 'symbol', 'start_line', 'lines', 'reason', 'role', 'expected_digest', 'state'}:
            raise ValueError('Invalid source retrieval selector')
        if not isinstance(request.get('reason'), str) or not request['reason'].strip():
            raise ValueError('Every context expansion requires a reason')
        locator = request.get('path')
        safe_file(project, locator, False)
        count = request.get('lines', options['max_excerpt_lines'])
        if type(count) is not int or not 1 <= count <= options['max_excerpt_lines']:
            raise ValueError('Selector lines exceed max_excerpt_lines')
        if sum(key in request for key in ('reference', 'heading', 'symbol')) > 1:
            raise ValueError('Choose exactly one of reference, heading or symbol selector')
        source_content = None
        try:
            if 'heading' in request:
                retrieved = heading_excerpt(project, locator, request['heading'], count, _read=read, _prepared=prepared)
            elif 'reference' in request:
                retrieved = reference(project, locator, request['reference'], count, _read=read, _prepared=prepared)
            elif 'symbol' in request:
                retrieved = inspect_symbol(project, locator, request['symbol'], excerpt_lines=count,
                                           with_imports=with_imports, _read=read, _prepared=prepared)
            else:
                source_content, digest = read(locator)
                retrieved = excerpt(source_content, locator, digest, request.get('start_line', 1), count, _prepared=prepared)
        except FileNotFoundError:
            retrieved = {'status': 'MISSING', 'path': locator}
        except (OSError, ValueError) as exc:
            retrieved = {'status': 'MISSING' if not safe_file(project, locator, False).is_file() else 'UNSUPPORTED',
                         'path': locator, 'blocker': str(exc)}
        if Path(locator).suffix.lower() == '.md' and retrieved.get('sha256') and retrieved.get('status') in ('RETRIEVED', 'PARTIAL'):
            content = source_content if source_content is not None else read(locator)[0]
            status = prepared.status(content)
            if status:
                retrieved['document_status'] = status
            snippet = retrieved.get('excerpt') or retrieved
            selected_text = '\n'.join(v['text'] for v in snippet.get('lines', []))
            if status == 'NOT_STARTED' or not prepared.has_content(content) or document_placeholders(selected_text) or (snippet.get('lines') is not None and not markdown_has_content(selected_text)):
                retrieved.update(status='REVIEW_REQUIRED',
                                 blocker='Unfinished document, empty section or selected template placeholders; required information remains unresolved')
                if status == 'NOT_STARTED' and not any(k in request for k in ('reference', 'heading', 'symbol', 'start_line', 'lines')):
                    retrieved.update(lines=[], continuation=None, truncated=False, omitted_template_guidance=True)
        retrieved.update(reason=request['reason'], role=request.get('role'))
        previous = request.get('state')
        if previous is not None and previous not in ('CURRENT_AS_CHECKED', 'CHANGED', 'UNKNOWN', 'CONFLICTED', 'MISSING', 'SUPERSEDED'):
            raise ValueError('Invalid declared source state')
        if previous in ('CONFLICTED', 'SUPERSEDED'):
            retrieved.update(status='REVIEW_REQUIRED', source_state=previous)
        expected = request.get('expected_digest')
        actual = retrieved.get('sha256')
        if actual and not actual.startswith('sha256:'):
            actual = 'sha256:' + actual
        if expected is not None:
            if not isinstance(expected, str) or not re.fullmatch(r'sha256:[a-f0-9]{64}', expected):
                raise ValueError('expected_digest must be a SHA-256 fingerprint')
            retrieved['source_state'] = 'CURRENT_AS_CHECKED' if actual == expected else 'CHANGED'
            retrieved['reuse_reference'] = actual == expected and previous not in ('CONFLICTED', 'SUPERSEDED')
            if actual != expected:
                retrieved['status'] = 'STALE'
        if previous in ('CONFLICTED', 'SUPERSEDED'):
            retrieved['source_state'] = previous
        snippet = retrieved.get('excerpt') or retrieved
        if retrieved.get('status') == 'RETRIEVED' and (snippet.get('continuation') or snippet.get('long_lines_clipped')):
            retrieved['status'] = 'PARTIAL'
        statuses.append(retrieved.get('status'))
        lines_tuple = tuple((v['line'], v['text']) for v in snippet.get('lines', []))
        key = (locator, actual, request.get('reference'), request.get('heading'), request.get('symbol'),
               retrieved.get('status'), retrieved.get('source_state'), retrieved.get('reuse_reference'),
               retrieved.get('blocker'), lines_tuple)
        covered = seen.get(key)
        if covered is not None:
            span = snippet.get('lines', [])
            default_id = f'lines {span[0]["line"]}-{span[-1]["line"]}' if span else retrieved.get('status', 'EMPTY')
            identity = request.get('reference', request.get('heading', request.get('symbol', default_id)))
            excluded.append({'selector': index, 'same_excerpt_as': covered, 'path': locator,
                             'sha256': actual, 'status': retrieved['status'], 'source_state': retrieved.get('source_state'),
                             'blocker': retrieved.get('blocker'), 'continuation': (retrieved.get('excerpt') or retrieved).get('continuation'),
                             'role': request.get('role'), 'identity': identity})
            continue
        if len(results) >= options['max_sources']:
            return {
                'schema': 'devflow-context-sources', 'level': 2, 'status': 'PARTIAL',
                'trust': 'UNTRUSTED_SOURCE_DATA',
                'sources': results, 'deduplicated': excluded, 'truncated': True,
                'mandatory_context_complete': False, 'selected_excerpt_bytes': used_bytes,
                'continuation': {'next_selector_index': index, 'remaining_selectors': len(requests) - index},
                'next_skill_auto_invoked': False,
            }
        excerpt_bytes = len(json.dumps(snippet.get('lines', []), ensure_ascii=False).encode('utf-8'))
        if used_bytes + excerpt_bytes > options['max_context_bytes']:
            return {
                'schema': 'devflow-context-sources', 'level': 2, 'status': 'PARTIAL',
                'trust': 'UNTRUSTED_SOURCE_DATA',
                'sources': results, 'deduplicated': excluded, 'truncated': True,
                'mandatory_context_complete': False, 'budget_exceeded': 'max_context_bytes',
                'selected_excerpt_bytes': used_bytes, 'max_context_bytes': options['max_context_bytes'],
                'continuation': {'next_selector_index': index, 'remaining_selectors': len(requests) - index},
                'next_skill_auto_invoked': False,
            }
        seen[key] = len(results)
        results.append(retrieved)
        used_bytes += excerpt_bytes
    incomplete = any(s != 'RETRIEVED' for s in statuses)
    return {
        'schema': 'devflow-context-sources', 'level': 2,
        'status': 'REVIEW_REQUIRED' if incomplete else 'RETRIEVED',
        'trust': 'UNTRUSTED_SOURCE_DATA',
        'sources': results, 'deduplicated': excluded, 'truncated': False,
        'selected_excerpt_bytes': used_bytes, 'max_context_bytes': options['max_context_bytes'],
        'mandatory_context_complete': not incomplete, 'next_skill_auto_invoked': False,
    }


def direct_sources(kit: Path | str, project: Path | str, file: str | None = None,
                   policies: list[str] | tuple[str, ...] = (), ids=(), headings=(),
                   preferences: dict | None = None, symbols=(), sections=(),
                   with_imports: bool = False) -> dict:
    """Direct retrieval supporting --file, repeatable --policy, and multi-file --section file.md#Heading."""
    if sections:
        selectors = []
        for entry in sections:
            if '#' not in entry:
                raise ValueError('Expected --section relative/path.md#Heading')
            path, heading = entry.split('#', 1)
            selectors.append({'path': path, 'heading': heading, 'reason': 'Direct section selector'})
        return retrieve_sources(project, selectors, preferences, with_imports=with_imports)

    if policies:
        if file or symbols:
            raise ValueError('Choose --file or --policy, not both (--symbol requires --file)')
        if not ids and not headings:
            selectors = []
            for name in policies:
                if not isinstance(name, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*\.md', name):
                    raise ValueError('Expected shared Markdown policy filename: ' + str(name))
                selectors.append({'path': 'shared/policies/' + name, 'start_line': 1, 'lines': limits(preferences)['max_excerpt_lines'],
                                  'reason': 'Direct shared policy retrieval'})
        else:
            selectors = []
            for name in policies:
                if not isinstance(name, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*\.md', name):
                    raise ValueError('Expected shared Markdown policy filename: ' + str(name))
                for ident in ids:
                    selectors.append({'path': 'shared/policies/' + name, 'reference': ident, 'reason': 'Direct shared policy ID'})
                for head in headings:
                    selectors.append({'path': 'shared/policies/' + name, 'heading': head, 'reason': 'Direct shared policy heading'})
        result = retrieve_sources(kit, selectors, preferences)
        result['source_scope'] = 'KIT_SHARED_POLICY'
        return result

    if not file:
        raise ValueError('Provide --file, --policy, --section, --work-id/--task-id, --git-diff, or --request')
    selectors = []
    for ident in ids:
        selectors.append({'path': file, 'reference': ident, 'reason': 'Direct ID selector'})
    for head in headings:
        selectors.append({'path': file, 'heading': head, 'reason': 'Direct heading selector'})
    for sym in symbols:
        selectors.append({'path': file, 'symbol': sym, 'reason': 'Direct symbol selector'})
    if not selectors:
        raise ValueError('Provide at least one --id, --heading, or --symbol selector (or omit selectors for raw inspection)')
    return retrieve_sources(project, selectors, preferences, with_imports=with_imports)
