# Getting Started

This guide walks through verifying the local installation, integrating DevFlow into a project, and basic operational workflows.

---

## 1. Quick Verification (Local Harness)

Requires Python **3.9+**. From the repository root:

```bash
# Verify skills discovery (repository checkout)
python3 -m specharness skills

# Run local diagnostic checks
python3 -m specharness doctor --root .

# Run the demo scenario in a temporary directory
python3 -m specharness demo --root /tmp/devflow-demo

# Test context compilation
python3 -m specharness compile --root /tmp/devflow-demo --task M04-S01 --skill devflow-engineering-specify
```

> [!NOTE]
> The `demo` command intentionally includes `NOT_RUN` and `BLOCKED` evidence to demonstrate gate enforcement.

---

## 2. Integrating into a Target Project

To adopt DevFlow in an application repository:

1. **Install the harness**: From inside the target repository root, run:
   ```bash
   bash /path/to/devflow/install.sh --host .agents
   ```
2. **Verify installation health**:
   ```bash
   ./.devflow/devflow doctor --root .
   ```
3. **Register authoritative sources**: Register project requirements and architectural baselines:
   ```bash
   mkdir -p docs
   printf '# Requirements\n' > docs/requirements.md
   ./.devflow/devflow source --root . --path docs/requirements.md --trust authoritative_project --required-for FEAT-001
   ```
4. **Create work items**: Register features, steps, or milestones with declared checks:
   ```bash
   ./.devflow/devflow task --root . --id FEAT-001 --scope feature --check unit_tests
   ```
   Add provider checks when the task requires them with `--provider-check PROVIDER:ACTION`.
5. **Compile context for skills**:
   ```bash
   ./.devflow/devflow compile --root . --task FEAT-001 --skill devflow-engineering-specify
   ```
6. **Execute and verify**: Implement changes, run tests with `./.devflow/devflow run-check -- <command>`, and verify the gate with `./.devflow/devflow gate --id FEAT-001`.

---

## 3. Engineering Guidelines

- **Single contract owner**: Procedures belong in `SKILL.md`; validation guards live in Python.
- **Traceable IDs**: Use stable, canonical IDs (`FEAT-001`, `M01-S01`); never infer acceptance from generated prose alone.
- **Fail loud**: Missing mandatory sources block context compilation with `CONTEXT_INCOMPLETE`. Missing or failed checks block `gate()`.
- **Review accountability**: Trust-boundary modifications, shell commands, and state transitions require explicit human reviewer sign-off.
- **Authoritative CI**: Local `gate()` passes are advisory signals; repository CI and independent peer review remain authoritative for production deployments.

See also: [Installation](installation.md), [CLI Reference](cli-reference.md), [Configuration](configuration.md), and [Troubleshooting](troubleshooting.md).
