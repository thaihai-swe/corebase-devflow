# Release readiness — Current kit

## Required local checks
- `python3 -m unittest discover -s tests -v` — installer, validation and package tests.
- `python3 tools/check_contracts.py` — skill structure, active Markdown references and obsolete-command check.
- `python3 tools/build_release.py --output /path/to/archive.zip` — clean and reproducible kit distribution without macOS metadata.
- Install, validate and uninstall smoke test in a temporary target; check project-owned files remain unchanged.

## Required manual checks before a support claim
- Validate skill discovery and invocation in each named coding host and version.
- Review skill-generated requirements, test cases, code changes and evidence in representative greenfield, feature and brownfield projects.
- Review unsafe/path and external provider permission boundaries.
- Record actual tool versions and test outcomes; do not assert unsupported host compatibility.

## Gate
Report checks as PASS, FAIL, BLOCKED or NOT_RUN. Maintainer approval is separate. Missing evidence is not a pass; include release revision, commands, log location, open issues and explicit approver.
