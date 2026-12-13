# Context Mode — optional local host plugin

Use [Context Mode](https://github.com/mksglu/context-mode) only if large build logs, search results or tool responses dominate the session. The local plugin is separate from the hosted Gateway. DevFlow bundles neither and has no Node or SQLite prerequisite.

1. Review the upstream version, license, host compatibility, runtime prerequisites, hook permissions, network behavior and local index retention. Exclude secrets and sensitive repositories. Follow the upstream host-specific installation guide only after authorization.
2. In `.corebase-devflow/config/tool-providers.md` record the project preference under `providers.context-optimization` with `active: context-mode` and `mode: optional`. This does not configure the host.
3. Run `corebase-devflow providers check --provider context-mode`. `available` reports CLI visibility only; a host plugin can work without a global CLI. Confirm the plugin and hooks in the host. Use non-sensitive fixture output with known markers and a failing exit code; verify that markers, failure status and original evidence remain accessible. Disable routing if they do not.
4. Request small extracts from large outputs. Keep approval, task mutations, digests, mandatory requirements and verification receipts on the direct DevFlow path. Never substitute a plugin summary for original evidence. Do not reuse implementer history in an independent verification session.
5. To revert, disable the plugin and hooks in the host, set `active: none`, and handle retained indexes under local retention policy. The fallback is bounded DevFlow context plus native host tools.
