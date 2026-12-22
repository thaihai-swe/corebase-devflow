"""Generate a disposable offline view of one work item's declared relationships."""
from __future__ import annotations

import argparse
import base64
import hashlib
import os
import re
import sys
from collections import defaultdict
from html import escape
from pathlib import Path

from ..context.sources import git_snapshot, read_source, safe_file, scrub
from ..limits import IMPACT_MAX_EDGES, IMPACT_MAX_NODES
from ..tasks.verification import report_rows
from ..validators.artifacts import TEST_ID
from .impact import trace_graph
from .living_specs import visible_lines

STAGES = ('Business objective', 'Business rule', 'Requirement', 'Acceptance criterion',
          'Architecture decision', 'Design or component', 'Implementation', 'Test result',
          'Build artifact', 'Deployment', 'Production observation', 'Reviewed learning')
PREFIX = dict(zip('OBJ BR REQ AC ADR DESIGN IMPL TEST BUILD DEPLOY OBS LESSON'.split(), range(12)))
PREFIX.update(FR=2, NFR=2)
ID = re.compile(r'(?:' + '|'.join(PREFIX) + r')-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*')


def stage(key, node):
    if key.endswith('/technical-design.md'):
        return 5
    if key.startswith('id:'):
        return PREFIX.get(key[3:].split('-')[0])
    return {'task': 6, 'verification': 7, 'execution_evidence': 7}.get(node['kind'])


def collect(root, work_id, sources):
    nodes, edges, gaps, work = trace_graph(root, work_id)
    definitions = {}
    results = defaultdict(list)
    paths = [(work / name).relative_to(root).as_posix() for name in
             ('requirements.md', 'technical-design.md', 'test-specification.md', 'verification-report.md')]
    if len(sources) > 12:
        raise ValueError('Select at most 12 additional Markdown sources')
    recorded = {gap.split()[0] for gap in gaps if ' recorded as ' in gap}
    for path in dict.fromkeys(paths + list(sources)):
        if not path.endswith('.md'):
            raise ValueError('Expected a Markdown source')
        if not safe_file(root, path, False).is_file() and path not in sources:
            continue
        text, digest = read_source(root, path)
        if nodes.get('file:' + path, {}).get('sha256', digest) != digest:
            raise ValueError('Source changed during trace; retry')
        if path == paths[1]:
            nodes.setdefault('file:' + path, dict(kind='file', sha256=digest))
        for index, line in visible_lines(text.splitlines(keepends=True)):
            location = f'{path}:{index + 1}'
            if line.startswith('Trace:'):
                fields = [s.strip() for s in line[6:].split('|')]
                if len(fields) not in (2, 3) or not ID.fullmatch(fields[0]) or not fields[1] or len(line) > 512:
                    raise ValueError('Invalid Trace declaration at ' + location)
                key = 'id:' + fields[0]
                if key in definitions:
                    raise ValueError('Duplicate Trace declaration at ' + location)
                parents = fields[2].split() if len(fields) == 3 else []
                if any(not ID.fullmatch(p) for p in parents):
                    raise ValueError('Invalid Trace reference at ' + location)
                definitions[key] = (location, parents)
                nodes.setdefault(key, {'kind': 'declaration'}).update(title=fields[1], source=location)
            elif path == paths[-1]:
                row = next(report_rows(line), [])
                if len(row) == 9 and TEST_ID.fullmatch(row[0]):
                    key = 'id:' + row[0]
                    state = row[2].upper()
                    if state not in ('PASS', 'FAIL', 'BLOCKED', 'NOT_RUN'):
                        state = 'UNKNOWN'
                    results[key].append(f'{state} · revision {row[7][:80]} · {location}')
                    nodes.setdefault(key, {'kind': 'test'})
                    if state != 'PASS' and row[0] not in recorded:
                        gaps.append(f'{row[0]} reported {state} at {location}')
            if len(nodes) > IMPACT_MAX_NODES or len(gaps) + len(results) > IMPACT_MAX_EDGES:
                raise ValueError('Trace exceeds limits; narrow scope')
    for key, (location, parents) in definitions.items():
        for parent in parents:
            if 'id:' + parent not in nodes:
                gaps.append(f'Unresolved {parent} at {location}')
            else:
                edges.append(dict(source='id:' + parent, target=key, basis='Declared at ' + location))
            if len(edges) + len(gaps) > IMPACT_MAX_EDGES:
                raise ValueError('Too many trace relationships')
    # A declaration is more precise than a same-line mention of the same pair.
    declared = {(e['source'], e['target']) for e in edges if e['basis'].startswith('Declared at ')}
    edges = [e for e in edges if e['basis'] != 'Same-line traceability reference'
             or (e['source'], e['target']) not in declared]
    observed = {e['target'] for e in edges if e['source'].startswith('id:DEPLOY-')}
    deployed = {e['source'] for e in edges if e['target'].startswith('id:DEPLOY-')}
    mapped = {e['source'] for e in edges if e['target'].startswith('id:TEST-')}
    for key, node in nodes.items():
        if key.startswith('id:OBS-') and key not in observed:
            gaps.append(key[3:] + ' has no direct deployment reference')
        if key.startswith('id:BUILD-') and key not in deployed:
            gaps.append(key[3:] + ' has no direct deployment reference')
        if key.startswith('id:AC-') and key not in mapped:
            gaps.append(key[3:] + ' has no direct test link')
        if key.startswith('id:TEST-'):
            if len(results[key]) != 1:
                gaps.append(key[3:] + ' has no unique reported outcome')
            else:
                node['reported'] = results[key][0]
        if node.get('source_state') in ('CHANGED', 'MISSING_OR_UNKNOWN', 'STALE'):
            gaps.append(key + ': ' + node['source_state'])
    return nodes, edges, gaps


