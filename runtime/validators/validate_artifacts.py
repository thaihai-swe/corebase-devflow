"""Optional structure and traceability checks on generated project artifacts.

Does not approve artifacts, execute tests, or prove correct requirements/coverage.
"""
from __future__ import annotations

import sys
from pathlib import Path
_runtime_home = Path(__file__).resolve().parent.parent
for _folder in (_runtime_home, _runtime_home / 'validators', _runtime_home / 'context_harness'):
    sys.path.insert(0, str(_folder))

import argparse
import json
import re
import hashlib
from common import document_status, document_placeholders, markdown_has_content, bounded_read

STAGES = ('requirements.md', 'technical-design.md',
          'test-specification.md', 'implementation-tasks.yaml', 'verification-report.md')
AC = re.compile(r'\bAC-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*\b')
TEST_ID = re.compile(r'\bTEST-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*\b')



def task_runtime():
    import sys
    sys.dont_write_bytecode = True
    here = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(here))
    from tasks.store import load
    from tasks.lifecycle import freshness
    return load, freshness

def frontmatter(text):
    if not text.startswith('---\n'):
        return None
    parts = text.split('---\n', 2)
    if len(parts) != 3:
        return None
    values = {}
    for line in parts[1].splitlines():
        if ':' in line and not line.startswith((' ', '\t')):
            key, val = line.split(':', 1)
            values[key.strip()] = val.strip().strip('"\'')
    return values



CONTEXT_STATES = {'CURRENT_AS_CHECKED','CHANGED','UNKNOWN','CONFLICTED','MISSING','SUPERSEDED'}
TREE_STATES = {'CLEAN','DIRTY','UNKNOWN'}
OUTPUT_STATES = {'DONE_WITH_EVIDENCE','PARTIAL','BLOCKED'}
EVIDENCE_STATES = {'PASS','FAIL','BLOCKED','NOT_RUN','DEFERRED','WAIVED'}
CONTEXT_BLOCK = re.compile(r'```devflow-context-json\s*\n(.*?)\n```', re.S)


def safe_local_path(root, locator, require_file=False):
    """True only for safe project-relative locators; no symlink traversal."""
    if not isinstance(locator,str) or not locator or locator.startswith('/') or '\\' in locator or '://' in locator:
        return False
    bits=Path(locator).parts
    if '..' in bits or '.' in bits or not bits:
        return False
    root=Path(root).resolve()
    current=root
    for bit in bits:
        current=current/bit
        if current.is_symlink():
            return False
    if not current.resolve().is_relative_to(root):
        return False
    return current.is_file() if require_file else True


def unresolved_document_source(root, locator):
    """Inspect declared Markdown sources within the context source read limit."""
    if not safe_local_path(root, locator, require_file=True) or Path(locator).suffix.lower() != '.md':
        return None
    try:
        raw = bounded_read(Path(root) / locator, 512001)
        if len(raw) > 512000:
            return 'resolved Markdown source exceeds bounded inspection ' + locator
        content = raw.decode('utf-8')
        if document_status(content) in ('NOT_STARTED', 'STARTER') or not markdown_has_content(content):
            return 'unfinished document cannot resolve context role: ' + locator
    except (OSError, ValueError, UnicodeError) as exc:
        return 'cannot inspect resolved context source ' + locator + ': ' + str(exc)
    return None


def context_contract(skill):
    runtime = Path(__file__).resolve().parent.parent
    package = runtime.parent if runtime.name == 'runtime' else runtime
    from check_contracts import load_contract
    return load_contract(package, skill)


