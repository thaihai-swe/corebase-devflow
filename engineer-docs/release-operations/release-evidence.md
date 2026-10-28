# Runtime validation evidence

## Current implementation

The runtime contract upgrade adds strict new-task acceptance, declared-input evidence, shared context compilation, conversation acknowledgment, skill contracts, sourced knowledge selection, and advisory coverage. Existing task records retain their legacy policy.

## Local evidence

Observed on 28 October 2026 in the local macOS arm64 environment with Python 3.9.6:

| Check | Result |
|---|---|
| `python3 -B -m unittest discover -s tests -v` | PASS: 83 tests |
| `python3 -B -m compileall -q specharness tools tests` | PASS |
| `python3 -B tools/check_contracts.py` | PASS |
| `python3 -B -m specharness --help` | PASS |
| Scoped `git diff --check` | PASS |

The compiler check initially could not write Python's configured cache outside the workspace. It passed after access was approved. No runtime or installation code was changed to work around that environment restriction.

Reproduce the main contracts from a source checkout:

```bash
python3 -B -m unittest discover -s tests -v
python3 -B tools/check_contracts.py
python3 -B -m specharness --help
```

The suite uses temporary projects. It covers baseline compatibility, input inventories, provider checks, context selection, acknowledgment, six-stage delivery, review freshness, advisory coverage, CLI behavior, document links, and Python 3.9 syntax.

## Excluded verification

Installation, upgrades, and migration are excluded from this upgrade. Live host invocation, remote CI results, authenticated identities, Windows support, and production readiness are not established by these local checks. Do not infer a release approval from this document.
