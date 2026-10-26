# Installation and packaging

## Source use

Extract the archive in a dedicated repository and invoke `python -m specharness` from its root (or install according to the included `pyproject.toml` after reviewing project policy). The Python package has no required hosted service.

## Skill distribution

`skill_installer.install(source,target,dry_run=True)` inventories planned skill copies. With `dry_run=False` it tracks owned files in `.specharness/skill-install-manifest.json`, preserves identical copies, and refuses to overwrite conflicting adopter modifications. It is callable as Python API, **not** a dedicated public CLI command in the supplied `__main__.py`.

```python
from pathlib import Path
from specharness.skill_installer import install
result = install(Path('/path/to/spec-harness'), Path('/path/to/target-project'), dry_run=True)
print(result)
```

The installer writes `skills/specharness-*` in the target project; it does not automatically activate Claude or Cursor integrations. Test discovery manually in the desired host.

## Upgrade safety

Back up adopter files; run dry-run and inspect the manifest and destination; do not install over an untrusted workspace; retain rollback copies and compare hashes after installation. Automatic rollback across arbitrary projects is not implemented.