def check_context_metrics(metrics):
    if not isinstance(metrics,dict):
        return [('ERROR','context_metrics must be an object')]
    findings=[]
    keys={'selected_source_count','selected_excerpt_chars','selected_excerpt_bytes',
          'duplicate_excerpt_count','required_source_count','required_resolved_count',
          'host_reported_input_tokens','host_model_id','measurement_origin',
          'retrieved_excerpt_count','coverage_origin','excluded_optional_source_count','context_expansion_count',
          'stale_source_detection_count','unresolved_context_blocker_count','event_origin',
          'host_reported_output_tokens','host_reported_cached_tokens','actual_cost_per_completed_task',
          'cost_currency','estimated_tokens','telemetry_status',
          'host_reported_cache_write_tokens','host_reported_uncached_input_tokens','host_reported_cache_read_ratio',
          'cache_accounting','host_provider_id','host_id','accepted_task_count','actual_cost_per_accepted_task'}
    for extra in sorted(set(metrics)-keys):
        findings.append(('ERROR','Unknown context metric: '+extra))
    integers=keys-{'host_model_id','measurement_origin','coverage_origin','event_origin',
                   'actual_cost_per_completed_task','cost_currency','estimated_tokens','telemetry_status',
                   'host_reported_cache_read_ratio','cache_accounting','host_provider_id','host_id','actual_cost_per_accepted_task'}
    for key in integers & set(metrics):
        value=metrics[key]
        if value=='NOT_MEASURED':
            continue
        if type(value) is not int or value<0:
            findings.append(('ERROR',key+' must be nonnegative measured integer or NOT_MEASURED'))
    if metrics.get('measurement_origin') not in ('observed-excerpts','host-telemetry','NOT_MEASURED'):
        findings.append(('ERROR','context_metrics require declared measurement_origin'))
    tokens=metrics.get('host_reported_input_tokens','NOT_MEASURED')
    if any(metrics.get(k,'NOT_MEASURED') != 'NOT_MEASURED' for k in ('host_reported_input_tokens','host_reported_output_tokens','host_reported_cached_tokens','host_reported_cache_write_tokens','host_reported_uncached_input_tokens')):
        if metrics.get('measurement_origin')!='host-telemetry' or not isinstance(metrics.get('host_model_id'),str) or not metrics.get('host_model_id').strip():
            findings.append(('ERROR','Model tokens require actual host telemetry origin and host_model_id'))
    if metrics.get('required_source_count','NOT_MEASURED')!='NOT_MEASURED' and metrics.get('required_resolved_count','NOT_MEASURED')!='NOT_MEASURED':
        if type(metrics['required_source_count']) is int and type(metrics['required_resolved_count']) is int and metrics['required_resolved_count']>metrics['required_source_count']:
            findings.append(('ERROR','Resolved source count exceeds required count'))
    count_key = 'retrieved_excerpt_count' if 'retrieved_excerpt_count' in metrics else 'selected_source_count'
    if all(type(metrics.get(k)) is int for k in ('duplicate_excerpt_count',count_key)) and metrics['duplicate_excerpt_count']>metrics[count_key]:
        findings.append(('ERROR','Duplicate excerpt count exceeds retrieved excerpts'))
    if metrics.get('estimated_tokens','NOT_MEASURED') != 'NOT_MEASURED':
        findings.append(('ERROR','Estimated tokens require a separate explicit estimator; they are not host telemetry'))
    cached = metrics.get('host_reported_cached_tokens')
    if type(cached) is int and type(tokens) is int and cached > tokens:
        findings.append(('ERROR','Cached tokens exceed input tokens'))
    ratio = metrics.get('host_reported_cache_read_ratio', 'NOT_MEASURED')
    if ratio != 'NOT_MEASURED' and (type(ratio) not in (int, float) or not 0 <= ratio <= 1 or metrics.get('measurement_origin') != 'host-telemetry'):
        findings.append(('ERROR','Cache ratio requires bounded host-reported telemetry'))
    writes = metrics.get('host_reported_cache_write_tokens', 'NOT_MEASURED')
    accounting = metrics.get('cache_accounting', 'NOT_MEASURED')
    if accounting not in ('total-input', 'NOT_MEASURED'):
        findings.append(('ERROR','Unsupported cache accounting basis'))
    for field in ('host_provider_id', 'host_id'):
        if field in metrics and (not isinstance(metrics[field], str) or not metrics[field].strip()):
            findings.append(('ERROR','Host/provider identity must be nonempty text'))
    if type(writes) is int:
        if metrics.get('cache_accounting') != 'total-input':
            findings.append(('ERROR','Cache writes require total-input accounting'))
        if type(tokens) is int and type(cached) is int and writes + cached > tokens:
            findings.append(('ERROR','Cache reads and writes exceed total input tokens'))
    uncached = metrics.get('host_reported_uncached_input_tokens', 'NOT_MEASURED')
    if type(uncached) is int and (accounting != 'total-input' or not all(type(v) is int for v in (tokens, cached, writes)) or uncached + cached + writes != tokens):
        findings.append(('ERROR','Uncached tokens require a complete disjoint total-input breakdown'))
    if type(ratio) in (int, float) and type(tokens) is int and type(cached) is int:
        import math
        if tokens <= 0 or not math.isclose(ratio, cached / tokens):
            findings.append(('ERROR','Cache ratio differs from supplied token counts'))
    for field in ('actual_cost_per_completed_task', 'actual_cost_per_accepted_task'):
        cost = metrics.get(field,'NOT_MEASURED')
        if cost == 'NOT_MEASURED':
            continue
        import math
        if type(cost) not in (int,float) or not math.isfinite(cost) or cost < 0 or metrics.get('measurement_origin') != 'host-telemetry' or not re.fullmatch(r'[A-Z]{3}', str(metrics.get('cost_currency',''))):
            findings.append(('ERROR','Actual task cost requires finite host-reported cost and currency'))
        if field == 'actual_cost_per_accepted_task' and (type(metrics.get('accepted_task_count')) is not int or metrics['accepted_task_count'] < 1):
            findings.append(('ERROR','Accepted-task cost requires a positive accepted_task_count'))
    return findings


def check_implementation_context(context, root):
    if not isinstance(context,dict):
        return [('ERROR','implementation_context must be an object')]
    findings=[]
    def issue(msg): findings.append(('ERROR',msg))
    required={'task_ids','acceptance_ids','design_refs','target_paths','code_examples',
              'prohibited_changes','validation_commands','unknowns','technology'}
    missing=required-set(context)
    if missing: issue('Missing implementation context fields: '+', '.join(sorted(missing)))
    if set(context)-required: issue('Unknown implementation context fields: '+', '.join(sorted(set(context)-required)))
    for field in ('task_ids','acceptance_ids','design_refs','target_paths','code_examples','prohibited_changes','validation_commands','unknowns'):
        if field not in context:continue
        if not isinstance(context[field],list):
            issue('Implementation '+field+' must be a list');continue
    for field in ('task_ids','acceptance_ids'):
        for identifier in context.get(field,[]) if isinstance(context.get(field),list) else []:
            pattern=r'TASK-[A-Za-z0-9-]+' if field=='task_ids' else r'AC-[A-Za-z0-9-]+'
            if not isinstance(identifier,str) or not re.fullmatch(pattern,identifier):issue('Invalid implementation '+field+' identifier')
    if not context.get('task_ids') or not context.get('design_refs'):
        issue('Implementation requires selected task IDs and governing design references')
    for field in ('design_refs','target_paths'):
        for locator in context.get(field,[]) if isinstance(context.get(field),list) else []:
            if not safe_local_path(root,locator):issue('Unsafe implementation '+field+' path: '+str(locator))
    technology=context.get('technology')
    if not isinstance(technology,dict) or set(technology)!={'name','evidence_path'}:
        issue('Technology must give name and evidence_path (UNKNOWN permitted)')
        technology={}
    name=technology.get('name')
    proof=technology.get('evidence_path')
    if not isinstance(name,str) or not name:issue('Invalid technology name')
    if name!='UNKNOWN' and not safe_local_path(root,proof,require_file=True):
        issue('Technology must be supported by an existing safe repository evidence_path')
    if name=='UNKNOWN' and proof!='UNKNOWN':issue('Unknown technology cannot claim verified evidence_path')
    technology_files={
        'python': {'pyproject.toml','requirements.txt','setup.py','tox.ini','Pipfile'},
        'typescript': {'tsconfig.json','package.json'},
        'javascript': {'package.json'},
        'rust': {'Cargo.toml'},
        'go': {'go.mod'},
        'java': {'pom.xml','build.gradle','build.gradle.kts'}
    }
    if name in technology_files and isinstance(proof,str) and Path(proof).name not in technology_files[name]:
        issue('Technology evidence filename does not support declared technology')
    for example in context.get('code_examples',[]) if isinstance(context.get('code_examples'),list) else []:
        if not isinstance(example,dict) or set(example)!={'path','scope','technology','status'}:
            issue('Code example requires path, scope, technology, status');continue
        if not safe_local_path(root,example['path'],require_file=True):issue('Code example path unsafe or missing')
        if example['status']!='VERIFIED':issue('Only verified code examples may be selected as established patterns')
        if not isinstance(example['scope'],str) or not example['scope'].strip():issue('Code example must have scope')
        if name not in ('UNKNOWN',example.get('technology')):
            issue('Code example technology does not match verified project technology')
    for command in context.get('validation_commands',[]) if isinstance(context.get('validation_commands'),list) else []:
        if not isinstance(command,dict) or set(command)!={'command','status','evidence_ref'}:
            issue('Validation command requires command, status, evidence_ref');continue
        if command.get('status') not in ('NOT_RUN','PASS','FAIL','BLOCKED'):
            issue('Invalid validation command status')
        if not isinstance(command.get('command'),str) or not command.get('command','').strip():
            issue('Validation command must be exact text')
        if command.get('status')=='PASS':
            evidence=command.get('evidence_ref')
            if not isinstance(evidence,str) or evidence in ('NOT_RUN','UNKNOWN',''):
                issue('Executed PASS requires actual evidence_ref')
            elif evidence.startswith(('https://','http://')):
                findings.append(('WARNING','Remote PASS evidence cannot be authenticated offline'))
            elif not safe_local_path(root,evidence,require_file=True):
                issue('Executed PASS requires existing safe local evidence_ref')
        if command.get('status')=='NOT_RUN' and command.get('evidence_ref') not in (None,'NOT_RUN'):
            issue('NOT_RUN must not assert execution evidence')
    # This is structural validation, not an executor or semantic technology detector.
    return findings


