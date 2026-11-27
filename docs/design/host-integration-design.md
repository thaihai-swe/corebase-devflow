# Host and optional provider integration design

**Authority:** supported adapter contracts, not a claim of host qualification.

## Skills discovery

The installer resolves host roots and places each `SKILL.md` under `<host>/skills/<skill-name>/`. Each skill reads its bundled procedure/checklist locally; shared rules live at project-root `.corebase-devflow/shared/`, not in the host skill-discovery tree. The host is expected to read them in its own supported skill-loading mechanism. Discovery behavior, user prompts and invocation syntax vary by host; the kit has no generic runtime adapter to normalize them.

## Optional tooling

The bundled provider catalog `shared/tool-providers-registry.json` is kit-controlled. Each project may choose active providers using `docs/project/tool-providers.md`; unselected providers are disabled. `runtime/devflow_runtime/providers.py` implements list/check/run registry actions, exposed through the launcher and the `corebase-devflow providers` compatibility entry point. Command execution requires explicit registry trust and host permission, and any provider result is untrusted. Provider guide templates are distributed under `workspace-assets/project-foundation/providers/`; the installer copies top-level foundation documents only. Registry guide paths identify optional project-owned destinations, not files guaranteed by installation.

## Trust boundary

A skill cannot grant tool permissions. Do not pass untrusted repository strings as executable instructions, and never assume availability proves provider correctness or MCP compatibility. See [integration architecture](../architecture/integration-architecture.md) and [optional integrations guide](../user-guide/integrations.md).


