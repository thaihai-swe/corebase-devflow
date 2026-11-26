"""Explicit, bounded, regenerable Markdown/Python symbol index.

Only paths, hashes, heading names and Python symbol coordinates are persisted.
No prose, secrets, embeddings, or model-context state are cached.
"""
import ast
import json
import os
import re
import tempfile
from pathlib import Path
from context_sources import safe_file, read_source, redact, MAX_SOURCE_BYTES
from common import bounded_json

SCHEMA = 'devflow-derived-context-index-v1'
CACHE_REL = '.corebase-devflow/cache/context-index-v1.json'

def index_sources(project, paths, write_cache=False):
    if not isinstance(paths, list) or len(paths) > 64 or any(not isinstance(x, str) for x in paths):
        raise ValueError('Provide at most 64 explicit source paths')
    if type(write_cache) is not bool:
        raise ValueError('write_cache must be Boolean')
    project = Path(project).resolve()
    cache_path = safe_file(project, CACHE_REL, False)
    prior = {}
    if cache_path.is_file():
        if cache_path.stat().st_size <= 256000:
            try:
                data = bounded_json(cache_path, 256000)
                if data.get('schema') == SCHEMA and isinstance(data.get('sources'), list):
                    prior = {v['path']:v for v in data['sources'] if isinstance(v, dict)
                             and isinstance(v.get('path'), str) and isinstance(v.get('sha256'), str)
                             and isinstance(v.get('items'), list)}
            except (OSError, ValueError, KeyError, TypeError):
                prior = {}
    found, reused = [], 0
    for path in dict.fromkeys(paths):
        source = safe_file(project, path)
        if source.suffix.lower() not in ('.md', '.py'):
            raise ValueError('Index supports only Markdown and Python: ' + path)
        text, digest = read_source(project, path, MAX_SOURCE_BYTES)
        old = prior.get(path)
        if old and old.get('sha256') == digest:
            # Validate cached shape; cache is an optimization, not authority.
            items = old.get('items')
            if len(items) <= 500 and all(isinstance(i,dict) and
                set(i) == {'kind', 'name', 'line'} and
                i['kind'] in ('heading', 'function', 'class') and
                isinstance(i['name'],str) and len(i['name']) <= 180 and
                type(i['line']) is int and i['line'] > 0 for i in items):
                found.append({'path':path, 'sha256':digest, 'items':items})
                reused += 1
                continue
        items = []
        if source.suffix.lower() == '.md':
            fenced = False
            for line, value in enumerate(text.splitlines(), 1):
                if re.match(r'^\s*(```|~~~)', value):
                    fenced = not fenced
                    continue
                if not fenced:
                    match = re.match(r'^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$', value)
                    if match:
                        items.append({'kind':'heading','name':redact(match.group(1).strip())[:180],'line':line})
        else:
            try:
                tree = ast.parse(text)
                for node in ast.walk(tree):
                    if isinstance(node, (ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
                        items.append({'kind':'class' if isinstance(node,ast.ClassDef) else 'function',
                                      'name':node.name[:180], 'line':node.lineno})
            except (SyntaxError, RecursionError):
                pass
        found.append({'path':path,'sha256':digest,'items':items[:500]})
    if write_cache:
        # The managed runtime owns this optional derived, disposable cache.
        folder = cache_path.parent
        safe_file(project, folder.relative_to(project).as_posix()+'/placeholder', False)
        folder.mkdir(parents=True, exist_ok=True)
        # Only persist explicitly selected paths; never inherit unrequested cache entries.
        payload = json.dumps({'schema':SCHEMA,'sources':found},
                             ensure_ascii=False, separators=(',',':')).encode('utf-8')
        if len(payload) > 256000:
            raise ValueError('Index cache exceeds 256 KiB; reduce scope')
        fd, name = tempfile.mkstemp(prefix='.context-', dir=str(folder))
        try:
            with os.fdopen(fd, 'wb') as handle:
                handle.write(payload)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(name,cache_path)
        finally:
            if os.path.exists(name):
                os.unlink(name)
    return {'schema':SCHEMA,'status':'RETRIEVED','source_count':len(found),
            'reused_cached_parses':reused,'cache_written':write_cache,
            'cache_path':CACHE_REL if write_cache else None, 'sources':found,
            'limitations':'Digest validation rereads bounded source bytes; cached metadata does not prove semantic relevance.'}
