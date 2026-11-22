"""Read-only, explicitly selected DevFlow context planning, symbol lookup and resume preflight.

This helper never invokes a skill, reads arbitrary network resources, changes project files,
claims semantic correctness, or performs model-context compaction. Python 3.9+.
Task projections use the existing uv-managed YAML dependency.
"""
from __future__ import annotations

import sys
from pathlib import Path
_runtime_home = Path(__file__).resolve().parent.parent
for _folder in (_runtime_home, _runtime_home / 'validators', _runtime_home / 'context_harness'):
    sys.path.insert(0, str(_folder))
import argparse
import hashlib
import json
import re

# Read-only installed helpers must not create __pycache__ on importing validators.
sys.dont_write_bytecode = True

def kit_root():
    runtime = Path(__file__).resolve().parent.parent
    return runtime.parent if runtime.name == 'runtime' else runtime


def runtime_project_root():
    here = Path(__file__).resolve()
    if here.parent.name == 'context_harness' and here.parent.parent.name == '.corebase-devflow':
        return here.parent.parent.parent
    return Path.cwd()

from common import IDENTIFIER, document_status, document_placeholders, markdown_has_content
WORK_ID = re.compile('^' + IDENTIFIER + '$')
from context_sources import (MAX_SOURCE_BYTES, MAX_EVIDENCE_BYTES,
    READABLE_SUFFIX, safe_file, inspect_excerpt, inspect_symbol, reference, heading_excerpt,
    limits, present, git_snapshot, instruction_paths, _inspect_symbol, _reference, _source_reader, excerpt)
from context_tasks import task_context, evidence_context, task_selection, _task_context, _evidence_context

from check_contracts import load_contract
from context_index import index_sources
from context_reuse import reuse_plan
from context_handoff_auto import create_handoff, auto_reuse, prompt_layout


