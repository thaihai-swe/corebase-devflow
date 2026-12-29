# Engineering DevFlow

Work from a clean kit checkout with Python 3.9+ and Bash. Use a disposable target for installer tests. Do not edit generated website pages or installed copies as source.

```bash
PYTHONPATH=runtime python3 -m devflow_runtime.validators.contracts
python3 tools/assess_quality.py
python3 -m unittest discover -s tests
```

The first check covers package contracts, the second checks requirements mappings and structural indicators, and the suite exercises local behavior. None proves a host selected the correct skill.

## Create or change a skill

1. Check the [catalog](../reference/skills.md) for an existing owner. Prefer changing that skill when its authority and outputs already match. A new skill changes the supported catalog; agree on that scope first.
2. Inspect `skills/devflow-engineering-specify/` as an example. `SKILL.md` is the entry point, `references/contract.json` declares the interface, `references/procedure.md` explains decisions and handoff, and templates shape work records. Keep manual selection and tool limits explicit.
3. For a new bundle, define inputs, permitted writes, blocked states and independent acceptance checks before adding instructions. Update applicable shared policies, evaluation scenarios, catalog counts and host packaging. For a changed bundle, exercise an older work record and a missing prerequisite.
4. Run the package checks and `python3 tools/run_skill_evals.py --help` to select the applicable offline evaluation. Review the installed copy in a temporary project. Host discovery and invocation need a separate live test.

## Runtime and routing

Start at `runtime/devflow_runtime/workflow/cli.py` for command handling and `workflow/router.py` in that package for entry points and safeguards. When changing an intent, test uncertain scope, explicit risk and a known local case. Compare CLI JSON with the site advisor generated through `website/scripts/advisor.py`. Routing must not invoke skills.

## Add a validator

For example, to report an uncovered criterion, start with one valid record and remove its test link. Assert the specific finding and exit status. Restore the link and verify that an unrelated criterion is still checked. Exercise absent optional documents separately from malformed documents. Keep reads within the project, preserve errors and document recovery in [diagnostics](../reference/diagnostics.md). See `tests/test_readiness.py`.

## Templates and schemas

Change the owning skill template and applicable `shared/schemas/` contract together. Check parsing, fixture records, references and installed layout. For a new required field, define how existing projects will be read before changing the writer. Never rewrite project-owned records on upgrade without authorization.

## Add host support

Trace `HOST_SURFACES` in `tools/install_skills.py`. Check selector aliases, generated metadata, target ownership and shared runtime use. Test fresh install, repeat install, validation, modified-file conflicts and uninstall in a disposable project. Assert unrelated settings survive. Publish layout-only support as preview until separate discovery and invocation evidence exists.

## Documentation and release

Edit canonical Markdown. Update the [ownership map](../specs/README.md), affected requirements, test references and sidebar together. Build with `npm ci` then `npm run docs:build` inside `website/`. Review links and the rendered example on mobile and desktop.

Before proposing a release, run the suite above, inspect distribution tests and review the packaged contents for local files. Rehearse installation from the candidate into an empty project and an existing one. Record revision, environment, results, unresolved host checks and recovery instructions. A passing build is not permission to publish.

## Documentation release checklist

- Verify the changed behavior against its owner, including negative cases and previous versions.
- Compare the skill catalog, profiles, diagnostic codes and example commands with the implementation.
- Run the [offline workshop](../guides/workshop.md) in a disposable project. Confirm the inventory finds the original requirement without changing it.
- Build the site and inspect navigation, local search, heading links, keyboard focus and diagrams at both widths. Confirm GitHub links still resolve without the site.
- Record checks not run, unresolved decisions and release authority separately. Do not publish results without evidence.
