# Provider: codebase-memory-mcp

- **Repository**: https://github.com/DeusData/codebase-memory-mcp
- **Binary**: `codebase-memory-mcp`
- **Category**: `mcp`

`codebase-memory-mcp` is a Model Context Protocol (MCP) server designed to index repository structure, symbols, references, and semantic memory for AI coding hosts.

---

## 1. Prerequisites and Installation

```bash
# Install via official installer
curl -fsSL https://raw.githubusercontent.com/DeusData/codebase-memory-mcp/main/install.sh | bash

# Or verify binary is in PATH:
which codebase-memory-mcp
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
python3 -m specharness provider-check --root . --provider codebase-memory-mcp

# Index current repository
python3 -m specharness provider-run --root . --provider codebase-memory-mcp --action index
```
