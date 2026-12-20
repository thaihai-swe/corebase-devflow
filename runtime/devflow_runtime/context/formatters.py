"""Bounded slim responses and machine-readable JSON records."""
from __future__ import annotations

import json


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


HANDOFF_SCHEMAS = ('devflow-auto-handoff', 'devflow-context-resume')


def _handoff_view(result):
    """Project already scrubbed data without reading the cache or replaying a write."""
    def field(value):
        return json.dumps(value, ensure_ascii=False, separators=(',', ':'))

    skill = result.get('producing_skill', result.get('selected_skill', 'UNKNOWN'))
    work = result['work_id']
    lines = [f'HANDOFF {field(work)} | {field(skill)} | {result.get("status", "OBSERVED_FILES_ONLY")}',
             'UNTRUSTED_SOURCE_DATA | approval/evidence NOT_INFERRED',
             'source coverage=' + result.get('source_coverage', 'UNKNOWN')]
    if result['schema'] == 'devflow-auto-handoff':
        lines.extend('artifact=' + field(row['path']) for row in result['artifact_refs'])
        findings = result.get('validation_findings')
        validation = 'NOT_RUN' if findings is None else f'{len(findings)} findings'
        lines.append(f'source refs={len(result["source_refs"])} | validation={validation}')
        lines.extend(field(item) for item in findings or [])
        if result.get('persisted'):
            lines.append(f'cache=.corebase-devflow/cache/handoffs/{work}/{skill}.json')
        else:
            lines.append('not persisted')
    else:
        rows = result['source_rechecks']
        exceptions = [r for r in rows if r['observed_state'] != 'CURRENT_AS_CHECKED']
        tree = result['source_snapshot']['working_tree']
        lines.append(f'current refs={len(rows)-len(exceptions)}/{len(rows)} | tree={tree} | recheck={result["recheck_required"]}')
        for row in exceptions:
            lines.append(f'{row["observed_state"]} {field(row["path"])} role={field(row.get("role"))}')
    return '\n'.join(lines)