def plan(kit, project, skill, work_id, request):
    """Build an honest context decision record from explicit bindings; no repository-wide scan."""
    if not isinstance(work_id,str) or not WORK_ID.fullmatch(work_id): raise ValueError('Invalid work ID')
    if not isinstance(request,dict): raise ValueError('Context request must be an object')
    unknown=set(request)-{'objective','bindings','excluded_candidates','semantic_tools_available','scope_paths','task_id','limits','retrievals'}
    if unknown: raise ValueError('Unknown request fields: '+', '.join(sorted(unknown)))
    options = limits(request.get('limits'))
    read = _source_reader(project)
    contract=load_contract(kit,skill)
    selection = task_selection(project, work_id, request['task_id']) if request.get('task_id') is not None else None
    task = _task_context(project, work_id, request['task_id'], options, _selection=selection, _read=read) if selection is not None else None
    objective=request.get('objective','')
    if not isinstance(objective,str) or not objective.strip(): raise ValueError('Explicit task objective required')
    bindings=dict(request.get('bindings',{})) if isinstance(request.get('bindings',{}),dict) else request.get('bindings')
    if not isinstance(bindings,dict): raise ValueError('bindings must map input IDs to local source paths')
    declared={i['id']:i for i in contract['inputs']}
    if set(bindings)-set(declared): raise ValueError('Undeclared input binding: '+repr(sorted(set(bindings)-set(declared))))
    if task and task.get('task_snapshot'):
        known = {'implementation_tasks': task['task_snapshot']['path'], 'existing_plan': task['task_snapshot']['path']}
        source_roles = {'requirements': ('work_requirements', 'acceptance_criteria'),
                        'tests': ('planned_tests', 'test_specification')}
        for source in task.get('material_sources', []):
            for role in source_roles.get(source['role'], ()):
                known[role] = source['path']
        for role, path in known.items():
            if role in declared and role not in bindings:
                bindings[role] = {'paths': [path], 'applicable': True,
                                  'reason': 'Canonical selected task source and current plan revision'}
    if 'quality_gates' in declared and 'quality_gates' not in bindings:
        locator = 'docs/project/quality-gates.json'
        configured = safe_file(project, locator, False).is_file()
        bindings['quality_gates'] = {'paths': [locator] if configured else [], 'applicable': configured,
            'reason': 'Conventional project gate configuration exists' if configured else 'No conventional gate configuration; bind any alternate governing configuration explicitly'}
    source_roles_by_id = {s['input_id']: s for s in contract.get('context', {}).get('source_roles', [])}
    decision=[]; blockers=[]; required_roles=[]; selected=set()
    for entry in contract['inputs']:
        role=entry['id']; necessity=entry['necessity']; spec=bindings.get(role)
        strategy=source_roles_by_id.get(role,{}).get('retrieval','explicit_reference')
        applicability='REQUIRED' if necessity=='required' else 'UNKNOWN' if necessity=='conditional' else 'OPTIONAL'
        if spec is not None and (not isinstance(spec,dict) or set(spec)-{'paths','applicable','reason'}):
            raise ValueError('Input binding must contain paths, applicable and/or reason')
        spec=spec or {}
        applicable=spec.get('applicable')
        if applicable is not None and type(applicable) is not bool: raise ValueError('applicable must be boolean')
        if necessity=='required' and applicable is False: raise ValueError('Required input cannot be disabled: '+role)
        if necessity=='conditional':
            if applicable is True: applicability='REQUIRED'
            elif applicable is False: applicability='NOT_APPLICABLE'
        if necessity=='optional' and applicable is True: applicability='SELECTED'
        if necessity=='optional' and applicable is False: applicability='NOT_APPLICABLE'
        if entry['source']=='user' and not spec and applicability=='REQUIRED':
            decision.append({'role':role,'necessity':necessity,'applicability':applicability,
                'state':'RESOLVED','retrieval':'user_request',
                'reason':'Explicit user task objective (not an authorization or approval)',
                'sources':[{'path':'user-request','revision_or_digest':'UNKNOWN','status':'UNKNOWN'}],
                'findings':[]})
            required_roles.append(role)
            continue
        paths=spec.get('paths',[])
        if not isinstance(paths,list) or any(not isinstance(x,str) for x in paths): raise ValueError('paths must be strings')
        if len(paths)>32: raise ValueError('Too many source paths for '+role)
        reason=spec.get('reason','')
        if not isinstance(reason,str): raise ValueError('reason must be a string')
        selected_paths=[]; errors=[]
        for locator in ([] if applicability=='NOT_APPLICABLE' else paths):
            try:
                maximum = 2_000_000 if task and locator == task.get('task_snapshot',{}).get('path') else MAX_EVIDENCE_BYTES if (entry['id'] == 'actual_execution_evidence' or Path(locator).suffix.lower() == '.log') else MAX_SOURCE_BYTES
                content, digest = read(locator, maximum)
                selected_paths.append({'path':locator,'revision_or_digest':digest,'status':'CURRENT_AS_CHECKED'})
                selected.add(locator)
                if Path(locator).suffix.lower() == '.md' and (document_status(content) in ('NOT_STARTED', 'STARTER') or not markdown_has_content(content)):
                    errors.append(locator + ': unfinished or empty document cannot resolve an engineering source role')
            except (ValueError,OSError) as exc:
                errors.append(str(exc))
        if applicability=='NOT_APPLICABLE':
            if paths: errors.append('Not-applicable input must not select sources')
            state='NOT_APPLICABLE'
        elif selected_paths and not errors and (applicability!='UNKNOWN'):
            state='RESOLVED'
        elif selected_paths and not errors and applicability=='UNKNOWN':
            state='UNKNOWN'; errors.append('Conditional input applicability not established')
        else:
            state='MISSING' if not selected_paths else 'UNKNOWN'
            if applicability=='UNKNOWN': errors.append('Conditional applicability unknown')
        if errors and (paths or applicability=='SELECTED'):
            blockers.append(role+': explicitly bound context cannot be verified: '+ ' / '.join(errors))
        if applicability=='REQUIRED': required_roles.append(role)
        if applicability=='REQUIRED' and state!='RESOLVED': blockers.append(role+': '+(' / '.join(errors) if errors else 'missing required binding'))
        if necessity=='conditional' and applicability=='UNKNOWN': blockers.append(role+': conditional applicability unresolved')
        decision.append({'role':role,'necessity':necessity,'applicability':applicability,'state':state,
                         'retrieval':strategy,'reason':reason or ('Source required by selected skill contract' if applicability=='REQUIRED' else 'Not selected without applicable task evidence'),
                         'sources':selected_paths,'findings':errors})
    excluded=request.get('excluded_candidates',[])
    if not isinstance(excluded,list) or len(excluded)>100: raise ValueError('Invalid excluded_candidates')
    verified_excluded=[]
    for entry in excluded:
        if not isinstance(entry,dict) or set(entry)!={'path','reason'} or not isinstance(entry['reason'],str) or not entry['reason'].strip():
            raise ValueError('Excluded candidate requires path and rationale')
        safe_file(project,entry['path'],must_exist=False)
        if entry['path'] in selected: raise ValueError('Cannot include and exclude same context source')
        verified_excluded.append(entry)
    scopes=request.get('scope_paths',[])
    if not isinstance(scopes,list) or len(scopes)>30: raise ValueError('Invalid scope_paths')
    for path in scopes:
        safe_file(project,path,must_exist=False)
    semantic=request.get('semantic_tools_available',False)
    if type(semantic) is not bool: raise ValueError('semantic_tools_available must be boolean')
    result = {'schema':'devflow-context-plan-v1','work_id':work_id,'selected_skill':skill,
            'objective':objective,'contract_digest':'sha256:'+hashlib.sha256(json.dumps(contract,sort_keys=True).encode()).hexdigest(),'context_assurance':{
               'coverage_status':'BLOCKED' if blockers else 'READY_AS_DECLARED',
               'required_source_roles':required_roles,'source_decisions':decision,
               'excluded_candidates':verified_excluded,'blocking_questions':blockers,
               'note':'READY_AS_DECLARED confirms paths/digests and declared input completeness only, not semantic sufficiency, approval, or reading.'},
            'retrieval_capabilities':{'semantic_tools_available':semantic,
               'preferred_strategy':'semantic-symbol-query' if semantic else 'scoped-text-or-AST-fallback',
               'scope_paths':scopes},'source_snapshot':task['source_snapshot'] if task and 'source_snapshot' in task else git_snapshot(project),
            'next_skill_auto_invoked':False}
    # Every selected mandatory source receives an immediate bounded retrieval.
    # Explicit selectors refine a bound role; they cannot authorize another file.
    retrievals = request.get('retrievals', [])
    if not isinstance(retrievals, list) or len(retrievals) > 128:
        raise ValueError('Invalid retrievals')
    for item in retrievals:
        if not isinstance(item, dict) or item.get('role') not in declared:
            raise ValueError('Retrieval requires a declared source role')
        if item.get('path') not in bindings.get(item['role'], {}).get('paths', []):
            raise ValueError('Retrieval path is not explicitly bound to its source role')
    selectors = list(retrievals)
    deep_evidence = []
    for item in decision:
        for source in item['sources']:
            locator = source['path']
            if locator == 'user-request':
                continue
            if (Path(locator).suffix.lower() == '.log' or item['role'] == 'actual_execution_evidence') and not any(s.get('path') == locator for s in retrievals):
                deep_evidence.append(dict(source, role=item['role'], reason='Evidence summary first; detailed content requires explicit retrieval'))
                continue
            if task and locator == task.get('task_snapshot', {}).get('path'):
                continue  # Never expose the full multi-task plan as an engineering excerpt.
            if not any(s.get('path') == locator and s.get('role') == item['role'] for s in selectors):
                selectors.append({'path': locator, 'role': item['role'], 'reason': item['reason']})
    if task:
        for source in task.get('material_sources', []):
            ids = task.get('spec', {}).get('ac' if source['role'] == 'requirements' else 'tests' if source['role'] == 'tests' else '', [])
            for identifier in ids:
                if not any(s.get('path') == source['path'] and s.get('reference') == identifier for s in selectors):
                    selectors.append({'path': source['path'], 'reference': identifier, 'role': source['role'],
                                      'reason': 'Required definition referenced by selected task specification'})
        for source in task.get('material_sources', []):
            if source['role'] == 'project_instructions' and not any(s['path'] == source['path'] for s in selectors):
                selectors.append({'path': source['path'], 'role': 'project_instructions',
                                  'reason': 'Applicable project instructions for the selected target scope'})
        result['task_context'] = task
        result['task_id'] = request['task_id']
        if 'task_snapshot' in task:
            result['task_snapshot'] = task['task_snapshot']
        if task.get('status') == 'REVIEW_REQUIRED' or task.get('truncated'):
            blockers.append('Selected task lookup requires review or continuation')
    for path in instruction_paths(project, scopes):
        if not any(s['path'] == path for s in selectors):
            selectors.append({'path': path, 'role': 'project_instructions',
                              'reason': 'Applicable instructions for explicit work scope'})
    selectors = [s for s in selectors if 'reference' in s or 'heading' in s or 'symbol' in s or
                 not any(other.get('path') == s['path'] and ('reference' in other or 'heading' in other) for other in selectors)]
    material = [dict(source, role=item['role']) for item in decision for source in item['sources']]
    if task:
        material.extend(task.get('material_sources', []))
    for selector in selectors:
        if selector.get('role') == 'project_instructions' and not any(v['path'] == selector['path'] for v in material):
            _, digest = read(selector['path'])
            material.append({'path': selector['path'], 'role': 'project_instructions', 'revision_or_digest': digest, 'status': 'CURRENT_AS_CHECKED'})
    result['material_sources'] = list({(v['path'], v.get('role')): v for v in material}.values())
    engineering = _retrieve_sources(project, selectors, options, _read=read)
    if deep_evidence:
        result['deep_evidence_refs'] = deep_evidence
        if task and task.get('task_snapshot'):
            result['execution_evidence_summary'] = _evidence_context(project, work_id, task['task_id'], preferences=options, _selection=selection, _read=read)
    result.update(engineering_context=engineering, limits=options,
                  status='REVIEW_REQUIRED' if blockers or engineering['status'] != 'RETRIEVED' else 'STRUCTURALLY_READY',
                  semantic_sufficiency='NOT_EVALUATED',
                  next_retrieval_action='Resolve blockers/continuations before relying on context' if blockers or engineering['status'] != 'RETRIEVED' else 'Review retrieved sources; expand only for a named unresolved dependency')
    if deep_evidence and result.get('execution_evidence_summary',{}).get('status','REVIEW_REQUIRED') != 'RETRIEVED':
        result['status'] = 'REVIEW_REQUIRED'
    if deep_evidence:
        result['next_retrieval_action'] = 'Review execution summaries; open only relevant check evidence for independent assessment'
    # Path coverage is distinct from retrieval completeness and engineering authorization.
    if blockers:
        result['context_assurance']['coverage_status'] = 'BLOCKED'
    return result



