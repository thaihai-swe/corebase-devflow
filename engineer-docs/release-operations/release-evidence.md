# Release validation evidence — local execution snapshot

**Recorded date:** 26 October 2026

## Source provenance

The user supplied `ai-softwarengineer-specharness.zip`. The archive contained the runtime modules and 16 skills but **did not contain** the `tests/` folder or `pyproject.toml`, despite README claims. An identical implementation of `specharness/engine.py` was checked against the locally available prior candidate; its test suite and `pyproject.toml` were restored and are included here. This is an explicitly disclosed recovery step, not a claim the user-supplied archive contained them.

## Historical verification

- `python -m unittest discover -s tests -q`: **36 tests passed** (Python 3.13 environment).
- The former scripted smoke scenario reported `context=READY`, `test=PASS`, `before_invalidation=PASS`, and `after_invalidation=BLOCKED`. The command has been removed and is not a current release check.
- The original bundled tests use only available local inputs; they do not constitute real agent-host integration or production security testing.

## Not verified

- A real Claude, Cursor, or Codex skill invocation.
- Production-style isolation for hostile check commands.
- Authenticated approvals; remote CI signatures; multi-user concurrent workspace.
- Complete M4-S01 feature implementation inside a real consuming project.
- Production packaging, rollback, and supported-OS matrix.

The release decision remains **NO-GO for unattended production trust**. For supervised pilots, use the procedures in the guides and evidence from independent CI.