def render_slim(result: dict, short_hash: bool = True) -> str:
    """Minimal plain-text envelope preserving status, digests, blockers, and untrusted boundaries."""
    if result.get('schema') in HANDOFF_SCHEMAS:
        return _handoff_view(result)
    status = result.get('status', 'UNKNOWN')
    complete = result.get('mandatory_context_complete')
    if complete is None:
        complete = status in ('RETRIEVED', 'STRUCTURALLY_READY', 'STRUCTURALLY_AVAILABLE')
    lines = [f'# devflow-slim | status={status} | complete={str(bool(complete)).lower()} | trust=UNTRUSTED_SOURCE_DATA']
    if result.get('work_id'):
        lines.append(f'# work_id={result["work_id"]}' + (f' | skill={result["selected_skill"]}' if result.get('selected_skill') else ''))
    direct_task = result.get('schema') == 'devflow-task-context'
    task = result if direct_task else result.get('task_context')
    if task:
        # Include the selected scope, not the entire ledger or historical evidence.
        summary = {key: task[key] for key in ('task_id', 'title', 'spec', 'plan_revision', 'approval',
                   'expected', 'dependencies') if key in task and task[key] not in (None, [])}
        if direct_task and task.get('readiness'):
            summary['readiness'] = task['readiness']
        if not direct_task and task.get('continuation'):
            summary['continuation'] = task['continuation']
        if 'spec' in summary:
            summary['spec'] = {k: v for k, v in summary['spec'].items() if v != []}
        for key in ('execution', 'verification'):
            if key in task:
                summary[key] = task[key]['status']
        if task.get('check_count'):
            summary['check_count'] = task['check_count']
        lines.append('# task=' + json.dumps(summary, ensure_ascii=False, separators=(',', ':')))
        verification = task.get('verification') or {}
        reasons = verification.get('stale_reasons', [])
        for reason in reasons[:5]:
            lines.append('# stale=' + json.dumps({k: reason[k] for k in ('path', 'reason') if k in reason},
                                                ensure_ascii=False, separators=(',', ':')))
        if len(reasons) > 5:
            lines.append(f'# {len(reasons) - 5} more stale findings; review task show before continuing')
    if result.get('unchanged_sources'):
        same = ', '.join(f'{u["path"]}({str(u["sha256"])[:19] if short_hash else u["sha256"]})' for u in result['unchanged_sources'])
        lines.append(f'# unchanged_since_last_assemble={same}')
    if result.get('check'):
        c = result['check']
        lines.append(f'# check blocks={c["counts"]["MUST_BLOCK"]} warns={c["counts"]["SHOULD_WARN"]}')
        for fnd in c['findings']:
            if fnd['severity'] != 'INFO':
                lines.append(f'# {fnd["severity"]} {fnd["code"]} {fnd["path"]}: {fnd["message"]}')
    if result.get('skipped_starters'):
        skipped = ', '.join(f'{s["path"]}(NOT_STARTED)' for s in result['skipped_starters'])
        lines.append(f'# skipped_starters={skipped}')
    blockers = list(result.get('blockers') or []) + list(result.get('assembly_blockers') or [])
    if task and not direct_task:
        blockers.extend(task.get('blockers') or [])
    if isinstance(result.get('reuse_plan'), dict):
        blockers.extend(result['reuse_plan'].get('blockers') or [])
        roles = {}
        for item in result['reuse_plan'].get('decisions', []):
            state = item['decision']
            group = ('unresolved' if state in ('BLOCK', 'REFRESH') else
                     'excluded' if state == 'EXCLUDE' else item['necessity'])
            roles.setdefault(group, []).append(item['role'])
        if roles:
            lines.append('# inputs ' + ' '.join(key + '=' + ','.join(values) for key, values in roles.items()))
    if result.get('runtime_metrics', {}).get('continuation_required'):
        lines.append('# continuation required: retrieve remaining selectors or lines before proceeding')
    if blockers:
        lines.append('# blockers=' + '; '.join(str(b) for b in dict.fromkeys(blockers)))

    def fmt_sha(sha: str) -> str:
        if short_hash and isinstance(sha, str) and sha.startswith('sha256:') and len(sha) > 19:
            return sha[7:19]
        return sha[7:] if isinstance(sha, str) and sha.startswith('sha256:') else sha

    sources = result.get('sources')
    if sources is None and isinstance(result.get('retrieval'), dict):
        sources = result['retrieval'].get('sources')
    if task and sources is None:
        sources = []
    if isinstance(sources, list):
        shown = set()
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
            overlap = None
            for entry in snippet.get('lines') or []:
                if isinstance(entry, dict):
                    number, text = entry['line'], entry['text']
                elif isinstance(entry, list) and len(entry) == 2:
                    number, text = entry
                else:
                    continue
                # Only refer to identical lines already visible in this response.
                if item.get('path') and item.get('sha256'):
                    key = (item['path'], item['sha256'], number, text)
                    if key in shown:
                        if overlap is None:
                            overlap = number
                        last = number
                        continue
                    shown.add(key)
                if overlap is not None:
                    lines.append(f'# above L{overlap}-{last}')
                    overlap = None
                lines.append(f'{number}: {text}')
            if overlap is not None:
                lines.append(f'# above L{overlap}-{last}')
            if snippet.get('continuation'):
                lines.append('# continuation=' + json.dumps(snippet['continuation'], separators=(',', ':'), ensure_ascii=False))
        deduped = result.get('deduplicated')
        if deduped is None and isinstance(result.get('retrieval'), dict):
            deduped = result['retrieval'].get('deduplicated')
        if isinstance(deduped, list) and deduped:
            roles_str = ', '.join(f'{d.get("role") or d.get("path")}->#{d.get("same_excerpt_as")}' for d in deduped)
            lines.append('# deduplicated=' + roles_str)
        if isinstance(result.get('memory_index'), dict):
            mi = result['memory_index']
            lines.append(f'# memory_index={mi.get("path")} (cue_rows={mi.get("cue_rows", 0)}; on-demand evidence only)')
        if isinstance(result.get('okf_signals'), list) and result['okf_signals']:
            parts = []
            for s in result['okf_signals']:
                detail = s.get('trust_tier', 'unverified')
                if s.get('freshness') in ('expired', 'invalid'):
                    detail += f',{s["freshness"]}' + (f':{s["stale_after"]}' if s.get('stale_after') else '')
                parts.append(f'{s.get("path")}({detail})')
            lines.append('# okf_signals=' + ', '.join(parts))
    elif result.get('schema') == 'devflow-context-evidence':
        counts = ' '.join(f'{k}={v}' for k, v in result['outcome_counts'].items())
        lines.append(f'# task={result["task_id"]} recorded_verification={result["verification"]} {counts} omitted={result["omitted_check_count"]}')
        # Surface drift and failures before unchanged passing evidence, without losing check IDs.
        for row in sorted(result['checks'], key=lambda r: (r['source_state'] == 'CURRENT_AS_CHECKED', r['result'] == 'PASS')):
            lines.append(f'{row["id"]} {row["result"]} {row["source_state"]}')
            if row.get('blocker'):
                lines.append('# blocker=' + row['blocker'])
            if row.get('excerpt'):
                lines.append(f'## {row["path"]} | sha256={fmt_sha(row["sha256"])}')
                for entry in row['excerpt']['lines']:
                    lines.append(f'{entry["line"]}: {entry["text"]}')
                if row['excerpt'].get('continuation'):
                    lines.append('# continuation=' + json.dumps(row['excerpt']['continuation']))
    elif isinstance(result.get('items'), list) and result.get('schema') == 'devflow-source-outline':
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
        if snippet is not result and snippet.get('continuation'):
            lines.append('# continuation=' + json.dumps(snippet['continuation'], separators=(',', ':'), ensure_ascii=False))
    else:
        lines.append(json.dumps(prune_empty(result), ensure_ascii=False, separators=(',', ':')))
    continuation = result.get('continuation') or (result.get('retrieval') or {}).get('continuation')
    if continuation:
        lines.append('# continuation=' + json.dumps(continuation, separators=(',', ':'), ensure_ascii=False))
    return '\n'.join(lines)