STYLE = '''
[hidden]{display:none!important}
:root{--ink:#192941;--muted:#506179;--line:#dce3eb;--accent:#00695f;--mint:#e3f5f0;--amber:#894900;--cream:#fff2d9}
*{box-sizing:border-box}body{margin:0;background:#f5f7fa;color:var(--ink);font:15px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",system-ui,sans-serif;overflow-wrap:anywhere}
main,.wrap{width:min(1200px,94%);margin:auto}header,.bar,.panel,dialog{background:white}header,.bar{border-bottom:1px solid var(--line)}
.brand,.flex,.record,nav,.stats,.bar .wrap{display:flex;align-items:center;gap:12px}.flex,.bar .wrap{justify-content:space-between}.brand{padding:15px 0;font-size:16px;letter-spacing:-.4px}.brand svg{width:32px;height:32px}.brand span{color:var(--muted);font-weight:400}
h1,h2,h3,p{margin:0}h1{font-size:clamp(24px,3vw,34px);letter-spacing:-1px;line-height:1.2;margin:9px 0}h2{font-size:19px;letter-spacing:-.4px}h3{font-size:15px}p,small,dt{color:var(--muted)}small{font-size:13px}
.hero{padding:28px 0;flex-wrap:wrap}.hero>div{min-width:0}.label,.phase,th{font-size:11px;letter-spacing:1.25px;text-transform:uppercase;font-weight:700;color:var(--muted)}.label{color:var(--accent)}
.stats{gap:0}.stats a{padding:0 24px;border-left:1px solid #ccd6e2;display:grid;font-size:13px;color:var(--muted)}.stats strong{font-size:25px;color:var(--ink);line-height:1.3}.stats a:last-child strong{color:var(--amber)}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}a,button,input{outline-offset:3px}button,input{font:inherit;color:inherit;border:1px solid #cdd6e0;border-radius:8px;padding:8px 12px;background:white}button{cursor:pointer}button:hover{background:var(--mint)}
.bar{position:sticky;top:0;z-index:2;border-top:1px solid var(--line)}nav{gap:24px}nav a{padding:16px 0 13px;color:var(--muted);font-size:14px;font-weight:600;border-bottom:3px solid transparent}nav a[aria-current]{color:var(--accent);border-color:currentColor}input{font-size:14px;width:220px}
main{padding:24px 0 50px}section{scroll-margin-top:110px;margin-bottom:24px}.intro{margin-bottom:18px}.intro p{font-size:14px;margin-top:4px}.layout{display:grid;grid-template-columns:minmax(0,1fr) 310px;gap:22px;align-items:start}
.panel,details,dialog{background:white;border:1px solid var(--line);border-radius:14px;box-shadow:0 2px 4px #19294105}.panel{overflow:hidden}.phase{background:#f9fafc;padding:11px 20px;border-block:1px solid var(--line)}.phase:first-child{border-top:none}
article{padding:14px 20px;display:grid;grid-template-columns:32px 170px minmax(0,1fr);gap:10px;align-items:center}article+article,.record+.record,.branch+.branch,.note+.note{border-top:1px solid #e9eef3}.num,.dot{border-radius:50%;display:grid;place-items:center;background:var(--mint);color:var(--accent);width:29px;height:29px;font-size:12px;font-weight:700}.empty .num{background:#f0f3f7;color:var(--muted)}article h3{font-size:14px}.record{padding:5px;gap:9px;flex-wrap:wrap;color:var(--ink);font-size:14px}.record:hover,.branch a:hover{background:#f1f9f8;text-decoration:none;border-radius:6px}.record:after{content:'›';color:var(--muted);font-size:18px;margin-left:auto}.title{flex:1 1 140px}.record small{width:100%}
code,.tag{font:600 12px/1.5 ui-monospace,Menlo,monospace;color:#33557f;background:#edf3fb;padding:3px 7px;border-radius:5px;max-width:100%}.tag{font:600 12px/1.5 system-ui;padding:4px 9px;border-radius:20px;color:var(--accent);background:var(--mint)}.warn,.dot{background:var(--cream);color:var(--amber)}.bad{background:#ffebeb;color:#9c2525}
aside .panel{padding:19px;margin-bottom:18px}aside .flex{margin-bottom:12px}.note{display:flex;gap:10px;padding:13px 0;font-size:14px;align-items:flex-start}.dot{width:20px;height:20px;flex:none}.notes{padding:6px 20px}.more{font-weight:600;font-size:14px;display:block;margin-top:10px}aside p,dd{font-size:14px}dt{font-size:12px;margin-top:12px}dd{margin:2px 0 0}dl{margin:0 0 15px}
.branch{display:grid;grid-template-columns:32% minmax(0,1fr);gap:16px;align-items:center;padding:18px}.branch>div{border-left:2px solid #a5d7ce;padding-left:18px}.branch p+p{margin-top:14px}.branch small,summary small{display:block}.branch a,td a{font-weight:600}table{border-collapse:collapse;width:100%;table-layout:fixed}th,td{text-align:left;padding:14px;border-bottom:1px solid var(--line);vertical-align:top}th{background:#f8fafc}
details{margin:8px 0;padding:16px;scroll-margin-top:120px}summary{cursor:pointer;font-weight:600}summary small{font-weight:400}.info{padding-top:12px}.rel{padding:10px 0;border-top:1px solid var(--line)}.rel small{display:block;margin-top:4px}dialog{padding:24px;color:inherit;width:min(540px,94%);max-height:86vh}dialog::backdrop{background:#101e35aa}dialog h2{margin-top:18px}dialog .flex{flex-wrap:wrap}#none{padding:24px;text-align:center}footer{border-top:1px solid var(--line);padding:18px 0;color:var(--muted);font-size:13px}
@media(max-width:980px){.layout{grid-template-columns:1fr}aside{display:grid;grid-template-columns:1fr 1fr;gap:14px}nav{gap:16px}.stats a{padding:0 14px}}
@media(max-width:730px){.hero{padding:18px 0}.brand span{display:none}.stats{width:100%;justify-content:space-between}.stats a{padding:0 10px}.stats strong{font-size:20px}.bar .wrap{display:block;padding-bottom:9px}nav{gap:4px;justify-content:space-between}nav a{font-size:13px;padding:11px 0 8px}input{width:100%;margin-top:7px;font-size:16px}main{padding-top:16px}article{grid-template-columns:30px minmax(0,1fr);gap:4px 9px;padding:12px}article>div{grid-column:2}.record{padding:4px 0}.record:after{display:none}aside{display:block}.branch{grid-template-columns:1fr}th,td{padding:8px;font-size:12px}.phase{padding-left:14px}.layout{gap:14px}}
@media print{.bar,button{display:none}.layout{display:block}section[hidden],article[hidden],.note[hidden],.branch[hidden],.group[hidden]{display:block!important}article,details{break-inside:avoid}}
'''