def retrieve_sources(project, requests, preferences=None):
    return _retrieve_sources(project, requests, preferences)


def _retrieve_sources(project, requests, preferences=None, _read=None):
    options = limits(preferences)
    read = _read or _source_reader(project)
    if not isinstance(requests, list) or len(requests) > 128:
        raise ValueError('sources/retrievals must be an array of at most 128 explicit selectors')
    results, excluded, seen, statuses = [], [], {}, []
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
                retrieved = heading_excerpt(project, locator, request['heading'], count, _read=read)
            elif 'reference' in request:
                retrieved = _reference(project, locator, request['reference'], count, _read=read)
            elif 'symbol' in request:
                retrieved = _inspect_symbol(project, locator, request['symbol'], excerpt_lines=count, _read=read)
            else:
                source_content, digest = read(locator)
                retrieved = excerpt(source_content, locator, digest, request.get('start_line', 1), count)
        except FileNotFoundError:
            retrieved = {'status': 'MISSING', 'path': locator}
        except (OSError, ValueError) as exc:
            retrieved = {'status': 'MISSING' if not safe_file(project, locator, False).is_file() else 'UNSUPPORTED',
                         'path': locator, 'blocker': str(exc)}
        if Path(locator).suffix.lower() == '.md' and retrieved.get('sha256') and retrieved.get('status') in ('RETRIEVED','PARTIAL'):
            content = source_content if source_content is not None else read(locator)[0]
            status = document_status(content)
            if status:
                retrieved['document_status'] = status
            snippet = retrieved.get('excerpt') or retrieved
            selected_text = '\n'.join(v['text'] for v in snippet.get('lines', []))
            if status in ('NOT_STARTED', 'STARTER') or not markdown_has_content(content) or document_placeholders(selected_text) or (snippet.get('lines') is not None and not markdown_has_content(selected_text)):
                retrieved.update(status='REVIEW_REQUIRED',
                                 blocker='Unfinished document, empty section or selected template placeholders; required information remains unresolved')
                if status in ('NOT_STARTED', 'STARTER') and not any(k in request for k in ('reference', 'heading', 'symbol', 'start_line', 'lines')):
                    # Keep status and provenance, without dumping unselected template guidance.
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
        statuses.append(retrieved.get('status'))
        snippet = retrieved.get('excerpt') or retrieved
        key = (locator, actual, request.get('reference'), request.get('heading'), request.get('symbol'),
               retrieved.get('status'), retrieved.get('source_state'), retrieved.get('reuse_reference'),
               tuple((v['line'], v['text']) for v in snippet['lines'])) if snippet.get('lines') else None
        covered = seen.get(key) if key is not None else None
        if covered is None and 'reference' not in request and 'heading' not in request and 'symbol' not in request and not snippet.get('long_lines_clipped') and retrieved.get('status') in ('RETRIEVED', 'PARTIAL'):
            for position, prior in enumerate(results):
                # Merge only unclipped raw ranges from the same observed revision.
                # Reference/symbol boundaries and review states remain independent.
                if (prior.get('path') != locator or prior.get('sha256') != retrieved.get('sha256')
                        or 'lines' not in prior or prior.get('long_lines_clipped')
                        or any(prior.get(k) != retrieved.get(k) for k in ('status', 'source_state', 'reuse_reference'))):
                    continue
                old = {v['line']: v['text'] for v in prior['lines']}
                new = {v['line']: v['text'] for v in snippet.get('lines', [])}
                overlap = old.keys() & new.keys()
                if not overlap or any(old[n] != new[n] for n in overlap):
                    continue
                combined = dict(old); combined.update(new)
                union = [dict(line=n, text=t) for n, t in sorted(combined.items())]
                if len(union) > options['max_excerpt_lines'] or len(json.dumps(union, ensure_ascii=False).encode('utf-8')) > 8192:
                    continue
                # A merged excerpt must obey the same aggregate budget as a new one.
                other_bytes = sum(len(json.dumps((v.get('excerpt') or v).get('lines', []), ensure_ascii=False).encode('utf-8'))
                                  for i, v in enumerate(results) if i != position)
                if other_bytes + len(json.dumps(union, ensure_ascii=False).encode('utf-8')) > options['max_context_bytes']:
                    continue
                next_line = union[-1]['line'] + 1
                continuation = {'path': locator, 'start_line': next_line} if next_line <= prior['total_lines'] else None
                prior.update(start_line=union[0]['line'], lines=union, continuation=continuation,
                             truncated=continuation is not None, status='PARTIAL' if continuation else 'RETRIEVED')
                covered = position
                break
        if covered is not None:
            span = snippet.get('lines', [])
            identity = request.get('reference', request.get('heading', request.get('symbol', 'lines ' + str(span[0]['line']) + '-' + str(span[-1]['line']))))
            excluded.append({'selector': index, 'same_excerpt_as': covered, 'path': locator,
                             'sha256': actual, 'status': retrieved['status'], 'source_state': retrieved.get('source_state'),
                             'blocker': retrieved.get('blocker'), 'continuation': (retrieved.get('excerpt') or retrieved).get('continuation'),
                             'role': request.get('role'), 'reason': str(identity) + ': ' + request['reason']})
        else:
            # Enforce an excerpt-content byte ceiling; no silent clipping or false completeness.
            content_bytes = sum(len(json.dumps((v.get('excerpt') or v).get('lines', []), ensure_ascii=False).encode('utf-8')) for v in results)
            new_bytes = len(json.dumps(snippet.get('lines', []), ensure_ascii=False).encode('utf-8'))
            if content_bytes + new_bytes > options['max_context_bytes']:
                return {'schema': 'devflow-context-sources-v1', 'status':'PARTIAL', 'level':2,
                        'sources':results, 'deduplicated':excluded, 'truncated':True,
                        'continuation':{'selector_offset':index, 'remaining':len(requests)-index,
                                        'reason':'max_context_bytes exceeded; narrow selectors or request next batch'},
                        'mandatory_context_complete':False, 'semantic_sufficiency':'NOT_EVALUATED',
                        'selected_excerpt_bytes':content_bytes, 'max_context_bytes':options['max_context_bytes']}
            if len(results) >= options['max_sources']:
                return {'status': 'PARTIAL', 'level': 2, 'sources': results, 'deduplicated': excluded,
                        'truncated': True, 'continuation': {'selector_offset': index, 'remaining': len(requests) - index},
                        'mandatory_context_complete': False}
            if key is not None:
                seen[key] = len(results)
            results.append(retrieved)
    complete = all(state == 'RETRIEVED' for state in statuses)
    return {'schema': 'devflow-context-sources-v1', 'status': 'RETRIEVED' if complete else 'REVIEW_REQUIRED',
            'level': 2, 'sources': results, 'deduplicated': excluded, 'truncated': False,
            'mandatory_context_complete': complete, 'semantic_sufficiency': 'NOT_EVALUATED',
            'max_context_bytes': options['max_context_bytes'],
            'selected_excerpt_bytes': sum(len(json.dumps((v.get('excerpt') or v).get('lines', []), ensure_ascii=False).encode('utf-8')) for v in results)}


