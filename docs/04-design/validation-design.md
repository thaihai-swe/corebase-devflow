# Validation and verification utility design

**Authority:** behavior of local checks. Acceptance obligations are in [requirements](../02-requirements/acceptance-criteria.md).

| Tool | Input | Result | Explicit limitation |
|---|---|---|---|
| `tools/check_contracts.py` | Active kit Markdown and skill folders | Broken link, missing skill/reference/template, obsolete active-command findings | No semantic behavior or host test |
| `tools/assess_quality.py` | Kit requirement mapping, baseline, skill sections and documented locations | JSON structural PASS/FAIL plus mapping counts; numeric score unset | Cannot infer quality score from structural completeness |
| `tools/validate_artifacts.py` | `--root` adopter repository and `--work-id` | Structural artifact and reference errors/warnings | Cannot execute application tests |
| `tools/build_release.py` | Kit source tree | Deterministic filtered ZIP | Does not authorize release |
| `python3 -m unittest discover -s tests -v` | Maintainer test fixtures | PASS/FAIL with test names | Does not prove real-host or project workflow behavior |

## Failure reporting

Use PASS only for actually checked conditions; FAIL for observed violations, BLOCKED for unmet prerequisites, and NOT_RUN for work not executed. Warn where a condition is advisory; `--strict` may treat warnings as failure in the artifact validator. Evidence should identify exact command, revision, environment and output.

## Security invariants

No unexpected network install, unsafe host path, unowned overwrite or implicit third-party command execution. The host/user supplies permissions; CI and reviewers enforce quality. See [non-functional requirements](../02-requirements/non-functional-requirements.md).
