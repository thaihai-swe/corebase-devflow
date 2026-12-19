"""Read-only project knowledge projection. No inferred authority or network retrieval."""
from __future__ import annotations

import posixpath
import re
from pathlib import Path
from urllib.parse import unquote

from .common import load_project_paths, relative_parts, valid_identifier
from .context.sources import read_source, safe_file
from .errors import SHOULD_WARN
from .limits import IMPACT_MAX_NODES, MAX_FRESHNESS_ENTRIES


class KnowledgeMap:
    def __init__(self, project, paths=(), team=None):
        if team is not None and not valid_identifier(team):
            raise ValueError('Expected a team identifier')
        self.team = team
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
        owner_team = meta.get('team')
        if owner_team is not None and not valid_identifier(owner_team):
            self.warn(doc, 'TEAM_INVALID', 'Expected a team identifier')
        elif self.team and owner_team and self.team != owner_team:
            return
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
        if (doc.startswith((self.docs + '/project/memory/', self.docs + '/knowledge/')) and meta.get('type') == 'KnowledgeRecord'
                and status not in ('SUPERSEDED', 'NOT_STARTED')):
            self.corrections(doc, body, status, meta.get('approval'))
        team_index = (valid_identifier(owner_team) and
                      doc == f'{self.docs}/project/teams/{owner_team}/conventions.md')
        if (doc in (self.docs + '/project/conventions.md', self.docs + '/engineering/conventions.md') or team_index) and status not in ('NOT_STARTED', 'SUPERSEDED'):
            self.standards(doc, body, status, meta.get('approval'))

    def corrections(self, doc, body, status, approval):
        from .validators.specification import missing, rows
        for section, cells in rows(body):
            if section != 'correction follow-up' or cells[0] == 'Cue' or not cells[0].strip('-: '):
                continue
            if len(cells) != 6 or any(missing(c) for c in cells[:4]):
                self.warn(doc, 'CORRECTION_INVALID', 'Expected cue, scope, prevention, owner and follow-up counts')
                continue
            cue, scope, prevention, owner, repeats, opportunities = cells
            try:
                relative_parts(scope.rstrip('/'))
            except ValueError:
                self.warn(doc, 'CORRECTION_INVALID', 'Expected project-relative scope')
                continue
            if self.paths and not any(p == scope or (scope.endswith('/') and p.startswith(scope)) for p in self.paths):
                continue
            if not all(re.fullmatch(r'[0-9]{1,9}', x) for x in (repeats, opportunities)) or int(repeats) > int(opportunities):
                self.warn(doc, 'CORRECTION_INVALID', 'Expected repeat count within observed opportunities')
                continue
            sources = [e for e in self.result['edges'] if e['from'] == doc and e['kind'] == 'source']
            reviewed = (status == 'ACCEPTED' and approval == 'APPROVED' and sources
                        and all(e['state'] == 'CURRENT_AS_CHECKED' for e in sources))
            self.result.setdefault('corrections', []).append({
                'record': doc, 'cue': cue, 'scope': scope, 'prevention': prevention, 'owner': owner,
                'repeats': int(repeats), 'opportunities': int(opportunities),
                'use': 'INSPECT_SOURCE' if reviewed and not int(repeats) else 'REVIEW_REQUIRED',
            })
            if int(repeats):
                self.warn(doc, 'CORRECTION_RECURRED', 'Reassess prevention with the owner: ' + cue)

    def standards(self, doc, body, status, approval):
        active = False
        seen = {r['id']: r for r in self.result['standards']}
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