def resume(project, record, kit=None):
    """Recheck canonical selected task state and material fingerprints without mutation."""
    if not isinstance(record, dict):
        raise ValueError('Record must be an object')
    if 'context_assurance' in record:
        entries = [dict(s, role=d['role'], digest=s.get('revision_or_digest', 'UNKNOWN'))
                   for d in record['context_assurance'].get('source_decisions', []) for s in d.get('sources', [])]
    else:
        raw_sources = record.get('material_sources', record.get('sources', []))
        if not raw_sources and record.get('path') and record.get('sha256'):
            raw_sources = [record]
        entries = []
        for source in raw_sources:
            digest = source.get('revision_or_digest', source.get('sha256', 'UNKNOWN'))
            if isinstance(digest, str) and re.fullmatch(r'[a-f0-9]{64}', digest):
                digest = 'sha256:' + digest
            entries.append(dict(source, path=source.get('path_or_uri', source.get('path', source.get('source'))), digest=digest))
    if 'context_assurance' in record:
        entries.extend(dict(s, digest=s.get('revision_or_digest', 'UNKNOWN')) for s in record.get('material_sources', []))
    if len(entries) > 1024:
        raise ValueError('Too many resume source references')
    task_snapshot = record.get('task_snapshot')
    task_recheck = None
    projection_unchanged = False
    read = _source_reader(project)
    snapshot = None
    if task_snapshot is not None:
        if not isinstance(task_snapshot, dict) or set(task_snapshot) != {'path', 'task_id', 'plan_revision', 'fingerprint'}:
            raise ValueError('Invalid selected task snapshot')
        safe_file(project, task_snapshot['path'], False)
        current = _task_context(project, record.get('work_id'), task_snapshot['task_id'], _read=read, _snapshot=git_snapshot)
        snapshot = current.get('source_snapshot')
        actual = current.get('task_snapshot', {})
        if actual and actual['path'] != task_snapshot['path']:
            raise ValueError('Task snapshot path differs from canonical selected work')
        projection_unchanged = actual.get('fingerprint') == task_snapshot['fingerprint']
        task_recheck = {'task_id': task_snapshot['task_id'], 'state': 'CURRENT_AS_CHECKED' if projection_unchanged else 'CHANGED',
                        'previous_plan_revision': task_snapshot['plan_revision'], 'plan_revision': actual.get('plan_revision'),
                        'verification': current.get('verification'), 'execution': current.get('execution'),
                        'check_count': current.get('check_count'), 'blockers': current.get('blockers', [])}
    grouped = {}
    for item in entries:
        if not isinstance(item, dict) or not isinstance(item.get('path'), str):
            raise ValueError('Invalid resume source reference')
        grouped.setdefault(item['path'], []).append(item)
    results, reused = [], []
    for path, references in grouped.items():
        item = references[0]
        path, digest = item['path'], item.get('digest', 'UNKNOWN')
        state, actual = 'UNKNOWN', 'UNKNOWN'
        previous_states = [v.get('observed_state', v.get('source_state', v.get('status', 'UNKNOWN'))) for v in references]
        try:
            maximum = 2_000_000 if task_snapshot and path == task_snapshot['path'] else MAX_EVIDENCE_BYTES if item.get('role') == 'execution_evidence' else MAX_SOURCE_BYTES
            _, actual = read(path, maximum)
            if isinstance(digest, str) and re.fullmatch(r'sha256:[a-f0-9]{64}', digest):
                state = 'CURRENT_AS_CHECKED' if digest == actual else 'CHANGED'
            if any(v.get('digest', 'UNKNOWN') != digest for v in references):
                state = 'UNKNOWN'
            if 'SUPERSEDED' in previous_states:
                state = 'SUPERSEDED'
            if 'CONFLICTED' in previous_states:
                state = 'CONFLICTED'
        except (ValueError, OSError):
            state = 'MISSING' if not safe_file(project, path, False).is_file() else 'UNKNOWN'
        impact = 'UNKNOWN'
        if task_snapshot and path == task_snapshot['path'] and projection_unchanged:
            impact = 'SELECTED_TASK_PROJECTION_UNCHANGED'
        if state == 'CURRENT_AS_CHECKED':
            reused.append(path)
        results.append({'path': path, 'role': item.get('role'), 'observed_state': state,
                        'previous_digest': digest, 'revision_or_digest': actual, 'dependency_impact': impact})
    contract_changed = False
    if record.get('contract_digest'):
        contract = load_contract(kit or kit_root(), record.get('selected_skill', record.get('producing_skill')))
        contract_changed = record['contract_digest'] != 'sha256:' + hashlib.sha256(json.dumps(contract,sort_keys=True).encode()).hexdigest()
    snapshot = snapshot if snapshot is not None else git_snapshot(project)
    previous_tree = record.get('source_snapshot', {})
    revision_changed = isinstance(previous_tree, dict) and previous_tree.get('revision') not in (snapshot['revision'], None)
    material_changed = any(r['observed_state'] != 'CURRENT_AS_CHECKED' and r['dependency_impact'] != 'SELECTED_TASK_PROJECTION_UNCHANGED' for r in results)
    task_changed = task_recheck is not None and (task_recheck['state'] != 'CURRENT_AS_CHECKED' or task_recheck['verification'].get('status') == 'stale')
    recheck = material_changed or task_changed or contract_changed or not results or snapshot['working_tree'] != 'CLEAN' or revision_changed or record.get('status') in ('PARTIAL','MISSING','AMBIGUOUS','BLOCKED','REVIEW_REQUIRED','STALE','UNSUPPORTED')
    return {'schema': 'devflow-context-resume-v1', 'work_id': record.get('work_id', 'UNKNOWN'),
            'selected_skill': record.get('selected_skill', record.get('producing_skill', 'UNKNOWN')),
            'task_id': record.get('task_id', task_snapshot.get('task_id') if task_snapshot else None),
            'source_rechecks': results, 'reusable_source_refs': reused, 'source_snapshot': snapshot,
            'task_recheck': task_recheck, 'contract_changed': contract_changed, 'revision_changed': revision_changed, 'recheck_required': recheck,
            'status': 'REVIEW_REQUIRED' if recheck else 'LOCALLY_FRESH_AS_CHECKED',
            'dependency_impact': 'UNKNOWN' if material_changed or revision_changed else 'NO_MATERIAL_FINGERPRINT_CHANGE_OBSERVED',
            'next_retrieval_action': 'Reconcile changed/missing sources and unknown dependency impact' if recheck else 'Reuse applicable source references already accessible in host context',
            'note': 'Matching fingerprints do not prove applicability, semantic consistency, authorization or host cache availability.'}


