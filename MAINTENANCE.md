# Maintenance and distribution policy

CoreBase DevFlow is a skills-first distribution. Maintain one authoritative specification for each concern, and avoid inactive runtime-era documents or duplicated micro-guides. Any removed functionality must be removed from active examples, links, tests, and diagrams.

## Documentation authority

- `README.md`: user-facing installation and workflow entry point.
- `engineer-docs/`: kit product, requirements, architecture, operations, quality, and workflow specifications.
- `shared/`: normative skills-and-artifacts contracts.
- `skills/`: 16 active skill instructions, checklists, procedures, and output templates.
- `workspace-assets/`: actual adopter-project foundation templates.
- `docs/00-project/`: optional provider-reference documents used when selecting integrations.

Do not maintain an inactive historical archive in release packages. Git history should retain previous documents. Do not delete placeholder sections in **active skill templates** simply because they are intentionally blank for an adopter to complete.

## Release checklist

1. Run `python3 tools/check_contracts.py` and `python3 -m unittest discover -s tests -v`.
2. Scan files for broken Markdown links, empty/whitespace-only files, removed-runtime commands, and disallowed package debris.
3. Build with `python3 tools/build_release.py --output /tmp/corebase-devflow.zip`; inspect extracted contents.
4. Verify install, validate and uninstall against an extracted distribution in a disposable repository.
5. Record unexecuted host-specific tests and real-project pilots as `NOT_RUN`. Never imply they passed.

## Release and host acceptance

Apply the [validation and real-host pilot plan](engineer-docs/quality/validation-and-pilot-plan.md). Document unrun host pilots as NOT_RUN rather than claiming support is proven.
