"""Canonical work artifact structural & traceability checks (3-tier severities, single-source headings)."""
from __future__ import annotations

import json
import re
from pathlib import Path

from ..workflow.workspace import check_milestone, resolve_task_file, resolve_work
from ..context.sources import read_source
from ..common import (
    is_starter,
    markdown_has_content,
    document_placeholders,
    document_status,
    json_object,
    shared_dir,
)
from ..errors import INFO, MUST_BLOCK, SHOULD_WARN
from ..tasks.freshness import freshness_details
from ..tasks.store import load as load_task_file
from .context_records import CONTEXT_BLOCK, check_context_record, safe_local_path

STAGES = ('requirements.md', 'technical-design.md', 'test-specification.md',
          'implementation-tasks.json', 'verification-report.md')
AC = re.compile(r'\bAC-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*\b')
TEST_ID = re.compile(r'\bTEST-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*\b')
APPLICABILITY_BLOCK = re.compile(r'^```devflow-stage-applicability-json[ \t]*\n(.*?)\n```[ \t]*$', re.M | re.S)


def frontmatter(text: str) -> dict | None:
    from ..okf import parse_yaml_frontmatter

    meta, _, err = parse_yaml_frontmatter(text)
    if err or meta is None:
        return None
    return meta


def document_facts(text):
    """Parse facts once; callers decide applicability and approval policy."""
    meta = frontmatter(text)
    normalized = {k.lower(): v for k, v in (meta or {}).items()}
    return meta, document_status(text, metadata=normalized), normalized.get('approval'), document_placeholders(text)


def load_artifact_headings() -> dict:
    spec_path = shared_dir() / 'schemas' / 'artifact-headings.json'
    if spec_path.is_file():
        return json.loads(spec_path.read_text(encoding='utf-8'))
    return {}


def stage_omissions(root: Path | str, text: str) -> dict:
    blocks = APPLICABILITY_BLOCK.findall(text)
    if not blocks:
        if re.search(r'^```devflow-stage-applicability-json\b', text, re.M):
            raise ValueError('Unclosed or malformed stage applicability block')
        return {}
    if len(blocks) != 1 or len(blocks[0].encode('utf-8')) > 16_384:
        raise ValueError('Expected one stage applicability declaration of at most 16 KiB')
    data = json_object(blocks[0], duplicate_label='Duplicate stage applicability key: ')
    allowed_keys = {'technical-design.md', 'test-specification.md', 'implementation-tasks.json'}
    omissions = {}
    for key, val in data.items():
        if key not in allowed_keys or not isinstance(val, dict) or set(val) != {'reason', 'source_refs'}:
            raise ValueError('Invalid stage omission entry: ' + str(key))
        if not isinstance(val['reason'], str) or not val['reason'].strip():
            raise ValueError('Stage omission requires nonempty reason: ' + key)
        refs = val['source_refs']
        if not isinstance(refs, list) or not refs or len(refs) > 16 or any(not isinstance(r, str) or not safe_local_path(root, r, require_file=True) for r in refs):
            raise ValueError('Stage omission requires existing safe source_refs: ' + key)
        omissions[key] = val
    return omissions


def _check_verification(task_data, work, base, trace, record, rel):
    cache = {}
    for task in task_data['tasks']:
        is_fresh, stale_reasons = freshness_details(task, work, base, _state=(task_data, work), _cache=cache)
        if trace is not None:
            trace.append({'task_id': task['id'], 'ac': task['spec']['ac'], 'tests': task['spec']['tests'],
                          'changed_files': task['execution']['changed_files'],
                          'execution': task['execution']['status'],
                          'verification': task['verification']['status'] if is_fresh else 'stale',
                          'report': task['verification']['report'],
                          'checks': [{k: c.get(k) for k in ('id', 'result', 'evidence', 'revision')}
                                     for c in task['execution']['checks']]})
        if not is_fresh:
            detail = '; '.join(f'{r["path"]}: {r["reason"]}' for r in stale_reasons[:3])
            record(MUST_BLOCK, rel, f'{task["id"]}: stale independent verification ({detail})', 'STALE_VERIFICATION')


