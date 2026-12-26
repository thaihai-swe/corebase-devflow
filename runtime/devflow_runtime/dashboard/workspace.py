"""Read-only workspace and delivery projections, with no approval inference."""
import re

from ..common import project_file
from ..context.sources import read_source
from ..validators.release import check_release
from ..workflow.status import workspace_status
from .renderer import page, text


def _work_card(item):
    tasks = item['tasks'] or {}
    review = item['continuation_status'] == 'REVIEW_REQUIRED'
    name = item['path'].split('/')[-1].removeprefix(item['work_id'] + '-').replace('-', ' ')
    status = item['delivery_status'].replace('_', ' ').lower()
    progress = '<small>Task ledger unavailable</small>'
    if 'total' in tasks:
        total, passed = tasks['total'], tasks['verified_passed']
        progress = (f'<small>{passed}/{total} verified · {tasks["blocked"]} blocked · {tasks["stale"]} stale</small>'
                    f'<progress aria-label="Verified tasks" max="{max(1, total)}" value="{passed}"></progress>')
    return (f'<details><summary><code>{text(item["work_id"])}</code> {text(name)} '
            f'<span class="tag {"warn" if review else ""}">{text(status)}</span>{progress}</summary>'
            f'<div class="info"><p>{text(item["reason"] or "No reason recorded")}</p>'
            f'<small>{text(item["path"])}</small><b>{"Review required" if review else "No review flag"}</b></div></details>')


def _delivery(root, parent, group, items):
    collection = project_file(parent, group)
    cards = []
    if collection.exists():
        for folder in sorted(collection.iterdir()):
            if folder.is_symlink():
                raise ValueError('Unsafe coordination directory')
            if not folder.is_dir():
                continue
            try:
                if group == 'milestones':
                    path = (folder / 'milestone-plan.md').relative_to(root).as_posix()
                    plan, _ = read_source(root, path)
                    tokens = set(re.split(r"[\s`|()<>\[\],]+", plan))
                    refs = [i for i in items if i['path'] in tokens]
                    review = sum(i['continuation_status'] == 'REVIEW_REQUIRED' for i in refs)
                    summary = f'{len(refs)} active paths mentioned · {review} need review'
                    detail = ', '.join(i['work_id'] for i in refs) or 'No matching standalone active paths.'
                else:
                    findings, _ = check_release(root, folder.name)
                    summary = f'{len(findings)} pre-release findings'
                    detail = '; '.join(f['message'] for f in findings) or 'No structural findings. Evidence not verified.'
            except (OSError, ValueError):
                summary, detail = 'Review required', 'Record missing, unreadable or unsafe.'
            cards.append(f'<details><summary>{text(folder.name)}<small>{summary}</small></summary>'
                         f'<div class="info">{text(detail)}</div></details>')
    return ''.join(cards) or f'<p class="blank">No {group} recorded.</p>'


def _work_mix(items):
    if not items:
        return ''
    arcs, legend = [], []
    offset = 0
    for prefix, label, color in (('FEAT', 'Features', '#008572'), ('BUG', 'Bugs', '#db8534'), ('EN', 'Enablers', '#6575cd')):
        count = sum(i['work_id'].startswith(prefix + '-') for i in items)
        length = 100 * count / len(items)
        if count:
            arcs.append(f'<circle cx="60" cy="60" r="50" pathLength="100" stroke="{color}" '
                        f'stroke-dasharray="{length} 100" stroke-dashoffset="-{offset}"/>')
        offset += length
        legend.append(f'<li><i style="background:{color}"></i>{label}<b>{count}</b></li>')
    return (f'<div class="panel"><h2>Work by type</h2><div class="mix"><div aria-hidden="true">'
            f'<svg viewBox="0 0 120 120" fill="none" stroke-width="14">{"".join(arcs)}</svg>{len(items)}</div>'
            f'<ul>{"".join(legend)}</ul></div></div>')


def workspace_page(root, snapshot, *, example=False):
    status = workspace_status(root)
    items = sorted(status['items'], key=lambda i: i['continuation_status'] != 'REVIEW_REQUIRED')
    parent = project_file(root, status['artifacts_root'])
    ledgers = [i['tasks'] for i in items if 'total' in (i['tasks'] or {})]
    total = sum(t['total'] for t in ledgers)
    passed = sum(t['verified_passed'] for t in ledgers)
    review = sum(i['continuation_status'] == 'REVIEW_REQUIRED' for i in items)
    stats = [('Workspace', len(items), 'Active items'), ('Workspace', f'{passed}/{total}', 'Verified tasks'),
             ('Workspace', review, 'Need review')]
    cards = ''.join(map(_work_card, items)) or '<p class="blank">No active work items.</p>'
    content = f'''<section id="Workspace"><div class="intro"><h2>Active work</h2>
<p>Review flags first. Task counts include readable ledgers only. Expand an item for details.</p></div>
<div class="layout"><div>{cards}</div><aside>{_work_mix(items)}<div class="panel"><h2>Verification</h2>
<dl><dt>Readable ledgers</dt><dd>{len(ledgers)} / {len(items)}</dd>
<dt>Blocked tasks</dt><dd>{sum(t['blocked'] for t in ledgers)}</dd>
<dt>Stale checks</dt><dd>{sum(t['stale'] for t in ledgers)}</dd></dl>
<a href="#Delivery">Explore delivery →</a></div><div class="panel"><h2>Snapshot</h2>
<dl><dt>Revision</dt><dd>{text(snapshot['revision'])}</dd><dt>Working tree</dt><dd>{text(snapshot['working_tree'])}</dd></dl>
<p>Approval not evaluated.</p></div></aside></div></section>
<section id="Delivery"><div class="intro"><h2>Delivery</h2>
<p>Plan references and pre-release checks only. No evidence verification or release authorization.</p></div>
<div class="delivery"><div><h3>Milestones</h3>{_delivery(root, parent, 'milestones', items)}</div>
<div><h3>Releases</h3>{_delivery(root, parent, 'releases', items)}</div></div></section>'''
    return page('Workspace', 'Engineering dashboard', 'Engineering overview', ('Workspace', 'Delivery'),
                stats, content, '<span class="tag warn">Sample data</span>' if example else '')
