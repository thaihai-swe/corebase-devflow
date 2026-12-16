# Troubleshooting

| Symptom | Likely cause | Safe action |
|---|---|---|
| Installer reports Python is missing or too old | The installer requires Python 3.9 or later | Check `python3 --version`; use a supported Python interpreter |
| Installer blocks a package path | The path is unowned, modified, or conflicts with a project file | Read the reported paths. Back up and review each file. Do not overwrite it to bypass the check |
| `--validate` reports missing files | The manifest or an installed skill/shared file is missing or changed | Review the report, then run apply only after resolving conflicts |
| Skills do not appear in the host | The host may not discover the selected host directory or may need a reload | Check host-specific skill discovery instructions and confirm the installed path |
| A skill cannot read a procedure or template | The host loaded only part of the skill package, or access is restricted | Confirm that the full `skills/<name>/` directory is installed and readable |
| A requested command was not run | Host permission is missing, or the command is not approved | Request permission or report `BLOCKED` / `NOT_RUN`; do not claim a result |
| A report says PASS without command output | The report has no execution evidence | Mark the check `NOT_RUN` until an authorized host actually runs it |
| A source or requirement changed after review | Downstream artifacts may be stale | Compare source and artifact revisions, mark impacted work for review, and rerun relevant checks |
| An old `.devflow` manifest or runtime files exist | The new installer does not migrate or remove old installations | Back up and inventory them. Keep them untouched until a person approves a migration or cleanup plan |

The installer preserves project documents and blocks modified or unowned package files. Do not paste secrets or untrusted project files into external issue reports.

For unresolved cases record the OS, host version, selector, failing step and redacted diagnostic. Separate file validation from [host discovery](hosts/README.md).
