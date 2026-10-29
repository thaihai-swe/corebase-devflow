# Validation strategy and real-host pilot gates

## Automated local gates

1. Run `python3 -m unittest discover -s tests -v`.
2. Run `python3 tools/check_contracts.py`.
3. Run `python3 tools/validate_artifacts.py --root TARGET --work-id FEAT-001 --json` for actual target artifacts.
4. Run `python3 tools/build_release.py --output DIST.zip` and validate a clean extraction and install/uninstall.

These checks establish structural integrity; they cannot establish engineering correctness or host integration.

## Required external pilots (NOT_RUN)

- **Greenfield standalone feature:** discovery/specification → design → tests → tasks → implementation → independent verification. Record host version, artifacts and actual commands.
- **Brownfield regression-sensitive change:** existing modules, compatibility, negative tests, regression behavior and reverse dependencies.
- **Milestone-linked development step:** prerequisite readiness, milestone IDs, cross-step dependencies, stage evidence and human gate acceptance.

Test each explicitly supported host (Codex, Claude Code as applicable) for skill discovery, invocation, safe installation and uninstallation. Test the lowest claimed Python runtime (3.9) on a real interpreter. A release claim MUST NOT mark these complete without real test records.

## Effectiveness measures

For each pilot record structural coverage, unresolved references, meaningful defects found, unsupported claims, review/correction time, input context completeness, and engineering reviewer decision. Compare against a plain host workflow when feasible; do not invent measurements.
