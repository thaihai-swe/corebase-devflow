# Kit verification strategy

## Automated maintainer checks
1. `python3 -m unittest discover -s tests -v` — installer manifest, safety, validation, packaging, skill contract regression tests.
2. `python3 tools/check_contracts.py` — all active links, 16 skill packs and obsolete live-command references.
3. `python3 tools/validate_artifacts.py --root <project> --work-id <id>` — optional structural check of **project-generated** artifacts; `--strict` fails on warnings as well as errors.
4. `python3 tools/build_release.py --output /tmp/corebase-devflow.zip` — create a clean release; tests confirm no OS metadata and determinism.

## Manual validation — not implied by local tests
- Actual host discovery and skill invocation (record product/version/path and host permissions).
- Three controlled project pilots: standalone feature, existing-codebase change and milestone-linked change.
- Requirement/AC/test linkage correctness, reproducible test execution and human acceptance behavior.
- Security review for command/provider consent, prompt-injection and unowned file preservation.

All results must record executed commands, environment, revision and status PASS/FAIL/BLOCKED/NOT_RUN. Checklists are not independent proof of correctness.

See [host and pilot protocol](host-and-pilot-validation.md) for separate manual acceptance and negative cases.
