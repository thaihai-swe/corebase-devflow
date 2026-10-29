"""Check active Markdown references and the required 16 skill package contracts.

Inactive runtime material must not ship in the current release.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

REQUIRED_SKILLS = {
    'devflow-product-init', 'devflow-product-discover', 'devflow-product-define',
    'devflow-architecture-design', 'devflow-architecture-decision',
    'devflow-planning-roadmap', 'devflow-planning-milestone',
    'devflow-engineering-specify', 'devflow-engineering-design',
    'devflow-engineering-tests', 'devflow-development-tasks',
    'devflow-development-implement', 'devflow-quality-verify',
    'devflow-quality-release', 'devflow-system-knowledge', 'devflow-system-maintain',
}


def active_files(root):
    for base in ('README.md', 'AGENTS.md'):
        if (root / base).is_file():
            yield root / base
    for sub in ('engineer-docs', 'shared', 'skills', 'docs', 'workspace-assets'):
        for p in sorted((root / sub).rglob('*.md')):
            yield p


def check(root):
    root = Path(root)
    failures = []
    actual = {p.parent.name for p in (root / 'skills').glob('*/SKILL.md')}
    if actual != REQUIRED_SKILLS:
        failures.append('Skill catalog mismatch. Missing: {} Extra: {}'.format(
            sorted(REQUIRED_SKILLS - actual), sorted(actual - REQUIRED_SKILLS)))
    for skill in sorted(REQUIRED_SKILLS):
        folder = root / 'skills' / skill
        for relative in ('SKILL.md', 'references/procedure.md', 'references/quality-checklist.md'):
            if not (folder / relative).is_file():
                failures.append(skill + ': missing ' + relative)
        templates = sorted((folder / 'templates').glob('*.md'))
        if len(templates) != 1:
            failures.append(skill + ': expected exactly one template')
        skill_file = folder / 'SKILL.md'
        if skill_file.is_file() and not re.search(r'^name:\s*' + re.escape(skill) + r'\s*$', skill_file.read_text(), re.M):
            failures.append(skill + ': frontmatter name does not match folder')
    for path in root.rglob('*'):
        if path.is_file() and not path.is_symlink() and not path.name.startswith('.') and path.suffix in {'.md','.py','.json','.sh'}:
            if not path.read_bytes().strip():
                failures.append('Empty source file: ' + str(path.relative_to(root)))
        if 'legacy-runtime' in path.parts or path.name == 'runtime-workflow.md':
            failures.append('Legacy file remains: ' + str(path.relative_to(root)))
    for path in active_files(root):
        content = path.read_text(encoding='utf-8')
        refs = re.findall(r'\[[^\]]*\]\((<[^>]+>|[^)]+)\)', content)
        if path.name == 'SKILL.md':
            refs.extend(re.findall(r'`((?:references/|templates/|../../shared/)[^`]+)`', content))
        for raw in refs:
            ref = unquote(raw.strip('<>').split('#')[0].strip())
            if not ref or '://' in ref or ref.startswith(('mailto:', '{{')):
                continue
            # Targets with fragments remain valid even when no fragment supplied.
            if not (path.parent / ref).exists():
                failures.append('{}: broken reference {}'.format(path.relative_to(root), ref))
        # Catch removed runtime calls when they appear inside executable bash fences.
        for block in re.findall(r'```(?:bash|sh|shell|console)\s*\n(.*?)\n```', content, re.S):
            if re.search(r'\b(?:specharness|python(?:3)? -m specharness)\s+(?:compile|invalidate|gate|audit|run-check|init)\b', block):
                failures.append('{}: active removed runtime command'.format(path.relative_to(root)))
    return failures


if __name__ == '__main__':
    failures = check(Path(__file__).resolve().parent.parent)
    for failure in failures:
        print(failure)
    print('Package documentation and skill contracts: ' + ('FAIL' if failures else 'PASS'))
    sys.exit(bool(failures))
