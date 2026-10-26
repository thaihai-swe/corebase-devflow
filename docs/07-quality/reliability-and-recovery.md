# Reliability and recovery

`engine.save` uses temporary JSON, file flush, `fsync`, `os.replace` and directory sync. `engine.locked` uses `fcntl.flock` for serialized POSIX mutations. State resides in `.specharness/project.json`.

## Known reliability gaps

- No formal multi-process crash/fault-injection suite covering every mutation and data-loss mode.
- No portable Windows lock implementation.
- No authenticated append-only activity journal or distributed transactional store.
- No automatic migration/rollback for incompatible state schema changes.
- Changes to non-registered code may not invalidate prior gate evidence.

## Recovery guide

Back up `.specharness/project.json` and the target project first. After an interrupted run, inspect the JSON and `audit` output, compare registered file digests, confirm tests independently, and reconstruct/reverify blocked work. Do not directly mark accepted flags in JSON to suppress inconsistent state. Restore from versioned backups if state is corrupted.