def check_project_indexes(root):
    """Optional project-owned standards/glossary tables, checked without promoting contents."""
    root=Path(root)
    findings=[]
    specs=[('engineering-conventions.md','## Standards Index',
            ('Standard ID','Scope / paths','Canonical source','Representative code path','Status','Observed revision','Review trigger')),
           ('glossary.md','## Domain Terminology Index',
            ('Term','Aliases','Bounded context','Canonical source','Status','Last verified','Superseded by'))]
    for filename,heading,columns in specs:
        path=root/'docs/project'/filename
        if not path.is_file():continue
        content=path.read_text(encoding='utf-8')
        if heading not in content:continue # existing projects may use their own structure
        section=content.split(heading,1)[1].split('\n## ',1)[0]
        lines=[line for line in section.splitlines() if line.strip().startswith('|')]
        if not lines:continue
        fields=lambda line:[v.strip().strip('`') for v in line.strip().strip('|').split('|')]
        if tuple(fields(lines[0]))!=columns:
            findings.append(('ERROR',filename+': incorrect index column schema'));continue
        seen={}
        for row in lines[2:]:
            values=fields(row)
            if len(values)!=len(columns):
                findings.append(('ERROR',filename+': malformed index row'));continue
            if values[0].startswith('['):continue  # starter placeholders are not verified facts
            item=dict(zip(columns,values))
            status=item['Status']
            if status not in ('VERIFIED','PROPOSED','STALE','CONFLICTED','SUPERSEDED'):
                findings.append(('ERROR',filename+': invalid record status'))
            source=item['Canonical source']
            if status=='VERIFIED' and not safe_local_path(root,source,require_file=True):
                findings.append(('ERROR',filename+': VERIFIED entry lacks existing canonical source'))
            if filename=='engineering-conventions.md':
                scope=item['Scope / paths']
                if status=='VERIFIED' and (not scope or scope in ('UNKNOWN','ALL')):
                    findings.append(('ERROR','Verified standard requires bounded scope'))
                example=item['Representative code path']
                if example not in ('UNKNOWN','NONE','-') and not safe_local_path(root,example,require_file=True):
                    findings.append(('ERROR','Standards exemplar path unsafe or missing'))
            else:
                key=(item['Term'].casefold(),item['Bounded context'].casefold())
                if key in seen and status=='VERIFIED' and seen[key]=='VERIFIED':
                    findings.append(('ERROR','Conflicting verified glossary meaning for term and bounded context: '+item['Term']))
                seen[key]=status
                if status=='SUPERSEDED' and item['Superseded by'] in ('UNKNOWN','NONE','-',''):
                    findings.append(('ERROR','Superseded term requires replacement or documented external decision'))
    return findings


