"""Portable, conservative skill-package installer; no arbitrary executable hooks."""
from __future__ import annotations
import hashlib,json,os,shutil,tempfile
from pathlib import Path

class InstallError(ValueError): pass

def _hash(p: Path)->str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

def install(source:Path, target:Path, dry_run:bool=False)->dict:
    source=source.resolve();target=target.resolve()
    folders=sorted(p for p in (source/'skills').glob('specharness-*') if p.is_dir())
    if len(folders)!=16 or any(not (p/'SKILL.md').is_file() for p in folders):
        raise InstallError('Expected 16 complete source skills')
    manifest=target/'.specharness'/'skill-install-manifest.json'
    prev=json.loads(manifest.read_text()) if manifest.exists() else {'files':{}}
    entries={}; actions=[]
    for folder in folders:
        for file in sorted(p for p in folder.rglob('*') if p.is_file()):
            relative=str(file.relative_to(source)); dest=target/relative
            if not dest.resolve().is_relative_to(target):raise InstallError('Destination escapes project')
            d=_hash(file); entries[relative]=d
            if dest.exists():
                old=prev['files'].get(relative)
                if dest.is_symlink() or old is None or _hash(dest)!=old:
                    if _hash(dest)==d: actions.append(('keep',relative));continue
                    raise InstallError('Refusing to overwrite adopter-modified/unowned path: '+relative)
                actions.append(('keep' if _hash(dest)==d else 'replace',relative))
            else:actions.append(('create',relative))
    if dry_run:return {'dry_run':True,'actions':actions}
    # Stage all new contents, then copy. Existing owned files are backed up beforehand.
    (target/'.specharness').mkdir(parents=True,exist_ok=True)
    backup=target/'.specharness'/'skill-backups'
    for op,relative in actions:
        if op=='keep':continue
        dest=target/relative;dest.parent.mkdir(parents=True,exist_ok=True)
        if op=='replace':
            b=backup/relative;b.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(dest,b)
        with tempfile.NamedTemporaryFile(dir=dest.parent,delete=False) as f:
            temp=Path(f.name);f.write((source/relative).read_bytes());f.flush();os.fsync(f.fileno())
        os.replace(temp,dest)
    # Preserve previously owned entries if installed files still exist.
    merged=dict(prev['files']);merged.update(entries)
    fd,tmp=tempfile.mkstemp(dir=manifest.parent,prefix='.manifest-')
    try:
        with os.fdopen(fd,'w') as f:json.dump({'schema':1,'files':merged},f,indent=2,sort_keys=True);f.flush();os.fsync(f.fileno())
        os.replace(tmp,manifest)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
    return {'dry_run':False,'actions':actions,'manifest':str(manifest)}
