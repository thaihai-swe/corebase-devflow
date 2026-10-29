# Optional providers and host integration

Providers are off by default. Adopters select them in `docs/00-project/tool-providers.md`; the kit source catalogs supported commands in [`shared/tool-providers-registry.json`](../../shared/tool-providers-registry.json). Example provider-reference documents are copied from [`workspace-assets/project-foundation/providers/`](../../workspace-assets/project-foundation/providers/) during normal initialization.

```bash
python3 /path/to/devflow/tools/providers.py list --root /path/to/project
python3 /path/to/devflow/tools/providers.py check --root /path/to/project --provider gitnexus
```

The utility may run explicitly selected provider actions only when requested and authorized. Executable presence is not a guarantee of working configuration; the utility installs no dependencies and creates no sandbox. Consult the provider's official documentation for current API and prerequisites. Host-native MCP and coding-host integrations remain the responsibility of the host.

See [integration design](../04-design/host-integration-design.md) and [project template](../../workspace-assets/project-foundation/tool-providers.md).