from common import bounded_json


def context_metrics(project, selection):
    """Measure declared source excerpts only. Input-token values remain NOT_MEASURED unless explicitly supplied."""
    if not isinstance(selection, dict) or set(selection)-{'excerpts','required_source_count','required_resolved_count','host_telemetry','events'}:
        raise ValueError('Unknown context selection fields')
    excerpts = selection.get('excerpts', [])
    if not isinstance(excerpts,list) or len(excerpts)>32:
        raise ValueError('Maximum 32 selected excerpts')
    collected=[]; total=0; sources=set()
    read = _source_reader(project)
    split_sources = {}
    for item in excerpts:
        if not isinstance(item,dict) or set(item)!={'path','start_line','end_line'}:
            raise ValueError('Excerpt must declare path, start_line and end_line')
        first,last=item['start_line'],item['end_line']
        if type(first) is not int or type(last) is not int or not 1<=first<=last or last-first>=80:
            raise ValueError('Invalid measured excerpt range')
        source=safe_file(project,item['path'])
        if source.suffix.lower() not in READABLE_SUFFIX or source.stat().st_size>512000:
            raise ValueError('Unsupported measured source')
        content, digest = read(item['path'])
        key = (item['path'], digest)
        if key not in split_sources:
            split_sources[key] = content.splitlines(keepends=True)
        lines = split_sources[key]
        if last>len(lines): raise ValueError('Excerpt exceeds end of source')
        excerpt=''.join(lines[first-1:last]); data=excerpt.encode('utf-8')
        total+=len(data)
        if total>65536:raise ValueError('Measured excerpts exceed 64 KiB')
        collected.append(excerpt);sources.add(item['path'])
    required=selection.get('required_source_count',0)
    resolved=selection.get('required_resolved_count',0)
    if any(type(v) is not int or v<0 for v in (required,resolved)) or resolved>required:
        raise ValueError('Invalid required source coverage counts')
    telemetry = selection.get('host_telemetry')
    detailed = {'cache_write_tokens', 'cache_accounting', 'provider_id', 'host_id', 'accepted_tasks'}
    if telemetry is not None:
        allowed = {'model_id', 'input_tokens', 'output_tokens', 'cached_tokens', 'origin',
                   'actual_cost', 'currency', 'completed_tasks'} | detailed
        if not isinstance(telemetry, dict) or set(telemetry) - allowed or not {'model_id', 'input_tokens'}.issubset(telemetry):
            raise ValueError('Host telemetry requires explicit model_id and input_tokens')
        if not isinstance(telemetry['model_id'], str) or not telemetry['model_id'].strip() or telemetry.get('origin', 'host-telemetry') != 'host-telemetry':
            raise ValueError('Estimated tokens cannot be supplied as host telemetry')
        for key in ('input_tokens', 'output_tokens', 'cached_tokens', 'completed_tasks', 'cache_write_tokens', 'accepted_tasks'):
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
            import math
            cost = telemetry['actual_cost']
            if type(cost) not in (int, float) or not math.isfinite(cost) or cost < 0 or not re.fullmatch(r'[A-Z]{3}', str(telemetry.get('currency', ''))) or telemetry.get('completed_tasks', 0) < 1:
                raise ValueError('Actual cost requires finite observed cost, currency and completed_tasks')
    events = selection.get('events', [])
    kinds = ('excluded_optional_source', 'expansion', 'stale_source', 'unresolved_blocker')
    if not isinstance(events, list) or len(events) > 1024 or any(not isinstance(e, str) or e not in kinds for e in events):
        raise ValueError('Invalid recorded retrieval events')
    telemetry = telemetry or {}
    result = {'selected_source_count': len(sources), 'retrieved_excerpt_count': len(collected),
            'selected_excerpt_chars': sum(map(len, collected)), 'selected_excerpt_bytes': total,
            'duplicate_excerpt_count': len(collected) - len(set(collected)),
            'required_source_count': required, 'required_resolved_count': resolved,
            'coverage_origin': 'caller-declared-counts',
            'excluded_optional_source_count': events.count('excluded_optional_source'),
            'context_expansion_count': events.count('expansion'), 'stale_source_detection_count': events.count('stale_source'),
            'unresolved_context_blocker_count': events.count('unresolved_blocker'), 'event_origin': 'caller-recorded-events',
            'host_reported_input_tokens': telemetry.get('input_tokens', 'NOT_MEASURED'),
            'host_reported_output_tokens': telemetry.get('output_tokens', 'NOT_MEASURED'),
            'host_reported_cached_tokens': telemetry.get('cached_tokens', 'NOT_MEASURED'),
            'actual_cost_per_completed_task': telemetry['actual_cost'] / telemetry['completed_tasks'] if 'actual_cost' in telemetry else 'NOT_MEASURED',
            'cost_currency': telemetry.get('currency', 'NOT_MEASURED'),
            'estimated_tokens': 'NOT_MEASURED', 'host_model_id': telemetry.get('model_id', 'NOT_MEASURED'),
            'telemetry_status': 'HOST_REPORTED_UNAUDITED' if telemetry else 'NOT_MEASURED',
            'measurement_origin': 'host-telemetry' if telemetry else 'observed-excerpts'}
    if detailed & set(telemetry):
        complete = {'cached_tokens', 'cache_write_tokens'}.issubset(telemetry) and telemetry.get('cache_accounting') == 'total-input'
        result.update(host_reported_cache_write_tokens=telemetry.get('cache_write_tokens', 'NOT_MEASURED'),
                      host_reported_uncached_input_tokens=telemetry['input_tokens'] - telemetry['cached_tokens'] - telemetry['cache_write_tokens'] if complete else 'NOT_MEASURED',
                      host_reported_cache_read_ratio=telemetry['cached_tokens'] / telemetry['input_tokens'] if 'cached_tokens' in telemetry and telemetry['input_tokens'] else 'NOT_MEASURED',
                      cache_accounting=telemetry.get('cache_accounting', 'NOT_MEASURED'),
                      host_provider_id=telemetry.get('provider_id', 'NOT_MEASURED'), host_id=telemetry.get('host_id', 'NOT_MEASURED'),
                      accepted_task_count=telemetry.get('accepted_tasks', 'NOT_MEASURED'),
                      actual_cost_per_accepted_task=telemetry['actual_cost'] / telemetry['accepted_tasks'] if 'actual_cost' in telemetry and telemetry.get('accepted_tasks', 0) > 0 else 'NOT_MEASURED')
    return result


