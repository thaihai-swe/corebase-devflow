"""Validate embedded devflow-context-json provenance and review records."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

from ..common import bounded_read, document_status, kit_root, markdown_has_content, project_file
from ..errors import MUST_BLOCK, SHOULD_WARN
from ..limits import MAX_SOURCE_BYTES
from .contracts import load_contract

CONTEXT_STATES = {'CURRENT_AS_CHECKED', 'CHANGED', 'UNKNOWN', 'CONFLICTED', 'MISSING', 'SUPERSEDED'}
TREE_STATES = {'CLEAN', 'DIRTY', 'UNKNOWN'}
OUTPUT_STATES = {'DONE_WITH_EVIDENCE', 'PARTIAL', 'BLOCKED'}
EVIDENCE_STATES = {'PASS', 'FAIL', 'BLOCKED', 'NOT_RUN', 'DEFERRED', 'WAIVED'}
CONTEXT_BLOCK = re.compile(r'```devflow-context-json\s*\n(.*?)\n```', re.S)


def safe_local_path(root: Path | str, locator: str, require_file: bool = False) -> bool:
    try:
        project_file(root, locator, required=require_file)
        return True
    except (ValueError, OSError):
        return False


def unresolved_document_source(root: Path | str, locator: str) -> str | None:
    if not safe_local_path(root, locator, require_file=True) or Path(locator).suffix.lower() != '.md':
        return None
    try:
        raw = bounded_read(Path(root) / locator, MAX_SOURCE_BYTES + 1)
        if len(raw) > MAX_SOURCE_BYTES:
            return 'resolved Markdown source exceeds bounded inspection ' + locator
        content = raw.decode('utf-8')
        if document_status(content) == 'NOT_STARTED' or not markdown_has_content(content):
            return 'unfinished document cannot resolve context role: ' + locator
    except (OSError, ValueError, UnicodeError) as exc:
        return 'cannot inspect resolved context source ' + locator + ': ' + str(exc)
    return None


def check_context_record(context: dict, root: Path | str, work_id: str, rel: str) -> list[tuple[str, str]]:
    if not isinstance(context, dict):
        return [(MUST_BLOCK, 'devflow-context-json must be a JSON object')]
    findings = []
    allowed = {
        'work_id', 'producing_skill', 'artifact_path', 'output_status', 'evidence_status',
        'working_tree', 'sources', 'input_resolution', 'blockers', 'suggested_next_manual_skill',
        'context_assurance', 'change_assessment', 'verification_axes', 'context_metrics',
        'implementation_context', 'task_id', 'task_snapshot', 'recheck_required', 'source_snapshot',
    }
    extra = sorted(set(context) - allowed)
    if extra:
        findings.append((MUST_BLOCK, 'Unknown context keys: ' + ', '.join(extra)))
    required = {'work_id', 'producing_skill', 'artifact_path', 'output_status', 'evidence_status', 'sources', 'blockers'}
    missing = sorted(required - set(context))
    if missing:
        findings.append((MUST_BLOCK, 'Missing required context keys: ' + ', '.join(missing)))
    if context.get('work_id') and context['work_id'] != work_id:
        findings.append((MUST_BLOCK, 'Context work_id mismatch'))
    if context.get('output_status') and context['output_status'] not in OUTPUT_STATES:
        findings.append((MUST_BLOCK, 'Invalid output_status'))
    if context.get('evidence_status') and context['evidence_status'] not in EVIDENCE_STATES:
        findings.append((MUST_BLOCK, 'Invalid evidence_status'))
    if context.get('working_tree') and context['working_tree'] not in TREE_STATES:
        findings.append((MUST_BLOCK, 'Invalid working_tree state'))
    if context.get('artifact_path'):
        if not safe_local_path(root, context['artifact_path']):
            findings.append((MUST_BLOCK, 'Unsafe artifact_path'))
        elif rel and Path(context['artifact_path']).as_posix() != Path(rel).as_posix():
            findings.append((MUST_BLOCK, 'Context artifact_path mismatch'))
    skill = context.get('producing_skill')
    contract = None
    if isinstance(skill, str):
        try:
            contract = load_contract(kit_root(), skill)
        except ValueError as exc:
            findings.append((MUST_BLOCK, 'Unknown producing_skill: ' + str(exc)))
    source_paths = set()
    sources = context.get('sources', [])
    if not isinstance(sources, list):
        findings.append((MUST_BLOCK, 'sources must be a list'))
    else:
        for src in sources:
            if not isinstance(src, dict):
                findings.append((MUST_BLOCK, 'Each source entry must be an object'))
                continue
            loc = src.get('path_or_uri')
            if not isinstance(loc, str) or not loc:
                findings.append((MUST_BLOCK, 'Source missing path_or_uri'))
                continue
            source_paths.add(loc)
            if '://' not in loc and loc != 'user-request':
                if not safe_local_path(root, loc):
                    findings.append((MUST_BLOCK, 'Unsafe local source path: ' + loc))
                    continue
                rev = src.get('revision_or_digest', 'UNKNOWN')
                if isinstance(rev, str) and re.fullmatch(r'sha256:[a-f0-9]{64}', rev):
                    target = Path(root) / loc
                    if not target.is_file():
                        findings.append((MUST_BLOCK, 'Digested local source missing: ' + loc))
                    else:
                        try:
                            raw = bounded_read(target, MAX_SOURCE_BYTES + 1)
                        except (OSError, ValueError):
                            findings.append((MUST_BLOCK, 'Unable to read local source: ' + loc))
                            continue
                        if len(raw) > MAX_SOURCE_BYTES:
                            findings.append((MUST_BLOCK, 'Local source exceeds size limit: ' + loc))
                            continue
                        actual = 'sha256:' + hashlib.sha256(raw).hexdigest()
                        if actual != rev:
                            findings.append((MUST_BLOCK, 'Local source digest mismatch: ' + loc))
            if src.get('observed_state') and src['observed_state'] not in CONTEXT_STATES:
                findings.append((MUST_BLOCK, 'Invalid source observed_state: ' + str(src['observed_state'])))
    ir = context.get('input_resolution')
    if ir is None:
        findings.append((SHOULD_WARN, 'Missing input_resolution in inline context record'))
    elif isinstance(ir, dict) and contract is not None:
        declared = {i['id']: i for i in contract['inputs']}
        for role, spec in declared.items():
            if spec['necessity'] in ('required', 'conditional') and role not in ir:
                findings.append((MUST_BLOCK, 'Missing input_resolution entry for ' + role))
        for role, entry in ir.items():
            if role not in declared:
                findings.append((MUST_BLOCK, 'Unknown input_resolution role: ' + role))
                continue
            st = entry.get('state') if isinstance(entry, dict) else None
            if declared[role]['necessity'] == 'required' and st == 'NOT_APPLICABLE':
                findings.append((MUST_BLOCK, 'Required input cannot be NOT_APPLICABLE: ' + role))
            if st == 'RESOLVED':
                refs = entry.get('source_refs', [])
                if not refs or any(r != 'user-request' and r not in source_paths for r in refs):
                    findings.append((MUST_BLOCK, 'RESOLVED role must link listed source_refs: ' + role))
                for r in refs:
                    unres = unresolved_document_source(root, r)
                    if unres:
                        findings.append((MUST_BLOCK, unres))
            elif st != 'NOT_APPLICABLE' and context.get('output_status') == 'DONE_WITH_EVIDENCE':
                findings.append((MUST_BLOCK, 'Unresolved input prohibits DONE_WITH_EVIDENCE: ' + role))
    return findings
