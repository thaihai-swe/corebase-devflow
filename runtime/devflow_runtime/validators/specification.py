"""Opt-in checks for the work specification tables, never semantic approval."""
import re

from ..errors import MUST_BLOCK, SHOULD_WARN

REQ = re.compile(r'(?:REQ|NFR)-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*')


def rows(text):
    fence = None
    section = ''
    for line in text.splitlines():
        line = line.strip()
        if line.startswith(('```', '~~~')):
            if not fence:
                fence = line[:3]
            elif line.startswith(fence):
                fence = None
        elif not fence and line.startswith('#'):
            section = line.lstrip('# ').lower()
        elif not fence and line.startswith('|'):
            cells = re.split(r'(?<!\\)\|', line[1:].removesuffix('|'))
            yield section, [cell.strip().strip('`').strip() for cell in cells]


def missing(value):
    return value.upper() in ('', '-', '—', 'UNKNOWN', 'TBD', 'TODO', 'N/A', 'NOT_SPECIFIED', 'NOT_APPLICABLE')


def check_spec(texts, base, record, task_data):
    from .artifacts import AC, TEST_ID

    path = base + '/requirements.md'
    requirements, criteria = set(), {}
    decisions = []
    for section, cells in rows(texts.get('requirements.md', '')):
        key = cells[0]
        if not key or re.fullmatch(r':?-+:?', key):
            continue
        if section == 'functional & non-functional requirements' and key != 'ID':
            if not REQ.fullmatch(key) or key in requirements:
                record(MUST_BLOCK, path, 'Invalid or duplicate requirement: ' + key, 'SPEC_ID')
            requirements.add(key)
            if len(cells) != 4 or missing(cells[1]) or missing(cells[3]):
                record(MUST_BLOCK, path, key + ': provide behavior and source or parent', 'SPEC_SOURCE')
        elif section == 'acceptance criteria' and key != 'AC ID':
            if not AC.fullmatch(key) or key in criteria:
                record(MUST_BLOCK, path, 'Invalid or duplicate criterion: ' + key, 'SPEC_ID')
            if len(cells) != 5 or missing(cells[1]) or missing(cells[3]):
                record(MUST_BLOCK, path, key + ': provide scenario, verification method and requirement IDs', 'SPEC_METHOD')
            if len(cells) > 2 and missing(cells[2]):
                record(SHOULD_WARN, path, key + ': review boundary applicability', 'SPEC_BOUNDARY')
            criteria[key] = set(cells[4].replace(',', ' ').split()) if len(cells) == 5 else set()
        elif section == 'risks, assumptions and blockers' and key != 'Issue / Unknown':
            if len(cells) != 5 or missing(cells[3]) or cells[4].upper() not in ('RESOLVED', 'ACCEPTED', 'MITIGATED'):
                decisions.append(key)
                record(MUST_BLOCK, path, key + ': review owner and unresolved decision', 'SPEC_DECISION')
    if not requirements or not criteria:
        record(MUST_BLOCK, path, 'Declare requirements and acceptance criteria in the work tables', 'SPEC_EMPTY')
    covered = set()
    for key, links in criteria.items():
        if not links or links - requirements:
            record(MUST_BLOCK, path, key + ': link only declared requirement IDs', 'SPEC_UNKNOWN_REQUIREMENT')
        covered.update(links)
    for key in sorted(requirements - covered):
        record(MUST_BLOCK, path, key + ': no acceptance criterion', 'SPEC_AC_GAP')

    check_design(texts, base, record, requirements, criteria, task_data)

    review = {
        'requirements': sorted(requirements), 'uncovered_requirements': sorted(requirements - covered),
        'open_decisions': decisions, 'plan_present': 'test-specification.md' in texts,
        'criteria': {ac: {'requirements': sorted(links), 'tests': []}
                     for ac, links in sorted(criteria.items())},
        'semantic_review': 'NOT_EVALUATED',
    }
    # Before test planning, the specification can be reviewed on its own.
    if not review['plan_present']:
        return review
    path = base + '/test-specification.md'
    tested, tests = set(), set()
    for section, cells in rows(texts['test-specification.md']):
        key = cells[0]
        if section not in ('acceptance criteria coverage', 'negative and boundary scenarios'):
            continue
        if key == 'Test ID' or re.fullmatch(r':?-+:?', key):
            continue
        size = 7 if section == 'acceptance criteria coverage' else 5
        if (not TEST_ID.fullmatch(key) or key in tests or len(cells) != size
                or missing(cells[3]) or (size == 7 and missing(cells[4]))):
            record(MUST_BLOCK, path, key + ': expected unique test ID, action and oracle', 'SPEC_TEST_ROW')
            continue
        tests.add(key)
        links = set(cells[1].replace(',', ' ').split())
        if not links or links - criteria.keys():
            record(MUST_BLOCK, path, key + ': link only declared AC IDs', 'SPEC_UNKNOWN_AC')
        for ac in sorted(links & criteria.keys()):
            review['criteria'][ac]['tests'].append(key)
        tested.update(links)
    for key in sorted(criteria.keys() - tested):
        record(MUST_BLOCK, path, key + ': missing planned test with oracle', 'SPEC_TEST_GAP')
    return review