def assure_plan(project, receipt):
    """Structural assurance, not semantic verification or approval."""
    if not isinstance(receipt,dict) or not isinstance(receipt.get('selected_skill'),str) or not isinstance(receipt.get('context_assurance'),dict):
        raise ValueError('Expected context plan receipt')
    from validate_artifacts import check_context_assurance
    findings=check_context_assurance(receipt['context_assurance'],project,
                                     {'producing_skill':receipt['selected_skill'],'output_status':'PARTIAL'})
    errors=[message for severity,message in findings if severity=='ERROR']
    if receipt.get('engineering_context', {}).get('status', 'RETRIEVED') != 'RETRIEVED':
        errors.append('Engineering retrieval is incomplete or requires review')
    if receipt.get('task_context', {}).get('truncated'):
        errors.append('Selected task context requires continuation')
    if receipt['context_assurance'].get('coverage_status')!='READY_AS_DECLARED':
        errors.append('Declared context not ready')
    return {'status':'BLOCKED' if errors else 'STRUCTURALLY_READY',
            'findings':[{'severity':severity,'message':message} for severity,message in findings],
            'blockers':errors, 'approval':'NOT_EVALUATED',
            'note':'No confirmation of relevance, security of execution, actual source reading or correctness.'}


def handoff_preflight(project, receipt):
    """Check a structured handoff without modifying files or invoking another skill."""
    if not isinstance(receipt,dict):raise ValueError('Expected handoff object')
    from validate_artifacts import check_context_record
    work_id=receipt.get('work_id','')
    path=receipt.get('artifact_path','')
    if not isinstance(work_id,str) or not WORK_ID.fullmatch(work_id):
        raise ValueError('Invalid handoff work ID')
    if not isinstance(path,str):raise ValueError('Invalid artifact path')
    safe_file(project,path,must_exist=False)
    findings=check_context_record(receipt,project,work_id,path)
    blockers=[msg for level,msg in findings if level=='ERROR']
    result=resume(project,receipt)
    if result['recheck_required']:
        blockers.append('Sources or working-tree require review before resumption')
    return {'status':'REVIEW_REQUIRED' if blockers else 'STRUCTURALLY_READY',
            'blockers':blockers,'findings':[{'severity':k,'message':v} for k,v in findings],
            'resumption':result,'next_skill_auto_invoked':False,
            'approval':'NOT_EVALUATED'}


