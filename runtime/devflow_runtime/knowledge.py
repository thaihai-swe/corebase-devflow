"""Read-only project knowledge projection. No inferred authority or network retrieval."""
from __future__ import annotations

import posixpath
import re
from pathlib import Path
from urllib.parse import unquote

from .common import load_project_paths, relative_parts
from .context.sources import read_source, safe_file
from .errors import SHOULD_WARN
from .limits import IMPACT_MAX_NODES, MAX_FRESHNESS_ENTRIES


class KnowledgeMap:
    def __init__(self, project, paths=()):
        self.base = Path(project).resolve()
        self.docs = load_project_paths(self.base)['docs_root']
        self.paths = paths
        for path in paths:
            safe_file(self.base, path, False)
        self.digests = {}
        self.declarations = {}
        self.findings = []
        self.result = {'documents': [], 'edges': [], 'standards': [], 'approval': 'NOT_EVALUATED'}

    def warn(self, doc, code, message):
        self.findings.append({'severity': SHOULD_WARN, 'code': code, 'path': doc, 'message': message})

    def observe(self, path):
        if path not in self.digests:
            if len(self.digests) >= MAX_FRESHNESS_ENTRIES:
                raise ValueError('Knowledge source limit exceeded; narrow the declared source set')
            try:
                if not safe_file(self.base, path, False).is_file():
                    self.digests[path] = 'MISSING'
                else:
                    self.digests[path] = read_source(self.base, path)[1]
            except (ValueError, OSError):
                self.digests[path] = 'UNKNOWN'
        return self.digests[path]

    def source(self, doc, path, expected, kind):
        if not isinstance(path, str) or not path or '://' in path:
            self.warn(doc, 'KNOWLEDGE_UNKNOWN', 'Expected a project-relative source path')
            return 'UNKNOWN'
        observed = self.observe(path)
        if observed in ('UNKNOWN', 'MISSING'):
            state = observed
        elif not isinstance(expected, str) or not re.fullmatch(r'sha256:[a-f0-9]{64}', expected):
            state = 'UNKNOWN'
        else:
            state = 'CURRENT_AS_CHECKED' if observed == expected else 'CHANGED'
            first_doc, first_digest = self.declarations.setdefault(path, (doc, expected))
            if first_digest != expected:
                self.warn(doc, 'KNOWLEDGE_BASELINE_CONFLICT',
                          f'{path}: different recorded revision in {first_doc}; reconcile with owners')
        self.edge(doc, path, kind, state, observed)
        if state != 'CURRENT_AS_CHECKED':
            self.warn(doc, 'KNOWLEDGE_' + state, f'{path}: review source and dependent claims with the document owner')
        return state

    def edge(self, doc, path, kind, state, observed=None):
        if len(self.result['edges']) >= IMPACT_MAX_NODES:
            raise ValueError('Knowledge edge limit exceeded')
        self.result['edges'].append({'from': doc, 'to': path, 'kind': kind, 'state': state, 'observed': observed})

    def add(self, doc, status, meta, body):
        if len(self.result['documents']) >= IMPACT_MAX_NODES:
            raise ValueError('Knowledge document limit exceeded')
        self.result['documents'].append({'path': doc, 'status': status, 'owner': meta.get('owner') or meta.get('owner_skill') or 'UNKNOWN'})
        sources = meta.get('sources') or meta.get('source_refs') or []
        if not isinstance(sources, list):
            self.warn(doc, 'KNOWLEDGE_UNKNOWN', 'Expected a list of source references')
            sources = []
        for ref in sources:
            item = ref if isinstance(ref, dict) else {'path': ref}
            path = item.get('path') or item.get('uri')
            if isinstance(path, str) and '://' in path:
                self.edge(doc, '[external]', 'reference', 'NOT_CHECKED')
            else:
                self.source(doc, path, item.get('sha256'), 'source')
        for raw in re.findall(r'\[[^\]\n]*\]\(([^)\n]+)\)', body):
            ref = unquote(raw.split('#')[0].strip('<>'))
            if not ref or ':' in ref or ref.startswith('/'):
                continue
            target = posixpath.normpath(posixpath.join(posixpath.dirname(doc), ref))
            try:
                linked = safe_file(self.base, target, False)
            except (ValueError, OSError):
                self.warn(doc, 'KNOWLEDGE_UNKNOWN', 'Unsafe local link; inspect the document')
                continue
            self.edge(doc, target, 'link', 'PRESENT' if linked.exists() else 'MISSING')
        if doc == self.docs + '/project/conventions.md' and status not in ('NOT_STARTED', 'SUPERSEDED'):
            self.standards(doc, body, status, meta.get('approval'))

    def standards(self, doc, body, status, approval):
        active = False
        seen = {}
        for line in body.splitlines():
            if line.startswith('## '):
                active = line.startswith('## Standards Index')
            if not active or not line.strip().startswith('|'):
                continue
            cells = [v.strip().strip('`') for v in line.strip().strip('|').split('|')]
            if cells[0] == 'Standard ID' or not cells[0].strip('-: '):
                continue
            if len(cells) != 7:
                self.warn(doc, 'STANDARD_INVALID', 'Expected seven Standards Index columns')
                continue
            sid, scope, source, exemplar, declared, revision, trigger = cells
            roots = [s.strip() for s in scope.split(',')]
            try:
                for root in roots:
                    if root != '*':
                        relative_parts(root.rstrip('/'))
            except ValueError:
                self.warn(doc, 'STANDARD_INVALID', 'Invalid scope for ' + sid)
                continue
            if self.paths and not any(root == '*' or path == root or (root.endswith('/') and path.startswith(root))
                                      for root in roots for path in self.paths):
                continue
            state = self.source(doc, source, revision, 'standard')
            current = declared == 'VERIFIED' and state == 'CURRENT_AS_CHECKED' and status == 'ACCEPTED' and approval == 'APPROVED'
            row = {'id': sid, 'scope': roots, 'source': source, 'exemplar': exemplar, 'trigger': trigger,
                   'declared': declared, 'freshness': state, 'use': 'INSPECT_SOURCE' if current else 'REVIEW_REQUIRED'}
            if sid in seen:
                seen[sid]['use'] = row['use'] = 'REVIEW_REQUIRED'
                self.warn(doc, 'STANDARD_CONFLICT', 'Duplicate standard: ' + sid)
            if row['use'] == 'REVIEW_REQUIRED':
                self.warn(doc, 'STANDARD_REVIEW', 'Review before reuse: ' + sid)
            seen[sid] = row
            self.result['standards'].append(row)