def check_design(texts, base, record, requirements, criteria, task_data):
    """Check conditional declarations without requiring a design for bounded changes."""
    req_path = base + '/requirements.md'
    targets = set()
    for section, cells in rows(texts.get('requirements.md', '')):
        key = cells[0]
        if re.fullmatch(r':?-+:?', key):
            continue
        if section == 'quality targets' and key != 'NFR ID':
            if (len(cells) != 5 or key not in requirements or not key.startswith('NFR-')
                    or key in targets or any(map(missing, cells))):
                record(MUST_BLOCK, req_path, key + ': expected unique NFR, conditions, metric, target and check', 'NFR_TARGET')
            targets.add(key)
        if section == 'related repositories' and key != 'Repository':
            if (len(cells) != 5 or any(map(missing, cells)) or not re.fullmatch(r'[\w.-]+(?:/[\w.-]+)?', key)
                    or cells[2].lower() in ('head', 'main', 'latest')):
                record(MUST_BLOCK, req_path, 'Pin related work, revision, contract and owner', 'RELATED_WORK')
    for key in sorted(requirements - targets):
        if key.startswith('NFR-'):
            record(MUST_BLOCK, req_path, key + ': missing measurable target', 'NFR_GAP')

    design_path = base + '/technical-design.md'
    units = {}
    tasks = {t['id']: t for t in (task_data or {}).get('tasks', [])}
    for section, cells in rows(texts.get('technical-design.md', '')):
        key = cells[0]
        if re.fullmatch(r':?-+:?', key):
            continue
        if section == 'contract changes' and key != 'Contract':
            if (len(cells) != 6 or any(map(missing, cells)) or cells[4] not in criteria
                    or cells[3] not in ('COMPATIBLE', 'BREAKING')):
                record(MUST_BLOCK, design_path, key + ': specify producer, consumers, compatibility, AC and rollout check', 'CONTRACT_GAP')
            elif cells[3] == 'BREAKING':
                record(SHOULD_WARN, design_path, key + ': confirm migration and rollback with affected owners', 'BREAKING_CONTRACT')
        if section == 'delivery units' and key != 'Unit ID':
            if len(cells) != 6 or any(map(missing, cells)) or key in units or not re.fullmatch(r'UNIT-[\w-]+', key):
                record(MUST_BLOCK, design_path, key + ': incomplete or duplicate delivery unit', 'UNIT_INVALID')
                continue
            _, responsibility, ac, dependencies, task_ids, integration = cells
            units[key] = set() if dependencies == 'NONE' else set(dependencies.replace(',', ' ').split())
            ids = set(task_ids.replace(',', ' ').split())
            if ac not in criteria or (task_data and (not ids or ids - tasks.keys()
                                                     or not any(ac in tasks[i]['spec']['ac'] for i in ids))):
                record(MUST_BLOCK, design_path, key + ': unresolved criterion or task linkage', 'UNIT_LINK')
    while units:
        ready = {key for key, deps in units.items() if not deps}
        if not ready:
            record(MUST_BLOCK, design_path, 'Unknown or cyclic unit dependencies: ' + ', '.join(sorted(units)), 'UNIT_DEPENDENCY')
            break
        units = {key: deps - ready for key, deps in units.items() if key not in ready}