def _check_test_coverage(texts, task_data, work, rel_base, record):
    if 'requirements.md' in texts and 'test-specification.md' in texts:
        acs = set(AC.findall(texts['requirements.md']))
        tests = set(AC.findall(texts['test-specification.md']))
        for ac in sorted(acs - tests):
            record(SHOULD_WARN, rel_base + '/test-specification.md', 'No planned test reference for ' + ac, 'AC_TEST_GAP')

    from ..tasks.verification import ocr_coverage_issue, passing_assessment, report_rows
    planned = set(TEST_ID.findall(texts.get('test-specification.md', '')))
    if task_data:
        implemented = {tid for task in task_data['tasks'] for tid in task['spec']['tests']}
        for test in sorted(planned - implemented):
            record(SHOULD_WARN, rel_base + '/implementation-tasks.json', 'Planned test not linked from any task: ' + test, 'TEST_TASK_GAP')
    seen_tests: dict[str, str] = {}
    utc_re = re.compile(r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z$')
    report = texts.get('verification-report.md', '')
    if passing_assessment(report):
        issue = ocr_coverage_issue(report)
        if issue:
            record(MUST_BLOCK, rel_base + '/verification-report.md', issue, 'OCR_COVERAGE')
    for fields in report_rows(report):
        if len(fields) >= 9 and TEST_ID.fullmatch(fields[0]):
            test, _, state, cmd, exitcode, timestamp, environment, revision, ev_path = fields[:9]
            norm_state = state.upper()
            if test in seen_tests:
                record(MUST_BLOCK, rel_base + '/verification-report.md', f'Duplicate test result row for {test}', 'DUPLICATE_TEST_RESULT')
            seen_tests[test] = norm_state
            if norm_state == 'PASS':
                missing = [k for k, v in (('command', cmd), ('exit code', exitcode), ('UTC timestamp', timestamp),
                                          ('environment', environment), ('revision', revision), ('evidence', ev_path))
                           if not v or v.upper() in ('UNKNOWN', 'NOT_RUN', '—', '-', 'N/A')]
                if missing:
                    record(MUST_BLOCK, rel_base + '/verification-report.md', f'{test} claims PASS without {", ".join(missing)}', 'UNSUPPORTED_PASS')
                elif exitcode.strip() != '0':
                    record(MUST_BLOCK, rel_base + '/verification-report.md', f'{test} claims PASS with non-zero exit code: {exitcode}', 'INVALID_PASS_EXIT_CODE')
                elif not utc_re.fullmatch(timestamp.strip()):
                    record(MUST_BLOCK, rel_base + '/verification-report.md', f'{test} PASS row requires ISO-8601 UTC timestamp: {timestamp}', 'INVALID_TIMESTAMP')
                elif '://' in ev_path:
                    if not ev_path.startswith('https://'):
                        record(MUST_BLOCK, rel_base + '/verification-report.md', f'{test} remote evidence URL must use https://: {ev_path}', 'UNSAFE_EVIDENCE_URL')
                    elif planned and test not in planned:
                        record(MUST_BLOCK, rel_base + '/verification-report.md', 'Passed test missing from planned scenarios: ' + test, 'UNPLANNED_TEST')
                else:
                    if not safe_local_path(work, ev_path):
                        record(MUST_BLOCK, rel_base + '/verification-report.md', f'{test} evidence path escapes work workspace: {ev_path}', 'UNSAFE_EVIDENCE')
                    elif not (work / ev_path).is_file():
                        record(MUST_BLOCK, rel_base + '/verification-report.md', f'{test} evidence file missing: {ev_path}', 'MISSING_EVIDENCE')
                    elif (work / ev_path).stat().st_size == 0:
                        record(MUST_BLOCK, rel_base + '/verification-report.md', f'{test} evidence file is empty: {ev_path}', 'EMPTY_EVIDENCE')
                    elif planned and test not in planned:
                        record(MUST_BLOCK, rel_base + '/verification-report.md', 'Passed test missing from planned scenarios: ' + test, 'UNPLANNED_TEST')


def check_work_artifacts(root: Path | str, work_id: str, milestone_id: str | None = None, *, trace=None, spec=False, review=None, observed=None) -> list[dict]:
    base = Path(root).resolve()
    findings = []

    def record(severity: str, path: str, message: str, code: str = 'ARTIFACT_FINDING') -> None:
        findings.append({'severity': severity, 'code': code, 'path': path, 'message': message})

    try:
        work = resolve_work(base, work_id)
        if milestone_id is not None:
            check_milestone(base, work, work_id, milestone_id)
    except ValueError as exc:
        record(MUST_BLOCK, 'artifacts/', str(exc), 'WORKSPACE_ERROR')
        return findings

    rel_base = work.relative_to(base).as_posix()
    omitted = {}
    req_path = work / 'requirements.md'
    planning = None
    if req_path.is_file() and not req_path.is_symlink():
        try:
            planning, _ = read_source(base, rel_base + '/requirements.md')
        except (ValueError, OSError) as exc:
            record(MUST_BLOCK, rel_base + '/requirements.md', str(exc), 'UNREADABLE_ARTIFACT')
        else:
            try:
                omitted = stage_omissions(base, planning)
            except ValueError as exc:
                record(MUST_BLOCK, rel_base + '/requirements.md', 'Invalid stage applicability: ' + str(exc), 'INVALID_OMISSION')
            from ..workflow.living_specs import parse_delta
            try:
                parse_delta(planning, work_id)
            except ValueError as exc:
                record(MUST_BLOCK, rel_base + '/requirements.md', 'Invalid requirement delta: ' + str(exc), 'INVALID_DELTA')

    expected_headings = load_artifact_headings()
    texts = {}
    task_data = None
    for name in STAGES:
        f = work / name
        rel = rel_base + '/' + name
        if name == 'implementation-tasks.json':
            try:
                f = resolve_task_file(work)
                rel = rel_base + '/' + f.name
            except ValueError as exc:
                record(MUST_BLOCK, rel, str(exc), 'AMBIGUOUS_LEDGER')
                continue
        if not f.is_file():
            if name in omitted:
                record(INFO, rel, 'Stage omitted via valid stage-applicability declaration', 'STAGE_OMITTED')
                continue
            record(SHOULD_WARN, rel, 'Missing stage artifact (may be work in progress)', 'MISSING_STAGE')
            continue
        if f.is_symlink() or not f.resolve().is_relative_to(work.resolve()):
            record(MUST_BLOCK, rel, 'Unsafe artifact symlink', 'UNSAFE_SYMLINK')
            continue
        if name == 'implementation-tasks.json':
            try:
                task_data, _ = load_task_file(f, base)
                if task_data['work_id'] != work_id:
                    raise ValueError('Task ledger work ID differs from selected work')
                if observed is not None:
                    observed['ledger'] = task_data
                _check_verification(task_data, work, base, trace, record, rel)
            except (ValueError, OSError) as exc:
                record(MUST_BLOCK, rel, str(exc), 'INVALID_TASKS')
            continue
        if name == 'requirements.md' and planning is None:
            continue  # Already reported the read failure above.
        try:
            t = planning if name == 'requirements.md' else read_source(base, rel)[0]
        except (ValueError, OSError) as exc:
            record(MUST_BLOCK, rel, str(exc), 'UNREADABLE_ARTIFACT')
            continue
        texts[name] = t
        meta, status, _, placeholders = document_facts(t)
        if meta is None:
            record(SHOULD_WARN, rel, 'Missing YAML frontmatter metadata', 'MISSING_FRONTMATTER')
        else:
            cid = meta.get('work_id', 'UNKNOWN')
            if cid not in (work_id, 'UNKNOWN', 'TBD'):
                record(MUST_BLOCK, rel, 'work_id does not match selected work', 'WORK_ID_MISMATCH')
            elif cid in ('UNKNOWN', 'TBD'):
                record(SHOULD_WARN, rel, 'work_id unresolved', 'UNRESOLVED_ID')
        for heading in expected_headings.get(name, []):
            if not re.search(r'^##\s+' + re.escape(heading) + r'\s*$', t, re.M):
                record(SHOULD_WARN, rel, 'Missing expected section heading: ## ' + heading, 'MISSING_HEADING')
        unfinished = status == 'NOT_STARTED' or placeholders
        if unfinished and status in ('ACCEPTED', 'APPROVED', 'COMPLETED', 'DONE'):
            record(MUST_BLOCK, rel, 'Accepted artifact still contains template placeholders', 'PLACEHOLDER_IN_ACCEPTED')
        elif unfinished:
            record(SHOULD_WARN, rel, 'Template placeholders remain; review completeness', 'PLACEHOLDER')
        blocks = list(CONTEXT_BLOCK.finditer(t))
        if len(blocks) > 1:
            record(MUST_BLOCK, rel, 'More than one inline context record is ambiguous', 'DUPLICATE_CONTEXT_BLOCK')
        for match in blocks:
            try:
                ctx = json.loads(match.group(1))
            except (ValueError, UnicodeError) as exc:
                record(MUST_BLOCK, rel, 'Invalid inline context JSON: ' + str(exc), 'INVALID_CONTEXT_JSON')
                continue
            for sev, msg in check_context_record(ctx, base, work_id, rel):
                record(sev, rel, msg, 'CONTEXT_RECORD')
        for raw in re.findall(r'\[[^\]]*\]\((<[^>]+>|[^)]+)\)', t):
            dest = raw.strip('<>').split('#')[0].strip()
            if not dest or '://' in dest or dest.startswith(('mailto:', '#', '{{')):
                continue
            if not (f.parent / dest).exists():
                record(SHOULD_WARN, rel, 'Broken local Markdown link: ' + dest, 'BROKEN_LINK')

    if spec:
        from .specification import check_spec
        summary = check_spec(texts, rel_base, record, task_data)
        if review is not None:
            review.update(summary)

    _check_test_coverage(texts, task_data, work, rel_base, record)
    return findings


def check_docs(root: Path | str, *, check_okf: bool = False, knowledge=None) -> list[dict]:
    """Validate adopter docs/ frontmatter, acceptance hygiene, relative Markdown links, and optional OKF v0.3 rules."""
    from ..common import load_project_paths, project_file
    from ..okf import find_broken_links, parse_yaml_frontmatter, trust_findings, validate_okf_document

    base = Path(root).resolve()
    docs_rel = load_project_paths(base)['docs_root']
    docs_dir = project_file(base, docs_rel, required=False)
    findings = []
    if not docs_dir.is_dir() or docs_dir.is_symlink():
        return [{'severity': MUST_BLOCK, 'code': 'MISSING_DOCS_ROOT', 'path': docs_rel,
                 'message': f'Docs directory not found or unsafe: {docs_rel}'}]
    if check_okf and 'index.md' not in {e.name for e in docs_dir.iterdir()}:
        findings.append({'severity': SHOULD_WARN, 'code': 'OKF_MISSING_ROOT_INDEX', 'path': f'{docs_rel}/index.md',
                         'message': 'Bundle root index.md not found (recommended OKF v0.3 entry point)'})
    for md in sorted(docs_dir.rglob('*.md')):
        if md.is_symlink() or not md.is_file():
            continue
        rel = md.relative_to(base).as_posix()
        text = md.read_text(encoding='utf-8', errors='replace')
        meta, body, parse_err = parse_yaml_frontmatter(text)
        low_meta = {k.lower(): v for k, v in meta.items()} if isinstance(meta, dict) else {}
        status = document_status(text, metadata=low_meta)
        if knowledge is not None and not parse_err:
            knowledge.add(rel, status, low_meta, body)
        if parse_err:
            findings.append({'severity': MUST_BLOCK, 'code': 'OKF_INVALID_YAML', 'path': rel, 'message': parse_err})
        elif not low_meta:
            if check_okf or not is_starter(text):
                findings.append({'severity': SHOULD_WARN, 'code': 'MISSING_FRONTMATTER', 'path': rel, 'message': 'Missing YAML frontmatter metadata'})
        else:
            if status == 'ACCEPTED':
                if (str(low_meta.get('approval') or '').upper() == 'NOT_APPROVED'
                        or document_placeholders(text) or not markdown_has_content(body)):
                    findings.append({'severity': MUST_BLOCK, 'code': 'UNSUPPORTED_ACCEPTANCE', 'path': rel,
                                     'message': 'ACCEPTED document has no content, NOT_APPROVED or unresolved placeholders'})
            if check_okf:
                okf_findings, _ = validate_okf_document(meta, body, rel, is_root_index=(md.parent == docs_dir and md.name == 'index.md'))
                findings.extend(okf_findings)
            else:
                tf, _ = trust_findings(low_meta, rel)
                findings.extend(tf)
        findings.extend(find_broken_links(base, md, body if meta is not None else text, rel, code='BROKEN_DOC_LINK'))
    return findings
