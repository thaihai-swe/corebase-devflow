"""Present declared relationships for one work item."""
from __future__ import annotations

from collections import defaultdict

from .renderer import page, text

STAGES = ('Business objective', 'Business rule', 'Requirement', 'Acceptance criterion',
          'Architecture decision', 'Design or component', 'Implementation', 'Test result',
          'Build artifact', 'Deployment', 'Production observation', 'Reviewed learning')
PREFIX = dict(zip('OBJ BR REQ AC ADR DESIGN IMPL TEST BUILD DEPLOY OBS LESSON'.split(), range(12)))
PREFIX.update(FR=2, NFR=2)


def stage(key, node):
    if key.endswith('/technical-design.md'):
        return 5
    if key.startswith('id:'):
        return PREFIX.get(key[3:].split('-')[0])
    return {'task': 6, 'verification': 7, 'execution_evidence': 7}.get(node['kind'])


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
    def link(k):
        return f'<a href="#{anchors[k]}">{text(k.removeprefix("id:"))}</a>'

    stages = [[] for _ in STAGES]
    for key in keys:
        number = stage(key, nodes[key])
        if number is not None:
            stages[number].append(key)
    views = ('Lifecycle', 'Graph', 'Matrix', 'Evidence', 'Gaps')
    title = text(work_id) + (' · ' + text(focus) if focus else '')
    headline = 'Prevent duplicate payment charges' if example else 'Engineering traceability'
    badge = '<span class="tag warn">Sample data</span>' if example else ''
    notes = sorted(set(gaps))
    count = sum(e['source'] in selected and e['target'] in selected for e in edges)
    stats = [('Evidence', len(keys), 'Records'), ('Graph', count, 'Links'), ('Gaps', len(notes), 'Review notes')]
    html = []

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
    html.append('</div></section>')
    return page(title, 'Engineering traceability', headline, views, stats, ''.join(html), badge)