def assemble_context(kit, project, work_id, skill, from_skill, not_applicable=(),
                     source_bindings=(), detail_selectors=(), preferences=None, host_context=None, objective=None, task_id=None):
    """Assemble only selected skill inputs, not prior messages or instructions.

    Read required details even for unchanged references unless host independently
    determines that an excerpt is unnecessary. Bound and deduplicate by the existing
    retrieval implementation; partial retrieval is never reported complete.
    """
    plan_result = auto_reuse(kit, project, work_id, skill, from_skill, not_applicable,
                             source_bindings, host_context, objective)
    choices = {}
    roles = {d['role'] for d in plan_result['decisions']}
    for kind, entry in detail_selectors:
        if kind not in ('heading','reference','symbol') or '=' not in entry:
            raise ValueError('Expected selector ROLE=VALUE')
        role, value = entry.split('=', 1)
        if role not in roles or role in choices or not value.strip():
            raise ValueError('Unknown role, duplicate or empty selector')
        choices[role] = {kind: value}
    requests = []
    projection = None
    assembly_blockers = []
    projected_roles = []
    for decision in plan_result['decisions']:
        role = decision['role']
        if decision['decision'] in ('BLOCK','EXCLUDE'):
            if role in choices: raise ValueError('Selector for blocked or excluded role: ' + role)
            continue
        for source in decision['sources']:
            if source['path'] == 'user-request':
                continue  # Current explicit user intent is not a repository file or authorization.
            if source['decision'] not in ('READ_SECTION','REFRESH','REUSE_REFERENCE'):
                continue
            if Path(source['path']).name == 'implementation-tasks.yaml':
                if role in choices:
                    raise ValueError('Use --task-id for canonical YAML rather than a text selector')
                if not task_id:
                    assembly_blockers.append(role + ': select --task-id or use context task; full task YAML is not loaded')
                    continue
                if projection is None:
                    projection = task_context(project, work_id, task_id, preferences)
                snapshot = projection.get('task_snapshot', {})
                observed = next((r for r in projection.get('material_sources', []) if r['path'] == source['path']), {})
                if snapshot.get('path') != source['path'] or observed.get('revision_or_digest') != source['actual_digest']:
                    assembly_blockers.append(role + ': canonical task projection differs from planned source revision')
                elif projection.get('readiness') != 'STRUCTURALLY_AVAILABLE':
                    assembly_blockers.append(role + ': task projection requires review; inspect its blockers')
                projected_roles.append(role)
                continue
            requests.append(dict({'path':source['path'], 'role':role,
                                  'reason':'Selected skill input: ' + role,
                                  'expected_digest':source['actual_digest']}, **choices.get(role,{})))
    retrieval = retrieve_sources(project, requests, preferences)
    complete = plan_result['status'] == 'STRUCTURALLY_READY' and retrieval['status'] == 'RETRIEVED' and not assembly_blockers
    return {'schema':'devflow-context-assembly-v1','work_id':work_id,'selected_skill':skill,
            'status':'STRUCTURALLY_READY' if complete else 'REVIEW_REQUIRED',
            'reuse_plan':plan_result,'retrieval':retrieval,'selected_selector_count':len(requests),
            'task_context':projection,'projected_task_roles':projected_roles,'assembly_blockers':assembly_blockers,
            'semantic_sufficiency':'NOT_EVALUATED','model_input_tokens':'NOT_MEASURED',
            'prior_skill_instructions_included':False,'approval':'NOT_EVALUATED',
            'note':'Complete only as selected; choose additional details if needed. No model context or cache inspection.'}



