# Testing strategy

Run `python3 -m unittest discover -s tests -v` for installer and package tests. Run `python3 tools/check_contracts.py` for local documentation and skill references.

Check fresh installation, dry-run, upgrades, conflicts, validation, uninstall, scaffold preservation, unsafe paths, and legacy-install rejection. Test all skill frontmatter with a YAML parser when available.

These checks validate packaging, not model reasoning. Separately test skill discovery and a complete engineering workflow in each supported host. Evaluate outputs, command evidence, unknowns, and scope preservation. Do not claim those host checks from package tests.
