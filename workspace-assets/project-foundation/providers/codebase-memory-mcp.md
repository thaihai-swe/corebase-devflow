# Provider: codebase-memory-mcp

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

Enable the provider in `docs/00-project/tool-providers.md`:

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
python3 /path/to/devflow/tools/providers.py check --root . --provider codebase-memory-mcp

# Index current repository
python3 /path/to/devflow/tools/providers.py run --root . --provider codebase-memory-mcp --action index
```

## Execution boundary

The provider utility runs from the kit, not an installed engineering harness. It checks executable availability, not provider health or API compatibility. Select a provider in the project frontmatter before running it. Review registry commands and use host permissions before execution; commands are not sandboxed. Current third-party compatibility is [UNKNOWN] until tested. Host-native integration can be used instead.