SCRIPT = '''
const all = selector => [...document.querySelectorAll(selector)];
const search = document.querySelector('input');
const modal = document.querySelector('dialog');
const historyKeys = [];
function filter(){
  const query = search.value.toLowerCase().trim();
  const current = document.querySelector('section:not([hidden])');
  const items = [...current.querySelectorAll('article,.branch,tbody tr,details,.note')];
  for(const item of items) item.hidden = !item.textContent.toLowerCase().includes(query);
  for(const group of current.querySelectorAll('.group')) group.hidden = !group.querySelector('article:not([hidden])');
  document.querySelector('#none').hidden = !query || items.some(i=>!i.hidden);
}
function view(){
  const id = location.hash.slice(1);
  const name = document.getElementById(id)?.closest('section')?.id || 'Lifecycle';
  for(const el of all('section')) el.hidden = el.id !== name;
  for(const el of all('nav a')){
    if(el.hash === '#'+name) el.setAttribute('aria-current','page'); else el.removeAttribute('aria-current');
  }
  search.value=''; search.placeholder='Search '+name.toLowerCase()+'…';filter();
  if(id.startsWith('n') && document.getElementById(id)) document.getElementById(id).open=true;
  else if(location.hash) document.querySelector('section:not([hidden])').scrollIntoView();
}
function inspect(key){
  const source=document.getElementById(key);
  modal.querySelector('h2').textContent=source.querySelector('summary').firstChild.textContent;
  modal.querySelector('.body').replaceChildren(source.querySelector('.info').cloneNode(true));
  modal.querySelector('.back').hidden=historyKeys.length<2;
  if(!modal.open) modal.showModal();
  modal.scrollTop=0; modal.querySelector('.close').focus();
}
document.addEventListener('click', e=>{
  const a=e.target.closest('a');
  if(!a || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
  if(a.hash.startsWith('#n')){e.preventDefault();historyKeys.push(a.hash.slice(1));inspect(historyKeys.at(-1));}
  else if(a.hash===location.hash){e.preventDefault();view();}
});
modal.querySelector('.close').onclick=()=>modal.close();
modal.querySelector('.back').onclick=()=>{historyKeys.pop();inspect(historyKeys.at(-1));};
modal.onclose=()=>historyKeys.length=0;
search.hidden=false;search.oninput=filter;
window.addEventListener('hashchange',view);view();
'''


