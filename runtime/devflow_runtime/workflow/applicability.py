"""Project independent planning needs without granting authority or creating artifacts."""
from ..common import document_placeholders, document_status, parse_frontmatter, resolve_task_file
from ..context.sources import read_source
from ..validators.artifacts import stage_omissions

OWNERS = {'requirements.md': 'devflow-engineering-specify',
          'technical-design.md': 'devflow-engineering-design',
          'test-specification.md': 'devflow-engineering-tests',
          'implementation-tasks.json': 'devflow-development-tasks'}


def planning_needs(base, work):
    states, issues, omissions = {}, [], {}
    for name in OWNERS:
        ledger = name == 'implementation-tasks.json'
        path = resolve_task_file(work) if ledger else work / name
        if not path.is_file():
            states[name] = 'OMITTED' if name in omissions else 'UNRESOLVED'
            continue
        states[name] = 'PRESENT'
        if ledger:
            continue  # Never suppress a real ledger; task authorization is checked separately.
        text, _ = read_source(base, path.relative_to(base).as_posix())
        if name == 'requirements.md':
            try:
                omissions = stage_omissions(base, text)
            except ValueError as exc:
                issues.append(str(exc))
        meta = parse_frontmatter(text)
        status = document_status(text, metadata=meta)
        if not text.strip() or document_placeholders(text) or status in ('NOT_STARTED', 'STARTER'):
            states[name] = 'UNRESOLVED'
        elif (status in ('DRAFT', 'SUPERSEDED', 'REJECTED', 'STALE')
              or str(meta.get('approval', '')).upper() == 'NOT_APPROVED'
              or (name == 'requirements.md' and (status not in ('ACCEPTED', 'APPROVED')
                                                 or meta.get('approval') != 'APPROVED'))):
            states[name] = 'REVIEW_REQUIRED'
            issues.append(f'{name}: resolve document status or outstanding approval')
    return states, issues
