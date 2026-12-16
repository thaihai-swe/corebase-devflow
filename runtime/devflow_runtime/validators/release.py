"""Read-only release evidence review; no deployment or external access."""
from ..common import load_project_paths, relative_parts
from ..context.sources import read_source
from ..errors import MUST_BLOCK
from .specification import missing, rows

PRE = ('deployment', 'rollback', 'migration', 'monitoring', 'alerting', 'support', 'security', 'smoke-test')
POST = ('deployed-revision', 'observed-behavior', 'incidents', 'knowledge-reconciliation')


def check_release(project, folder, post=False):
    if len(relative_parts(folder)) != 1:
        raise ValueError('Expected a release directory name')
    path = f"{load_project_paths(project)['artifacts_root']}/releases/{folder}/release-readiness.md"
    text, digest = read_source(project, path)
    findings, seen = [], set()
    required = PRE + POST if post else PRE
    for section, cells in rows(text):
        if section != 'operational evidence' or cells[0] == 'Gate' or not cells[0].strip('-: '):
            continue
        name = cells[0]
        if name in POST and not post:
            continue
        if (name not in required or name in seen or len(cells) != 4 or missing(cells[1]) or missing(cells[2])
                or not (cells[3] == 'PASS' or (name in ('migration', 'incidents') and cells[3] == 'NOT_APPLICABLE'))):
            findings.append({'path': path, 'severity': MUST_BLOCK, 'code': 'RELEASE_REVIEW',
                             'message': name + ': review owner, evidence or applicability reason and outcome'})
        seen.add(name)
    for name in required:
        if name not in seen:
            findings.append({'path': path, 'severity': MUST_BLOCK, 'code': 'RELEASE_MISSING', 'message': name})
    return findings, digest
