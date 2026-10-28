"""Check local documentation links and packaged skill references."""
import re
import sys
from pathlib import Path
from urllib.parse import unquote


def check(root):
    failures=[]
    files=[root/'README.md']
    for directory in ('engineer-docs','shared','skills'):
        files.extend(sorted((root/directory).rglob('*.md')))
    for file in files:
        text=file.read_text(encoding='utf-8')
        references=re.findall(r'\[[^\]]*\]\(([^)]+)\)',text)
        if file.name=='SKILL.md':
            references.extend(re.findall(r'`((?:references/|templates/|../../shared/)[^`]+)`',text))
        for raw in references:
            relative=unquote(raw.strip('<>').split('#')[0])
            if not relative or '://' in relative or relative.startswith(('mailto:','{{')):continue
            if not (file.parent/relative).exists():failures.append(str(file.relative_to(root))+': '+relative)
    return failures


if __name__=='__main__':
    root=Path(__file__).resolve().parent.parent
    failures=check(root)
    for failure in failures:print(failure)
    print('Local documentation references: '+('FAIL' if failures else 'PASS'))
    sys.exit(bool(failures))