def check_context_assurance(assurance, root, record):
    """Check declared source selection, not truth/semantic relevance or host behavior."""
    findings=[]
    def error(msg): findings.append(('ERROR','context_assurance: '+msg))
    if not isinstance(assurance,dict):return [('ERROR','context_assurance must be an object')]
    allowed={'required_source_roles','source_decisions','excluded_candidates','coverage_status','blocking_questions','note'}
    if set(assurance)-allowed:error('unknown fields')
    for field in ('required_source_roles','source_decisions','excluded_candidates','coverage_status','blocking_questions'):
        if field not in assurance:error('missing '+field)
    required=assurance.get('required_source_roles',[])
    decisions=assurance.get('source_decisions',[])
    excluded=assurance.get('excluded_candidates',[])
    blockers=assurance.get('blocking_questions',[])
    coverage=assurance.get('coverage_status')
    if not isinstance(required,list) or any(not isinstance(x,str) for x in required):error('invalid required_source_roles');required=[]
    if not isinstance(decisions,list):error('invalid source_decisions');decisions=[]
    if not isinstance(excluded,list):error('invalid excluded_candidates');excluded=[]
    if not isinstance(blockers,list) or any(not isinstance(x,str) or not x.strip() for x in blockers):error('invalid blocking_questions');blockers=[]
    if coverage not in ('READY_AS_DECLARED','BLOCKED'):error('invalid coverage_status')
    try:
        contract=context_contract(record.get('producing_skill',''))
        declared={x['id']:x for x in contract['inputs']}
        required_contract={x['id'] for x in contract['inputs'] if x['necessity']=='required'}
    except (ValueError,OSError,TypeError,KeyError):
        declared={};required_contract=set();findings.append(('WARNING','context_assurance contract not independently available'))
    if declared and not required_contract.issubset(set(required)):
        error('required roles omit a mandatory contract input')
    seen_roles=set(); selected=set(); unresolved=[]
    for item in decisions:
        if not isinstance(item,dict):error('source decision must be object');continue
        role=item.get('role');state=item.get('state'); applicability=item.get('applicability')
        if not isinstance(role,str) or (declared and role not in declared):error('unknown source role '+str(role));continue
        if role in seen_roles:error('duplicate source role '+role)
        seen_roles.add(role)
        if state not in ('RESOLVED','MISSING','UNKNOWN','CONFLICTED','NOT_APPLICABLE'):
            error('invalid source state for '+role)
        if applicability not in ('REQUIRED','NOT_APPLICABLE','OPTIONAL','UNKNOWN','SELECTED'):
            error('invalid applicability for '+role)
        if declared:
            expected=declared[role]['necessity']
            if expected=='required' and applicability!='REQUIRED':error('required role misclassified '+role)
            if expected=='conditional' and applicability not in ('REQUIRED','NOT_APPLICABLE','UNKNOWN'):
                error('conditional role misclassified '+role)
        reason=item.get('reason')
        if not isinstance(reason,str) or len(reason.strip())<12:error('missing relevance rationale '+role)
        entries=item.get('sources',[])
        if not isinstance(entries,list):error('invalid sources for '+role);continue
        if state=='RESOLVED' and not entries:error('resolved role has no source '+role)
        if state=='NOT_APPLICABLE' and entries:error('not applicable role has sources '+role)
        if applicability in ('REQUIRED','UNKNOWN') and state!='RESOLVED':unresolved.append(role)
        if applicability=='UNKNOWN':unresolved.append(role)
        for source in entries:
            if not isinstance(source,dict) or set(source)!={'path','revision_or_digest','status'}:
                error('invalid source evidence shape for '+role);continue
            locator=source.get('path');digest=source.get('revision_or_digest');status=source.get('status')
            if locator=='user-request':
                if declared and declared[role]['source']!='user':error('invalid user-request binding '+role)
                continue
            if not safe_local_path(root,locator):error('unsafe source locator '+str(locator));continue
            if locator in selected:findings.append(('WARNING','Context source is repeated: '+locator))
            selected.add(locator)
            file=Path(root)/locator
            if not file.is_file():error('referenced context source missing '+locator);continue
            if state == 'RESOLVED':
                gap = unresolved_document_source(root, locator)
                if gap:
                    error(gap)
                    unresolved.append(role)
            if not isinstance(digest,str) or not re.fullmatch(r'sha256:[0-9a-f]{64}',digest):
                if status=='CURRENT_AS_CHECKED':error('unsupported freshness claim '+locator)
            elif hashlib.sha256(file.read_bytes()).hexdigest()!=digest[7:]:
                error('stale or changed context source '+locator)
            if status not in CONTEXT_STATES:error('invalid source status '+locator)
            elif status!='CURRENT_AS_CHECKED' and state=='RESOLVED':unresolved.append(role)
    if declared and set(declared)-seen_roles:error('source decisions missing contract roles')
    if declared:
        actual_required={x.get('role') for x in decisions if isinstance(x,dict) and x.get('applicability')=='REQUIRED'}
        if set(required)!=actual_required:error('required roles mismatch applicability decisions')
    for ex in excluded:
        if not isinstance(ex,dict) or set(ex)!={'path','reason'}:
            error('excluded candidate needs path and reason');continue
        path=ex['path'];reason=ex['reason']
        if not safe_local_path(root,path):error('unsafe excluded candidate path')
        if not isinstance(reason,str) or len(reason.strip())<8:error('missing exclusion rationale')
        if path in selected:error('source included and excluded: '+path)
    if coverage=='READY_AS_DECLARED' and (unresolved or blockers):
        error('READY_AS_DECLARED has unresolved mandatory roles or blockers')
    if coverage=='BLOCKED' and not blockers:
        error('BLOCKED requires explicit blocking questions')
    if coverage=='READY_AS_DECLARED' and record.get('output_status')=='BLOCKED':
        findings.append(('WARNING','Context may be ready even though engineering output remains blocked'))
    if unresolved and record.get('output_status')=='DONE_WITH_EVIDENCE':
        error('Cannot complete with unresolved context roles')
    return findings


def check_change_assessment(assessment, root, record):
    """Inspect declared spec deltas; cannot judge semantic correctness."""
    problems=[]
    def error(msg):problems.append(('ERROR','change_assessment: '+msg))
    if not isinstance(assessment,dict) or set(assessment)!={'changes','unknown_edges'}:
        return [('ERROR','change_assessment requires changes and unknown_edges')]
    if not isinstance(assessment['changes'],list) or not isinstance(assessment['unknown_edges'],list):
        return [('ERROR','change_assessment lists invalid')]
    for item in assessment['changes']:
        if not isinstance(item,dict) or set(item)!={'change_type','identifier','before_ref','after_ref','affected_refs','assessment_status'}:
            error('change item has invalid shape');continue
        if item['change_type'] not in ('ADDED','MODIFIED','REMOVED','RENAMED'):
            error('invalid change_type')
        if not isinstance(item['identifier'],str) or not re.fullmatch(r'[A-Z][A-Z0-9-]{1,100}',item['identifier']):
            error('invalid change identifier')
        for key in ('before_ref','after_ref'):
            ref=item[key]
            if ref!='NONE' and not safe_local_path(root,ref):error('unsafe '+key)
        if not isinstance(item['affected_refs'],list):error('invalid affected_refs');continue
        for ref in item['affected_refs']:
            if not safe_local_path(root,ref):error('unsafe affected ref')
        if item['assessment_status'] not in ('REVIEW_REQUIRED','REVIEWED_WITH_EVIDENCE','UNKNOWN'):
            error('invalid assessment status')
        if item['assessment_status']=='REVIEWED_WITH_EVIDENCE' and not item['affected_refs']:
            error('reviewed change requires referenced impact evidence')
    if assessment['unknown_edges'] and record.get('output_status')=='DONE_WITH_EVIDENCE':
        error('cannot declare complete while change impact edges remain unresolved')
    return problems


def check_verification_axes(axes, root):
    if not isinstance(axes,dict) or set(axes)!={'specification','engineering'}:
        return [('ERROR','verification_axes must define specification and engineering reviews')]
    issues=[]
    for name,value in axes.items():
        if not isinstance(value,dict) or set(value)!={'status','evidence_refs','limitations'}:
            issues.append(('ERROR','invalid verification axis '+name));continue
        status=value['status'];refs=value['evidence_refs']
        if status not in EVIDENCE_STATES:issues.append(('ERROR','invalid review status '+name))
        if not isinstance(refs,list):issues.append(('ERROR','invalid evidence references '+name));continue
        if status=='PASS' and not refs:issues.append(('ERROR','PASS axis without execution/review evidence '+name))
        for ref in refs:
            if not safe_local_path(root,ref,require_file=True):issues.append(('ERROR','invalid review evidence path '+str(ref)))
        if not isinstance(value['limitations'],str):issues.append(('ERROR','review limitations must be text'))
    return issues