def direct_sources(kit, project, file=None, policy=None, ids=(), headings=(), preferences=None, symbols=()):
    """Explicit batch selectors; no temporary request file or repository-wide scan."""
    if bool(file) == bool(policy) or not (ids or headings or symbols):
        raise ValueError('Select exactly one --file or --policy and at least one --id or --heading')
    if policy and symbols:
        raise ValueError('Symbol selectors require a project file, not a shared policy')
    if len(ids) + len(headings) + len(symbols) > 128:
        raise ValueError('Too many direct selectors')
    root = project
    locator = file
    if policy:
        if not re.fullmatch(r'[a-z][a-z0-9-]*\.md', policy):
            raise ValueError('Policy must be a shared Markdown filename')
        root = kit
        locator = 'shared/' + policy
        # Restrict to the installed/source kit shared policy boundary; reject symlinks.
        safe_file(root, locator)
    requests = [{'path': locator, kind: value, 'reason': 'Explicit selected ' + ('shared policy' if policy else 'document definition')}
                for kind, values in (('reference', ids), ('heading', headings), ('symbol', symbols)) for value in values]
    result = retrieve_sources(root, requests, preferences)
    if policy:
        result['source_scope'] = 'KIT_SHARED_POLICY'
    return result

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--kit', default=str(kit_root()))
    sub = ap.add_subparsers(dest='command', required=True)
    commands = {}
    for name in ('plan', 'inspect', 'symbol', 'assure', 'resume', 'handoff', 'metrics', 'index', 'task', 'sources', 'reference', 'evidence', 'reuse', 'handoff-create', 'reuse-auto', 'assemble', 'prompt-layout'):
        p = sub.add_parser(name)
        commands[name] = p
        p.add_argument('--project', default=str(runtime_project_root()))
        p.add_argument('--human', action='store_true', help='Indented JSON; default is compact JSON')
        p.add_argument('--max-response-bytes', type=int, default=None)
        if name in ('plan', 'task', 'evidence', 'reuse', 'handoff-create', 'reuse-auto', 'assemble', 'prompt-layout'):
            p.add_argument('--work-id', required=True)
        if name in ('plan', 'task', 'reuse', 'handoff-create', 'reuse-auto', 'assemble', 'prompt-layout'):
            p.add_argument('--skill', required=name in ('plan', 'reuse', 'handoff-create', 'reuse-auto', 'assemble', 'prompt-layout'))
        if name in ('plan', 'task', 'evidence', 'reuse', 'handoff-create', 'reuse-auto', 'assemble', 'prompt-layout'):
            p.add_argument('--task-id', required=name not in ('plan', 'reuse', 'handoff-create', 'reuse-auto', 'assemble', 'prompt-layout'))
        if name in ('plan', 'sources', 'index', 'reuse'):
            p.add_argument('--request', required=name != 'sources')
        if name in ('assemble', 'sources', 'reference', 'task', 'evidence', 'inspect', 'symbol'):
            p.add_argument('--compact', action='store_true', help='Encode excerpt lines as [number,text] pairs; preserve all other fields')
        if name in ('assure', 'resume', 'handoff'):
            p.add_argument('--record', required=True)
        if name in ('inspect', 'symbol', 'reference'):
            p.add_argument('--file', required=True)
        if name in ('task', 'sources', 'reference', 'evidence', 'assemble'):
            p.add_argument('--max-lines', type=int, default=None)
            p.add_argument('--max-sources', type=int, default=None)
            p.add_argument('--max-context-bytes', type=int, default=None)
            p.add_argument('--retrieval-depth', type=int, default=None)
        if name in ('inspect', 'evidence'):
            p.add_argument('--start-line', type=int, default=1)
    commands['handoff-create'].add_argument('--artifact', action='append', default=[])
    commands['handoff-create'].add_argument('--source-plan')
    commands['handoff-create'].add_argument('--no-write', action='store_true')
    commands['reuse-auto'].add_argument('--from-skill', help='Previous producing skill; omit for fresh contract resolution')
    commands['reuse-auto'].add_argument('--not-applicable', action='append', default=[])
    commands['reuse-auto'].add_argument('--source', action='append', default=[])
    commands['reuse-auto'].add_argument('--host-context-asserted', action='store_true')
    commands['reuse-auto'].add_argument('--objective', help='Explicit current user intent; not authorization')
    for arg in ('from-skill',):
        commands['assemble'].add_argument('--' + arg, help='Previous producing skill; omit for fresh contract resolution')
    for arg in ('not-applicable', 'source', 'heading', 'reference', 'symbol'):
        commands['assemble'].add_argument('--' + arg, action='append', default=[])
    commands['assemble'].add_argument('--host-context-asserted', action='store_true')
    commands['assemble'].add_argument('--objective', help='Explicit current user intent; not authorization')
    commands['inspect'].add_argument('--lines', type=int, default=25)
    commands['symbol'].add_argument('--name', required=True)
    commands['symbol'].add_argument('--with-excerpt', action='store_true')
    commands['symbol'].add_argument('--lines', type=int, default=25)
    commands['reference'].add_argument('--id', required=True)
    commands['sources'].add_argument('--file', help='Project-relative document for direct selectors')
    commands['sources'].add_argument('--policy', help='Managed shared Markdown policy filename')
    commands['sources'].add_argument('--id', action='append', default=[], help='Exact reference ID; repeatable')
    commands['sources'].add_argument('--heading', action='append', default=[], help='Exact heading; repeatable')
    commands['sources'].add_argument('--symbol', action='append', default=[], help='Code symbol; repeatable')
    commands['evidence'].add_argument('--check-id')
    commands['evidence'].add_argument('--failed-only', action='store_true')
    commands['evidence'].add_argument('--history', action='store_true')
    commands['metrics'].add_argument('--selection', required=True)
    commands['index'].add_argument('--write-cache', action='store_true', help='Opt-in derived metadata cache under .corebase-devflow/cache')
    args = ap.parse_args()
    try:
        options = limits({'max_response_bytes': args.max_response_bytes} if args.max_response_bytes is not None else None)
        if args.command in ('task', 'sources', 'reference', 'evidence', 'assemble'):
            overrides = {k:v for k,v in {'max_excerpt_lines':args.max_lines, 'max_sources':args.max_sources,
                                        'retrieval_depth':args.retrieval_depth, 'max_context_bytes':args.max_context_bytes, 'max_response_bytes':args.max_response_bytes}.items() if v is not None}
            options = limits(dict(options, **overrides))
        if args.command == 'plan':
            request = bounded_json(args.request)
            if args.task_id:
                if request.get('task_id') not in (None, args.task_id):
                    raise ValueError('Conflicting task IDs')
                request['task_id'] = args.task_id
            if args.max_response_bytes is not None:
                request['limits'] = dict(request.get('limits', {}), max_response_bytes=args.max_response_bytes)
            options = limits(request.get('limits'))
            result = plan(args.kit, args.project, args.skill, args.work_id, request)
        elif args.command == 'handoff-create':
            result = create_handoff(args.kit, args.project, args.skill, args.work_id,
                                    args.artifact, bounded_json(args.source_plan) if args.source_plan else None,
                                    not args.no_write)
        elif args.command == 'prompt-layout':
            result = prompt_layout(args.kit, args.project, args.skill, args.work_id)
        elif args.command == 'reuse-auto':
            result = auto_reuse(args.kit, args.project, args.work_id, args.skill, args.from_skill,
                                args.not_applicable, args.source,
                                True if args.host_context_asserted else None, args.objective)
        elif args.command == 'assemble':
            result = assemble_context(args.kit, args.project, args.work_id, args.skill, args.from_skill,
                                      args.not_applicable, args.source,
                                      [(kind, item) for kind in ('heading','reference','symbol') for item in getattr(args, kind)], options,
                                      True if args.host_context_asserted else None, args.objective, args.task_id)
        elif args.command == 'reuse':
            result = reuse_plan(args.kit, args.project, args.skill, args.work_id, bounded_json(args.request))
        elif args.command == 'task':
            result = task_context(args.project, args.work_id, args.task_id, options)
            if args.skill:
                contract = load_contract(args.kit, args.skill)
                result['selected_skill'] = args.skill
                result['required_source_roles'] = [i['id'] for i in contract['inputs'] if i['necessity'] == 'required']
                result['conditional_source_roles'] = [i['id'] for i in contract['inputs'] if i['necessity'] == 'conditional']
        elif args.command == 'sources':
            if args.request:
                if args.file or args.policy or args.id or args.heading or args.symbol:
                    raise ValueError('Choose request JSON or direct selectors, not both')
                request = bounded_json(args.request)
                if not isinstance(request, dict) or set(request) - {'sources', 'limits'}:
                    raise ValueError('Source request requires sources and optional limits')
                options = limits(dict(limits(request.get('limits')), **overrides))
                result = retrieve_sources(args.project, request.get('sources'), options)
            else:
                result = direct_sources(args.kit, args.project, args.file, args.policy,
                                        args.id, args.heading, options, symbols=args.symbol)
        elif args.command == 'index':
            request = bounded_json(args.request)
            if not isinstance(request, dict) or set(request) != {'paths'}:
                raise ValueError('Index request requires exactly paths')
            result = index_sources(args.project, request['paths'], args.write_cache)
        elif args.command == 'reference':
            result = reference(args.project, args.file, args.id, options['max_excerpt_lines'])
        elif args.command == 'evidence':
            result = evidence_context(args.project, args.work_id, args.task_id, args.failed_only,
                                      args.check_id, args.start_line, options, args.history)
        elif args.command == 'resume':
            result = resume(args.project, bounded_json(args.record), args.kit)
        elif args.command == 'symbol':
            if args.with_excerpt:
                result = retrieve_sources(args.project, [{'path': args.file, 'symbol': args.name,
                    'lines': args.lines, 'reason': 'Explicit selected symbol inspection'}], dict(options, max_excerpt_lines=args.lines))
            else:
                result = inspect_symbol(args.project, args.file, args.name)
        elif args.command == 'inspect':
            result = inspect_excerpt(args.project, args.file, args.start_line, args.lines)
        elif args.command == 'metrics':
            result = context_metrics(args.project, bounded_json(args.selection))
        elif args.command == 'assure':
            result = assure_plan(args.project, bounded_json(args.record))
        else:
            result = handoff_preflight(args.project, bounded_json(args.record))
        output, rendered = present(result, options['max_response_bytes'], args.human, getattr(args, 'compact', False))
        status = 2 if output.get('status') in ('PARTIAL', 'MISSING', 'AMBIGUOUS', 'REVIEW_REQUIRED', 'BLOCKED', 'STALE', 'UNSUPPORTED') else 0
        print(rendered)
        return status
    except (OSError, ValueError, KeyError, TypeError, RecursionError) as exc:
        _, rendered = present({'status': 'ERROR', 'error_kind': type(exc).__name__, 'message': str(exc)})
        print(rendered)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
