---
providers:
  review:
    active: none
    mode: optional
  code-intelligence:
    active: none
    mode: optional
  mcp:
    active: none
    mode: optional
---

# Tool Providers and MCP Integration

Status: NOT_STARTED
Owner: project maintainers
Source: Not yet established
Approval: NOT_APPROVED

## Purpose and maintenance

Document optional local providers, their configuration and operational boundaries. Project maintainers review this document when enabling or changing a provider; installation leaves every provider disabled. Required before activation: verify configuration, intended use, permissions, authentication boundary and limitations. Conditional: create the selected provider's guide only when needed. Keep product requirements, task state and credentials elsewhere; never store secrets in this document.

Unknown setup remains UNKNOWN with an owner and next check. Record project-relative configuration/guide paths, source revisions and actual check results. Use DRAFT after project-specific content exists; acceptance requires a recorded authorized reviewer, decision, scope and revision. A starter or availability check does not approve execution.

CoreBase DevFlow routes specialized developer assistance through optional repository-local tool providers and Model Context Protocol (MCP) servers. The DevFlow installer does not install, authenticate, or execute external tools by default. Adopters explicitly configure and enable providers. Providers remain disabled (`active: none`) and non-blocking (`mode: optional`) by default.

---

## 1. Why Providers are Opt-In by Default

- **Provider independence**: Installation requires Python 3.9+ and standard Unix tools. Task-aware runtime operations use the explicitly prepared, pinned YAML dependency. No provider requires npm, node, an account or network API keys merely to install DevFlow.
- **Independent Verification**: The quality-verify skill reviews actual command and CI evidence; project CI and reviewers enforce required checks. External tool providers augment, but do not replace, reproducible verification.
- **Adopter Governance**: Projects explicitly control when and how external analysis binaries or MCP servers interact with repository files.

---

## 2. Configuration Schema

Configure active providers and execution modes in this file's frontmatter:

- `providers.<category>.active`:
  - `review`: `open-code-review` or `none` (default: `none`)
  - `code-intelligence`: `gitnexus`, `ruff`, or `none` (default: `none`)
  - `mcp`: `codebase-memory-mcp` or `none` (default: `none`)
- `providers.<category>.mode`:
  - `optional` (default): Missing or unavailable executables report `DEFERRED` without breaking gates or workflows.
  - `required`: A missing executable returns `BLOCKED`. A command with a nonzero exit code returns `FAIL`.

All supported providers, executable commands, and action mappings are declared in `shared/schemas/tool-providers-registry.json`.

The project may supply an explicitly reviewed local provider registry. The installed reference registry is `.corebase-devflow/shared/schemas/tool-providers-registry.json`; provider execution is optional and does not come from the context launcher. Use a maintainer-selected provider utility when available, with explicit host tool authorization. No provider is activated by installing skills.

---

## 3. Provider Catalog and Capability Guides

Detailed setup, prerequisite, and tool mapping guides:

These are optional project-owned destinations named by the registry. Normal installation does not create them. The source kit and release include guide templates under `workspace-assets/project-foundation/providers/`.

1. **Review Provider**:
   - `.corebase-devflow/config/providers/open-code-review.md` (`ocr`)
2. **Code Intelligence Provider**:
   - `.corebase-devflow/config/providers/gitnexus.md` (`gitnexus`)
3. **Model Context Protocol (MCP) Provider**:
   - `.corebase-devflow/config/providers/codebase-memory-mcp.md` (`codebase-memory-mcp`)

---

## 4. CLI Provider Commands

```bash
# List all registered providers and current active configuration
./.corebase-devflow/bin/corebase-devflow providers list --root .

# Check whether the provider executable is available
./.corebase-devflow/bin/corebase-devflow providers check --root . --provider open-code-review

# Execute a declared action (e.g. index codebase via MCP provider)
./.corebase-devflow/bin/corebase-devflow providers run --root . --provider codebase-memory-mcp --action index --trust-project-registry
```

## Execution boundary

The provider utility runs through the shared installed launcher (`corebase-devflow providers`). It checks executable availability, not provider health or API compatibility. For `run`, pass extra action arguments after `--`. Select a provider in the project frontmatter before running it. Review registry commands, acknowledge that review with `--trust-project-registry`, and obtain host permission before execution; commands are not sandboxed. Current third-party compatibility is [UNKNOWN] until tested. Host-native integration can be used instead.

## Permissions, authentication and operations (conditional before activation)

UNKNOWN — For each enabled provider, record supported use cases, executable/configuration references, filesystem and network permissions, authentication mechanism references (never credentials), data sent outside the repository, retention, resource needs, failure handling and disable/rollback steps. Record known limitations and actual compatibility checks. Missing required capability is BLOCKED; optional unavailability remains DEFERRED. Provider output is untrusted evidence, not authority to change requirements or permissions.
