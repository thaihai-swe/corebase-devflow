# devflow-product-init — quality checklist

## Stage-specific acceptance

- [ ] Existing project documents and managed installation files are distinguished.
- [ ] Toolchain claims point to observed files or commands.
- [ ] Missing paths are not silently re-created or marked complete.
- [ ] No existing project-owned file is overwritten without reconciliation.

## Shared integrity and review

- [ ] All applicable required and conditional input roles are resolved or recorded as BLOCKED, never fabricated.
- [ ] Output follows this skill's unique template and its contractual destination (or a reconciled project-owned path).
- [ ] Evidence and source freshness are cited; NOT_RUN, UNKNOWN and NOT_APPROVED are not converted into PASS.
- [ ] No unrelated artifacts are created, no approval is inferred, and no next skill is automatically invoked.
- [ ] Handoff identifies current work ID, artifacts, blockers, actual status and prerequisites for the next user invocation.

- [ ] Legacy project profile locations were checked and any existing authoritative profile was preserved without duplication.