def check_context_record(data, root, work_id, rel):
    """Validate an *optional inline* continuity block; does not assert semantic truth.

    Findings are (severity, message). JSON-provided claims never grant permission.
    """
    root = Path(root).resolve()
    findings = []
    def issue(level, message):
        findings.append((level, message))
    if not isinstance(data, dict):
        return [('ERROR','Context record must be a JSON object')]
    # High-confidence examples only; not a comprehensive secrets scanner.
    raw = json.dumps(data)
    if re.search(r'-----BEGIN [A-Z ]*PRIVATE KEY-----|\bAKIA[0-9A-Z]{16}\b|\bghp_[A-Za-z0-9]{20,}\b|\bsk-[A-Za-z0-9]{20,}\b', raw):
        issue('ERROR','Context record appears to contain a credential or private key')
    mandatory = {'work_id','producing_skill','artifact_path','output_status','evidence_status',
                 'working_tree','sources','blockers','suggested_next_manual_skill'}
    unknown = set(data) - (mandatory | {'evidence_refs','changed_paths','decisions','input_resolution',
                                   'completed_task_ids','pending_task_ids','next_bounded_action',
                                   'source_snapshot','recheck_required','context_metrics','implementation_context',
                                   'context_assurance','change_assessment','verification_axes','task_id','task_snapshot','contract_digest'})
    if unknown:
        issue('ERROR','Unknown context keys: ' + ', '.join(sorted(unknown)))
    missing = mandatory - set(data)
    if missing:
        issue('ERROR','Missing context keys: ' + ', '.join(sorted(missing)))
        return findings
    if 'contract_digest' in data and not re.fullmatch(r'sha256:[a-f0-9]{64}',str(data['contract_digest'])):
        issue('ERROR','Invalid context contract digest')
    if 'task_id' in data and (not isinstance(data['task_id'], str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,100}', data['task_id'])):
        issue('ERROR', 'Invalid context task_id')
    if 'task_snapshot' in data:
        snapshot = data['task_snapshot']
        if not isinstance(snapshot, dict) or set(snapshot) != {'path', 'task_id', 'plan_revision', 'fingerprint'}:
            issue('ERROR', 'Invalid context task snapshot')
        elif not safe_local_path(root, snapshot['path'], True) or snapshot['task_id'] != data.get('task_id') or not isinstance(snapshot['plan_revision'], int) or isinstance(snapshot['plan_revision'], bool) or snapshot['plan_revision'] < 1 or not re.fullmatch(r'sha256:[a-f0-9]{64}', str(snapshot['fingerprint'])):
            issue('ERROR', 'Unsafe or inconsistent task snapshot provenance')
    if data['work_id'] != work_id:
        issue('ERROR','Context work_id mismatch')
    if not isinstance(data['producing_skill'], str) or not re.fullmatch(r'devflow-[a-z]+(?:-[a-z]+)+', data['producing_skill']):
        issue('ERROR','Invalid producing_skill')
    if not isinstance(data['output_status'],str) or data['output_status'] not in OUTPUT_STATES or not isinstance(data['evidence_status'],str) or data['evidence_status'] not in EVIDENCE_STATES:
        issue('ERROR','Invalid context output or evidence status')
    if not isinstance(data['working_tree'],str) or data['working_tree'] not in TREE_STATES:
        issue('ERROR','Invalid working_tree; unknown is not clean')
    if data['working_tree'] == 'DIRTY' and data['output_status'] == 'DONE_WITH_EVIDENCE':
        issue('WARNING','Working tree is dirty; verify material evidence against this state')
    dest = data['artifact_path']
    if not isinstance(dest,str) or dest.startswith('/') or '..' in Path(dest).parts or '\\' in dest or not dest.startswith(('docs/','artifacts/')):
        issue('ERROR','Unsafe context artifact_path')
    elif dest != rel:
        issue('WARNING','Context artifact_path differs from containing document')
    next_skill=data['suggested_next_manual_skill']
    if next_skill is not None and (not isinstance(next_skill,str) or not re.fullmatch(r'devflow-[a-z]+(?:-[a-z]+)+',next_skill)):
        issue('ERROR','Invalid suggested next manual skill')
    for field in ('blockers','evidence_refs','changed_paths','decisions','completed_task_ids','pending_task_ids'):
        if field in data and (not isinstance(data[field],list) or any(not isinstance(v,str) or not v.strip() for v in data[field])):
            issue('ERROR','Invalid context list ' + field)
    if data['evidence_status'] == 'PASS' or data['output_status'] == 'DONE_WITH_EVIDENCE':
        if not data.get('evidence_refs'):
            issue('ERROR','Success claims require explicit observed evidence_refs')
    # The optional matrix allows deterministic assessment of the declared skill
    # inputs. Free-text conditional applicability is not evaluated by this tool.
    # A missing matrix remains compatible with older handoffs but is explicit.
    resolution=data.get('input_resolution')
    if resolution is None:
        issue('WARNING','No input_resolution matrix; required-input completeness cannot be checked')
    elif not isinstance(resolution,dict):
        issue('ERROR','input_resolution must map contract input IDs to states')
    else:
        try:
            declared = context_contract(data['producing_skill'])['inputs']
        except (KeyError, TypeError, OSError, ValueError):
            issue('WARNING','Selected skill contract unavailable for input_resolution validation')
            declared = []
        mandatory_inputs = {v['id'] for v in declared if v['necessity'] in ('required','conditional')}
        valid_inputs = {v['id'] for v in declared}
        for missing_id in sorted(mandatory_inputs - set(resolution)):
            issue('ERROR','Missing required/conditional input resolution: '+missing_id)
        for key, value in resolution.items():
            if key not in valid_inputs:
                issue('ERROR','Undeclared input_resolution ID: '+str(key))
            if not isinstance(value,dict) or set(value) != {'state','source_refs'}:
                issue('ERROR','Invalid input_resolution entry: '+str(key))
                continue
            state=value['state']
            refs=value['source_refs']
            if not isinstance(state,str) or state not in ('RESOLVED','MISSING','AMBIGUOUS','CONFLICTED','UNKNOWN','NOT_APPLICABLE'):
                issue('ERROR','Invalid input state: '+str(key))
            if not isinstance(refs,list) or any(not isinstance(v,str) or not v for v in refs):
                issue('ERROR','Invalid source_refs for '+str(key))
                continue
            is_required=any(v['id']==key and v['necessity']=='required' for v in declared)
            if is_required and state=='NOT_APPLICABLE':
                issue('ERROR','Required input cannot be NOT_APPLICABLE: '+str(key))
            if state=='RESOLVED' and not refs:
                issue('ERROR','Resolved input requires source_refs: '+str(key))
            if state=='RESOLVED':
                for locator in refs:
                    gap = unresolved_document_source(root, locator)
                    if gap:
                        issue('ERROR', gap)
            if state in ('MISSING','AMBIGUOUS','CONFLICTED','UNKNOWN'):
                issue('WARNING','Input requires attention: {} ({})'.format(key,state))
                if data['output_status']=='DONE_WITH_EVIDENCE':
                    issue('ERROR','Cannot declare output complete with unresolved input: '+str(key))
    # Optional resumption metadata remains additive to legacy inline handoffs.
    tasks_done=data.get('completed_task_ids', [])
    tasks_pending=data.get('pending_task_ids', [])
    if isinstance(tasks_done,list) and isinstance(tasks_pending,list):
        if set(tasks_done) & set(tasks_pending):
            issue('ERROR','Task IDs cannot be both completed and pending')
    action=data.get('next_bounded_action')
    if action is not None and (not isinstance(action,str) or not action.strip() or len(action)>500):
        issue('ERROR','next_bounded_action must be short, nonempty text')
    if 'recheck_required' in data and not isinstance(data['recheck_required'],bool):
        issue('ERROR','recheck_required must be boolean')
    snapshot=data.get('source_snapshot')
    if snapshot is not None:
        if not isinstance(snapshot,dict) or set(snapshot)!={'revision','working_tree'} or not isinstance(snapshot.get('revision'),str) or snapshot.get('working_tree') not in TREE_STATES:
            issue('ERROR','source_snapshot requires revision and valid working_tree')
        elif (snapshot['revision']=='UNKNOWN' or snapshot['working_tree']!='CLEAN') and data.get('recheck_required') is False:
            issue('ERROR','Cannot suppress recheck with unknown revision or non-clean tree')
    if data.get('recheck_required') is False and data['working_tree']!='CLEAN':
        issue('ERROR','Unknown/dirty working tree requires recheck or unverified state')
    if data.get('output_status')=='DONE_WITH_EVIDENCE' and (tasks_pending or data.get('recheck_required') is True):
        issue('ERROR','Incomplete or recheck-required work cannot declare complete')
    if 'context_assurance' in data:
        for level,msg in check_context_assurance(data['context_assurance'],root,data):issue(level,msg)
    if 'change_assessment' in data:
        for level,msg in check_change_assessment(data['change_assessment'],root,data):issue(level,msg)
    if 'verification_axes' in data:
        for level,msg in check_verification_axes(data['verification_axes'],root):issue(level,msg)
    if 'context_metrics' in data:
        for level,msg in check_context_metrics(data['context_metrics']):
            issue(level,msg)
    if 'implementation_context' in data:
        for level,msg in check_implementation_context(data['implementation_context'],root):
            issue(level,msg)
    elif data.get('producing_skill')=='devflow-development-implement':
        issue('WARNING','No bounded implementation_context; scope and examples not machine-checkable')
    if snapshot is not None and isinstance(snapshot,dict) and isinstance(snapshot.get('revision'),str):
        if data.get('recheck_required') is False and any(isinstance(src,dict) and src.get('observed_state') in ('CHANGED','UNKNOWN','CONFLICTED','SUPERSEDED','MISSING') for src in data.get('sources',[]) if isinstance(data.get('sources'),list)):
            issue('ERROR','Cannot suppress recheck while sources are changed or unresolved')
    sources=data['sources']
    if not isinstance(sources,list) or not sources:
        issue('ERROR','Context sources must be a nonempty list')
        return findings
    if isinstance(resolution,dict):
        locators={src.get('path_or_uri') for src in sources if isinstance(src,dict) and isinstance(src.get('path_or_uri'),str)}
        for key, value in resolution.items():
            if isinstance(value,dict) and isinstance(value.get('source_refs'),list):
                for ref in value['source_refs']:
                    if isinstance(ref,str) and ref not in locators and ref!='user-request':
                        issue('ERROR','Input {} references source absent from context.sources: {}'.format(key,ref))
    for index, source in enumerate(sources):
        label='source[{}]'.format(index)
        if not isinstance(source,dict):
            issue('ERROR',label+' must be an object')
            continue
        required={'path_or_uri','purpose','claimed_authority','revision_or_digest','observed_state'}
        if required-set(source):
            issue('ERROR',label+' missing: '+', '.join(sorted(required-set(source))))
            continue
        if set(source)-required:
            issue('ERROR',label+' unknown source fields')
        invalid_source = False
        for field in required:
            if not isinstance(source[field],str) or not source[field].strip():
                issue('ERROR',label+' invalid '+field)
                invalid_source = True
        if invalid_source:
            continue
        status=source['observed_state']
        if not isinstance(status,str) or status not in CONTEXT_STATES:
            issue('ERROR',label+' invalid observed_state')
        if status in ('UNKNOWN','CONFLICTED','MISSING','SUPERSEDED','CHANGED'):
            issue('WARNING',label+' requires review: '+status)
        locator=source['path_or_uri']
        if not isinstance(locator,str):
            continue
        if locator.startswith(('https://','http://')):
            if source['revision_or_digest'].startswith('sha256:'):
                issue('WARNING',label+' cannot verify remote SHA-256 offline')
            continue
        if locator.startswith('/') or '\\' in locator or '..' in Path(locator).parts or '://' in locator:
            issue('ERROR',label+' unsafe or unsupported source locator')
            continue
        file=root/locator
        if not file.resolve().is_relative_to(root.resolve()) or file.is_symlink():
            issue('ERROR',label+' source path escapes repository or is symlink')
            continue
        if not file.is_file():
            issue('WARNING',label+' local source not available for verification')
            continue
        revision=source['revision_or_digest']
        if revision.startswith('sha256:'):
            hexdigest=revision.partition(':')[2]
            if not re.fullmatch(r'[a-f0-9]{64}',hexdigest):
                issue('ERROR',label+' invalid SHA-256 digest')
            elif hashlib.sha256(file.read_bytes()).hexdigest() != hexdigest:
                issue('ERROR',label+' source SHA-256 mismatch: changed or stale')
        elif revision=='UNKNOWN':
            if status=='CURRENT_AS_CHECKED':
                issue('WARNING',label+' cannot establish freshness from UNKNOWN revision')
        elif re.fullmatch(r'(?:git:)?[a-fA-F0-9]{7,64}', revision):
            if status == 'CURRENT_AS_CHECKED':
                issue('WARNING',label+' Git/reference value not independently checked against working tree')
        else:
            issue('WARNING',label+' revision is not a verifiable local SHA-256 (treated as claim)')
    return findings

def resolve_feature_workspace(root, feature_id, milestone_id=None):
    """Resolve a standalone work item; optionally verify explicit milestone membership."""
    root = Path(root).resolve()
    from common import valid_identifier as valid_id
    if not valid_id(feature_id) or (milestone_id is not None and not valid_id(milestone_id)):
        raise ValueError('Unsafe work or milestone ID')
    parent = root / 'artifacts'
    if parent.is_symlink() or not parent.is_dir():
        raise ValueError('Artifacts directory not found or unsafe; explicitly reconcile legacy milestone workspaces before validation')
    matches = [p for p in sorted(parent.iterdir())
               if p.name not in ('milestones', 'releases') and
               (p.name == feature_id or p.name.startswith(feature_id + '-'))]
    if not matches:
        raise ValueError('Work workspace not found for ' + feature_id + '; legacy content is not migrated automatically')
    if len(matches) != 1:
        raise ValueError('Ambiguous work workspace for ' + feature_id)
    selected = matches[0]
    if selected.is_symlink() or not selected.is_dir() or not selected.resolve().is_relative_to(root):
        raise ValueError('Unsafe work workspace')
    if milestone_id is not None:
        grouping = parent / 'milestones'
        if grouping.is_symlink() or not grouping.is_dir():
            raise ValueError('Selected milestone not found or unsafe')
        groups = [p for p in sorted(grouping.iterdir())
                  if p.name == milestone_id or p.name.startswith(milestone_id + '-')]
        if len(groups) != 1 or groups[0].is_symlink() or not groups[0].is_dir():
            raise ValueError('Selected milestone missing, ambiguous or unsafe')
        plan = groups[0] / 'milestone-plan.md'
        if plan.is_symlink() or not plan.is_file():
            raise ValueError('Selected milestone plan missing or unsafe')
        text = plan.read_text(encoding='utf-8')
        if not re.search(r'(?<![A-Za-z0-9_-])' + re.escape(feature_id) + r'(?![A-Za-z0-9_-])', text):
            raise ValueError('Milestone plan does not reference work ID ' + feature_id)
        if selected.relative_to(root).as_posix() not in text:
            raise ValueError('Milestone plan does not reference canonical work path')
    return selected


def stage_omissions(root, planning):
    """Parse the canonical optional declaration atomically (no partial acceptance)."""
    blocks = re.findall(r'```devflow-stage-applicability-json\s*\n(.*?)\n```', planning, re.S)
    if len(blocks) > 1:
        raise ValueError('Multiple stage applicability declarations')
    if not blocks:
        return {}
    def unique_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError('Duplicate stage applicability key: ' + key)
            result[key] = value
        return result
    declaration = json.loads(blocks[0], object_pairs_hook=unique_pairs)
    if not isinstance(declaration, dict):
        raise ValueError('Stage applicability must be an object')
    for stage, decision in declaration.items():
        if stage not in STAGES or stage in ('requirements.md', 'verification-report.md'):
            raise ValueError('Stage cannot be omitted: ' + stage)
        if not isinstance(decision, dict) or set(decision) != {'reason', 'source_refs'}:
            raise ValueError('Omitted stage requires reason and source_refs')
        refs = decision['source_refs']
        if not isinstance(decision['reason'], str) or not decision['reason'].strip() or not isinstance(refs, list) or not refs:
            raise ValueError('Omission requires a reason and existing decision sources')
        if not all(safe_local_path(root, ref, require_file=True) for ref in refs):
            raise ValueError('Unsafe or missing omission decision source')
    return declaration


def check(root, work_id, milestone_id=None):
    root = Path(root).resolve()
    results = []
    def record(level, file, issue):
        results.append({'level': level, 'path': str(file), 'message': issue})
    try:
        path = resolve_feature_workspace(root, work_id, milestone_id)
    except ValueError as error:
        record('ERROR', 'artifacts/', str(error))
        return results
    base = path.relative_to(root).as_posix()
    feature = path / 'requirements.md'
    planning = None
    if feature.is_symlink() or not feature.is_file():
        record('ERROR', base + '/requirements.md', 'Missing or unsafe canonical requirements record')
    else:
        planning = feature.read_text(encoding='utf-8')
        for heading in ('## Work identity and scope', '## Behavioral specification'):
            if heading not in planning:
                record('ERROR', base + '/requirements.md', 'Missing required section: ' + heading)
        if work_id not in planning:
            record('WARNING', base + '/requirements.md', 'Canonical requirements do not mention work ID')
    for level, message in check_project_indexes(root):
        record(level, 'docs/project/', message)
    if planning is not None:
        try:
            from living_specs import preview
            delta = preview(root, work_id, planning)
            if delta['status'] in ('STALE_BASE', 'REVIEW_REQUIRED'):
                record('WARNING', base + '/requirements.md', 'Requirement delta needs reconciliation: ' + delta['status'])
        except (ValueError, OSError, TypeError) as error:
            record('ERROR', base + '/requirements.md', 'Invalid requirement delta: ' + str(error))
    omitted = {}
    if planning is not None:
        try:
            omitted = stage_omissions(root, planning)
        except (ValueError, TypeError) as error:
            record('ERROR', base, str(error))
    texts = {}
    task_data = None
    for name in STAGES:
        f = path / name
        rel = base + '/' + name
        if not f.is_file():
            if name in omitted:
                continue
            record('WARNING', rel, 'Missing stage artifact (may be work in progress)')
            continue
        if f.is_symlink() or not f.resolve().is_relative_to(path.resolve()):
            record('ERROR', rel, 'Unsafe artifact symlink')
            continue
        if name == 'implementation-tasks.yaml':
            try:
                loader, fresh = task_runtime()
                task_data, _ = loader(f, root)
                if task_data['work_id'] != work_id:
                    raise ValueError('YAML work ID differs from selected work')
                for task in task_data['tasks']:
                    if not fresh(task, path, root, _state=(task_data, path)):
                        record('ERROR', rel, task['id'] + ': stale independent verification')
            except (ValueError, OSError) as exc:
                record('ERROR', rel, str(exc))
            continue
        t = planning if name == 'requirements.md' and planning is not None else f.read_text(encoding='utf-8')
        texts[name] = t
        meta = frontmatter(t)
        if meta is None:
            record('WARNING', rel, 'No parseable YAML-style frontmatter; use project convention or add metadata')
        else:
            current_id = meta.get('feature_id', meta.get('work_id', 'UNKNOWN'))
            if current_id not in (work_id, 'UNKNOWN', 'TBD'):
                record('ERROR', rel, 'feature_id does not match selected feature')
            if current_id in ('UNKNOWN', 'TBD'):
                record('WARNING', rel, 'feature ID unresolved')
            for field in ('status', 'owner', 'source_refs', 'last_reviewed'):
                if not meta.get(field):
                    record('WARNING', rel, 'Missing metadata field: ' + field)
            if meta.get('source_refs') in ('[]', 'UNKNOWN'):
                record('WARNING', rel, 'No concrete source_refs')
        unfinished = document_status(t) in ('NOT_STARTED', 'STARTER') or document_placeholders(t)
        if unfinished or re.search(r'\[(?:ID|source|actual environment|evidence|check|path|skill)\]', t, re.I):
            record('WARNING', rel, 'Template placeholders remain; review completeness')
        if unfinished and document_status(t) in ('ACCEPTED', 'APPROVED', 'COMPLETED', 'DONE'):
            record('ERROR', rel, 'Completed or accepted artifact still contains template placeholders')
        context_blocks = list(CONTEXT_BLOCK.finditer(t))
        if len(context_blocks) > 1:
            record('ERROR', rel, 'More than one inline context record is ambiguous')
        for match in context_blocks:
            try:
                context = json.loads(match.group(1))
            except (ValueError, UnicodeError) as error:
                record('ERROR', rel, 'Invalid inline context JSON: ' + str(error))
                continue
            for level, message in check_context_record(context, root, work_id, rel):
                record(level, rel, message)
        for raw in re.findall(r'\[[^\]]*\]\((<[^>]+>|[^)]+)\)', t):
            dest = raw.strip('<>').split('#')[0].strip()
            if not dest or '://' in dest or dest.startswith(('mailto:', '#', '{{')):
                continue
            if not (f.parent / dest).exists():
                record('WARNING', rel, 'Broken local Markdown link: ' + dest)
    if 'requirements.md' in texts and 'test-specification.md' in texts:
        acs = set(AC.findall(texts['requirements.md']))
        tests = set(AC.findall(texts['test-specification.md']))
        for ac in sorted(acs - tests):
            record('WARNING', base + '/test-specification.md',
                   'No planned test reference for acceptance criterion ' + ac)
        if not acs:
            record('WARNING', base + '/requirements.md',
                   'No numbered AC identifiers found; cannot assess linkage')
    if 'verification-report.md' in texts:
        t = texts['verification-report.md']
        if re.search(r'\bAPPROVED\b', t, re.I) and not re.search(r'\bNOT_APPROVED\b', t, re.I):
            record('WARNING', base + '/verification-report.md',
                   'Approval claim requires independent authorized reviewer evidence')
        if re.search(r'\|\s*PASS\s*\|', t, re.I) and not re.search(r'(?i)(exit code|log path|evidence reference|ci run|artifact ref)', t):
            record('WARNING', base + '/verification-report.md',
                   'PASS shown without discoverable execution evidence context')
    # Parse structured table rows; mentions in prose never prove a link.
    def rows(doc):
        output = []
        for line in texts.get(doc, '').splitlines():
            if line.lstrip().startswith('|'):
                fields = [x.strip().strip('`') for x in line.strip().strip('|').split('|')]
                if not all(set(x) <= set('-: ') for x in fields):
                    output.append(fields)
        return output

    ac_coverage_rows = rows('test-specification.md')
    evidence_rows = rows('verification-report.md')
    specs = set(AC.findall(texts.get('requirements.md', '')))
    tests_by_ac = {}
    for fields in ac_coverage_rows:
        for ac in AC.findall(' '.join(fields[:3])):
            tests_by_ac.setdefault(ac, set()).update(TEST_ID.findall(' '.join(fields)))
    for ac in sorted(specs):
        if ac not in tests_by_ac or not tests_by_ac[ac]:
            record('WARNING', 'test-specification.md', 'No structured test mapping for ' + ac)
    planned = set(TEST_ID.findall(texts.get('test-specification.md', '')))
    implemented = set()
    if task_data:
        for task in task_data['tasks']:
            implemented.update(task['spec']['tests'])
    for test in sorted(planned - implemented):
        if task_data:
            record('WARNING', 'implementation-tasks.yaml', 'Planned test not linked from a structured implementation task: ' + test)
    for fields in evidence_rows:
        if len(fields) >= 9 and TEST_ID.fullmatch(fields[0]):
            test, ac, state, cmd, exitcode, timestamp, environment, revision, evidence = fields[:9]
            if state.upper() in ('PASSED', 'PASS'):
                missing = [key for key, value in [('command', cmd), ('exit code', exitcode),
                    ('UTC timestamp', timestamp), ('environment', environment),
                    ('revision', revision), ('evidence', evidence)]
                    if not value or value.upper() in ('UNKNOWN', 'NOT_RUN', '—', '-', 'N/A')]
                if missing:
                    record('ERROR', 'verification-report.md', test + ' claims PASSED without ' + ', '.join(missing))
                else:
                    # Local relative evidence paths must actually exist. Immutable CI URLs need independent checking.
                    if '://' not in evidence and not (path / evidence).is_file():
                        record('ERROR', 'verification-report.md', test + ' evidence file is missing: ' + evidence)
                    if test not in planned:
                        record('ERROR', 'verification-report.md', 'Passed test missing from planned scenarios: ' + test)
    if re.search(r'(?im)^\s*(?:approval|engineering_approval):\s*APPROVED\s*$', texts.get('verification-report.md', '')):
        record('WARNING', 'verification-report.md', 'Approval field requires separately recorded reviewer identity and decision')
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', default='.')
    parser.add_argument('--feature-id', '--work-id', dest='feature_id', required=True)
    parser.add_argument('--milestone-id', help='Optionally verify milestone membership; not required for standalone work')
    parser.add_argument('--strict', action='store_true', help='Treat warnings as failures')
    parser.add_argument('--json', action='store_true', help='Print a JSON report')
    args = parser.parse_args()
    try:
        findings = check(args.root, args.feature_id, args.milestone_id)
    except (OSError, ValueError) as error:
        parser.exit(2, 'Artifact validation failed: ' + str(error) + '\n')
    errors = sum(f['level'] == 'ERROR' for f in findings)
    warnings = sum(f['level'] == 'WARNING' for f in findings)
    result = {'work_id': args.feature_id, 'feature_id': args.feature_id, 'milestone_id': args.milestone_id, 'errors': errors, 'warnings': warnings,
              'structural_status': 'FAIL' if errors or (args.strict and warnings) else 'PASS',
              'engineering_approval': 'NOT_EVALUATED', 'findings': findings}
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        for f in findings:
            print('{level}: {path}: {message}'.format(**f))
        print('Structure: {} | errors={} warnings={} | approval=NOT_EVALUATED'.format(
            result['structural_status'], errors, warnings))
    return 1 if errors or (args.strict and warnings) else 0


if __name__ == '__main__':
    raise SystemExit(main())
