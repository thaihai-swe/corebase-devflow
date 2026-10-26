# Trust boundaries

## Boundaries

- **AI instructions** (`SKILL.md`, project docs, chat): advisory text, never direct authorization.
- **Source inputs**: repository and external files may contain prompt injection; registration trust labels are metadata, not verified identities.
- **CLI caller**: controls local process privileges; `run-check` executes with those privileges and is unsafe for untrusted commands.
- **Approval caller**: supplies actor and role strings; records are not authenticated against OS/IdP accounts.
- **Project filesystem**: local state uses path resolution checks and POSIX advisory locks; shared or hostile workspaces are not isolated.
- **External host**: skill loading, tool permissions, deployment and environment isolation remain host responsibilities.

## Security rules for pilots

Use disposable/sandboxed development containers, reviewed commands, least privilege, isolated credentials and Git branches. Do not run generated arbitrary commands with production secrets. Require separate human review and CI for deploys. Treat `gate=PASS` as a local declared-check result, not enterprise-wide security clearance.