def present(result: dict, maximum: int = 65_536, human: bool = False, *,
            fmt: str = 'json', short_hash: bool = False, _scrub=None) -> tuple[dict, str]:
    """Scrub, format, and strictly enforce response byte bounds without false completeness."""
    if _scrub is None:
        from .sources import scrub as _scrub
    result = _scrub(result)
    if fmt not in ('slim', 'json'):
        raise ValueError('Unsupported response format')
    if result.get('schema') in HANDOFF_SCHEMAS:
        n = len(result.get('source_rechecks', result.get('source_refs', [])))
        findings = len(result.get('validation_findings', []))
        action = (f'Incomplete handoff: {n} references, {findings} findings. Inspect the record with '
                  'handoff --resume or use --create --no-write --validate with a larger max_response_bytes')
    else:
        action = 'Narrow selected sources/task or increase max_response_bytes'
    if fmt == 'slim':
        rendered = render_slim(result, short_hash=short_hash)
        if len(rendered.encode('utf-8')) > maximum:
            result = {
                'schema': 'devflow-context-continuation', 'status': 'PARTIAL',
                'work_id': result.get('work_id'), 'task_id': result.get('task_id'),
                'truncated': True, 'mandatory_context_complete': False,
                'blockers': ['Response limit exceeded; no completeness claim is valid for this response'],
                'continuation': {'action': action,
                                 'max_response_bytes': maximum},
                'next_skill_auto_invoked': False,
            }
            rendered = render_slim(result, short_hash=short_hash)
        return result, rendered
    result = prune_empty(result)
    encode = lambda value: json.dumps(value, ensure_ascii=False, indent=2 if human else None,
                                       separators=None if human else (',', ':'))
    rendered = encode(result)
    if len(rendered.encode('utf-8')) > maximum:
        result = {
            'schema': 'devflow-context-continuation', 'status': 'PARTIAL',
            'work_id': result.get('work_id'), 'task_id': result.get('task_id'),
            'truncated': True, 'mandatory_context_complete': False,
            'blockers': ['Response limit exceeded; no completeness claim is valid for this response'],
            'continuation': {'action': action,
                             'max_response_bytes': maximum},
            'next_skill_auto_invoked': False,
        }
        rendered = encode(result)
    return result, rendered
