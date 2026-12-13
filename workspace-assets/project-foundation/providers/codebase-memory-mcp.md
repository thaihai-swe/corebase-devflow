# Provider: codebase-memory-mcp

**Deprecated compatibility adapter.** Existing configurations remain supported. For new projects keep engineering knowledge in the repository and use GitNexus only for structural code relationships.

- **Repository**: https://github.com/DeusData/codebase-memory-mcp
- **Binary**: `codebase-memory-mcp`
- **Category**: `mcp`

`codebase-memory-mcp` is a Model Context Protocol (MCP) server designed to index repository structure, symbols, references, and semantic memory for AI coding hosts.

---

## 1. Prerequisites and Installation

Review the provider's official documentation, installation script and version compatibility before choosing to install it. No provider is installed by DevFlow.

```bash
# Verify an installation you have approved:
command -v codebase-memory-mcp
```

### Configure in MCP Host
Add to your host's MCP client configuration (e.g. Claude Desktop, Cursor, or Codex):
```json
{
  "mcpServers": {
    "codebase-memory": {
      "command": "codebase-memory-mcp"
    }
  }
}
```

---

## 2. DevFlow Activation

Enable the provider in `.corebase-devflow/config/tool-providers.md`:

```yaml
providers:
  mcp:
    active: codebase-memory-mcp
    mode: optional
```

---

## 3. Capability Intent Mapping

| Intent | MCP Tool Call |
| :--- | :--- |
| **Search Code** | `search_code({query: "term"})` |
| **Symbol Definition** | `get_symbol({name: "symbolName"})` |
| **Find References** | `find_references({symbol: "symbolName"})` |
| **File Summary** | `get_file_summary({path: "path/to/file"})` |
| **Codebase Overview** | `get_overview()` |
| **List Modules** | `list_modules()` |
| **Trace Calls** | `trace_calls({symbol: "entryPoint"})` |

---

## 4. Usage

```bash
# Check provider availability
./.corebase-devflow/bin/corebase-devflow providers check --root . --provider codebase-memory-mcp

# Index current repository
./.corebase-devflow/bin/corebase-devflow providers run --root . --provider codebase-memory-mcp --action index --trust-project-registry
```

## Execution boundary

The provider utility runs through the shared installed launcher (`corebase-devflow providers`). It checks executable availability, not provider health or API compatibility. Select a provider in the project frontmatter before running it. Review registry commands, acknowledge that review with `--trust-project-registry`, and obtain host permission before execution; commands are not sandboxed. Current third-party compatibility is [UNKNOWN] until tested. Host-native integration can be used instead.
