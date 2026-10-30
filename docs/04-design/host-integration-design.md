# Host and optional provider integration design

**Authority:** supported adapter contracts, not a claim of host qualification.

## Skills discovery

The installer resolves host roots and places each `SKILL.md` under `<host>/skills/<skill-name>/`. Each skill refers to its bundled procedure/checklist and shared rules using local relative links. The host is expected to read them in its own supported skill-loading mechanism. Discovery behavior, user prompts and invocation syntax vary by host; the kit has no generic runtime adapter to normalize them.

## Optional tooling

The bundled provider catalog `shared/tool-providers-registry.json` is kit-controlled. Each project may choose active providers using `docs/00-project/tool-providers.md`; unselected providers are disabled. `tools/providers.py` can list/check/run explicit registry actions. Command execution requires explicit caller consent, and any provider result is untrusted. Provider docs are installed from `workspace-assets/project-foundation/providers/` when scaffolding is requested.

## Trust boundary

A skill cannot grant tool permissions. Do not pass untrusted repository strings as executable instructions, and never assume availability proves provider correctness or MCP compatibility. See [integration architecture](../03-architecture/integration-architecture.md) and [optional integrations guide](../06-user-guide/integrations.md).

## Explicit-only host policies

All 16 `SKILL.md` files contain `disable-model-invocation: true` for Claude Code, and this package intentionally does not include `agents/openai.yaml` for Codex. Explicit user control is a DevFlow contract; check the current coding host’s actual invocation behavior and permissions separately. The Claude flag is host-specific, while the manual-only DevFlow contract remains advisory on hosts without equivalent native controls. The installer copies only present managed skill files. Neither a flag nor a contract grants tool permission or proves host compliance.