def render(work_id, snapshot, graph, focus=None, example=False):
    nodes, edges, gaps = graph
    incoming, outgoing = defaultdict(list), defaultdict(list)
    for e in edges:
        incoming[e['target']].append((e['source'], e['basis']))
        outgoing[e['source']].append((e['target'], e['basis']))
    selected = set(nodes)
    if focus:
        matches = [k for k in nodes if k == focus or k.partition(':')[2] == focus]
        if len(matches) != 1:
            raise ValueError('Unknown or ambiguous focus; specify the full node key')
        selected = {matches[0]}
        for direction in (incoming, outgoing):
            seen = set()
            pending = matches.copy()
            while pending:
                key = pending.pop()
                if key not in seen:
                    seen.add(key)
                    pending.extend(k for k, _ in direction[key])
            selected.update(seen)
    keys = sorted(selected)
    anchors = {k: f'n{i}' for i, k in enumerate(keys)}
    def text(value):
        return escape(scrub(str(value))[:512])

    def link(k):
        return f'<a href="#{anchors[k]}">{text(k.removeprefix("id:"))}</a>'

    stages = [[] for _ in STAGES]
    for key in keys:
        number = stage(key, nodes[key])
        if number is not None:
            stages[number].append(key)
    views = ('Lifecycle', 'Graph', 'Matrix', 'Evidence', 'Gaps')
    title = text(work_id) + (' · ' + text(focus) if focus else '')
    headline = 'Prevent duplicate payment charges' if example else title
    badge = '<span class="tag warn">Sample data</span>' if example else ''
    notes = sorted(set(gaps))
    count = sum(e['source'] in selected and e['target'] in selected for e in edges)
    script_hash = base64.b64encode(hashlib.sha256(SCRIPT.encode()).digest()).decode()
    html = [f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'sha256-{script_hash}'; base-uri 'none'">
<title>{title} · Engineering traceability</title><style>{STYLE}</style></head><body>
<header><div class="wrap flex"><div class="brand"><svg viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="9" fill="#00695f"/><path stroke="white" stroke-width="2" fill="none" d="M9 8v16m0-6q14 0 14-10"/><g fill="white"><circle cx="9" cy="8" r="3"/><circle cx="9" cy="24" r="3"/><circle cx="23" cy="8" r="3"/></g></svg><b>CoreBase DevFlow</b><span>/ &nbsp; Engineering traceability</span></div>{badge}</div></header>
<div class="wrap flex hero"><div><div class="label">Work item {title if example else ''}</div><h1>{headline}</h1></div>
<div class="stats"><a href="#Evidence"><strong>{len(keys)}</strong>Records</a><a href="#Graph"><strong>{count}</strong>Links</a><a href="#Gaps"><strong>{len(notes)}</strong>Review notes</a></div></div>
<div class="bar"><div class="wrap"><nav aria-label="Report views">''',
            *(f'<a href="#{v}">{v}</a>' for v in views),
            '</nav><input type="search" hidden aria-label="Search this view"></div></div><main>',
            '<p id="none" class="panel" hidden role="status">No matching records. Try another name or ID.</p>']

    def section(name, heading, hint):
        html.append(f'<section id="{name}"><div class="intro"><h2>{heading}</h2><p>{hint}</p></div>')

    def note(message):
        return f'<div class="note"><span class="dot">!</span><div>{text(message)}</div></div>'

    section('Lifecycle', 'Work lifecycle', 'Select a record to inspect its source and links. Stage order does not imply a dependency.')
    html.append('<div class="layout"><div class="panel">')
    phases = {0: 'Business intent', 2: 'Specification', 4: 'Solution', 6: 'Implementation & testing',
              8: 'Delivery', 10: 'Production & learning'}
    for i, group in enumerate(stages):
        if i in phases:
            html.append(f'<div class="group"><div class="phase">{phases[i]}</div>')
        css = '' if group else 'empty'
        html.append(f'<article class="{css}"><span class="num">{i+1:02}</span><h3>{STAGES[i]}</h3><div>')
        for key in group:
            node = nodes[key]
            facts = ' · '.join(f'{k}: {text(node[k])}' for k in ('execution', 'verification', 'result', 'status', 'source_state') if k in node)
            html.append(f'<a class="record" href="#{anchors[key]}"><code>{text(key.removeprefix("id:"))}</code>')
            if node.get('title'):
                html.append(f'<span class="title">{text(node["title"])}</span>')
            if node.get('reported'):
                state = node['reported'].split(' · ')[0]
                color = {'PASS': '', 'FAIL': 'bad'}.get(state, 'warn')
                html.append(f'<span class="tag {color}">Reported: {text(state)}</span>')
            if facts:
                html.append(f'<small>{facts}</small>')
            html.append('</a>')
        if not group:
            html.append('<small>No record in this view</small>')
        html.append('</div></article>')
        if i+1 in phases or i+1 == len(STAGES):
            html.append('</div>')
    html.append(f'''</div><aside><div class="panel"><div class="flex"><h2>Review notes</h2><span class="tag warn">{len(notes)}</span></div><small>Across the work item</small>''')
    html.extend(note(g) for g in notes[:3])
    if notes:
        html.append('<a class="more" href="#Gaps">Review all gaps →</a>')
    else:
        html.append('<p>No flagged gaps. This does not establish completeness.</p>')
    html.append(f'''</div><div class="panel"><h2>Snapshot</h2><dl><dt>Revision</dt><dd>{text(snapshot['revision'])}</dd>
<dt>Working tree</dt><dd>{text(snapshot['working_tree'])}</dd></dl><p>Links and test outcomes are reported, not independently verified here. Approval and release are not assessed.</p></div></aside></div></section>''')
    section('Graph', 'Relationship graph', 'Each branch shows one record and its outgoing references.')
    rows = []
    html.append('<div class="panel">')
    for key in keys:
        branches = []
        for other, basis in outgoing[key]:
            if other in selected:
                branches.append(f'<p>→ {link(other)}<small>{text(basis)}</small></p>')
                rows.append(f'<tr><td>{link(key)}</td><td>{link(other)}</td><td>{text(basis)}</td></tr>')
        if branches:
            html.append(f'<div class="branch">{link(key)}<div>{"".join(branches)}</div></div>')
    if not rows:
        html.append('<p class="note">No linked records in scope.</p>')
    html.append('</div></section>')
    section('Matrix', 'Traceability matrix', 'One row per declared relationship. Select either endpoint to inspect it.')
    html.extend(['<div class="panel"><table><thead><tr><th>From</th><th>To</th><th>Basis</th></tr></thead><tbody>', *rows, '</tbody></table></div></section>'])
    section('Evidence', 'Record details', 'Expand a record to see its fields, sources and related records.')
    for key in keys:
        node = nodes[key]
        html.append(f'<details id="{anchors[key]}"><summary><strong>{text(key)}</strong><small>{text(node.get("title", node["kind"]))}</small></summary><div class="info"><dl>')
        for field, value in node.items():
            if field not in ('id', 'reference'):
                html.append(f'<dt>{text(field.replace("_", " ").capitalize())}</dt><dd>{text(value)}</dd>')
        html.append('</dl>')
        for label, links in [('From', incoming[key]), ('To', outgoing[key])]:
            html.extend(f'<div class="rel">{label} {link(k)}<small>{text(reason)}</small></div>' for k, reason in links if k in selected)
        html.append('</div></details>')
    html.append('</section>')
    section('Gaps', 'Review notes', 'These notes cover the whole work item, including records outside the selected focus. Missing information does not mean failure.')
    html.append('<div class="notes panel">')
    html.extend(note(g) for g in notes)
    if not notes:
        html.append('No flagged gaps. This does not establish completeness.')
    html.append('''</div></section><footer>CoreBase DevFlow · Offline snapshot · Regenerate after source changes.</footer></main>
<dialog aria-labelledby="recordTitle"><div class="flex"><button class="back">← Previous record</button><button class="close">Close ✕</button></div><h2 id="recordTitle"></h2><div class="body"></div></dialog>''')
    html.append(f'<script type="text/javascript">{SCRIPT}</script></body></html>')
    output = ''.join(html).encode('utf-8')
    if len(output) > 16 * 1024 * 1024:
        raise ValueError('Report exceeds 16 MiB; narrow focus')
    return output


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['view'])
    parser.add_argument('--project', default='.')
    parser.add_argument('--work-id', required=True)
    parser.add_argument('--source', action='append', default=[])
    parser.add_argument('--focus')
    parser.add_argument('--html', required=True)
    args = parser.parse_args(argv)
    root = Path(args.project).resolve()
    try:
        dest = safe_file(root, args.html, False)
        if 'evidence' in args.html.lower().split('/') or dest.suffix != '.html':
            raise ValueError('Choose a new project-relative .html file')
        snapshot = git_snapshot(root)
        graph = collect(root, args.work_id, args.source)
        output = render(args.work_id, snapshot, graph, args.focus)
        with os.fdopen(os.open(dest, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), 'wb') as stream:
            stream.write(output)
        print('Generated', args.html, '· review notes:', len(set(graph[2])))
        return 0
    except (ValueError, OSError) as exc:
        print(scrub(str(exc)), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
