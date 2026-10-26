# Documentation navigation and authority

This directory documents the **actual** source distribution supplied for the release-preparation exercise. It is not evidence of production certification.

| Read first | Canonical location |
|---|---|
| Product, audience and limits | [Product](01-product/product-overview.md) |
| Requirements and acceptance | [Requirements](02-requirements/product-requirements.md) |
| Boundaries and architecture | [Architecture](03-architecture/architecture-overview.md) |
| Module-level designs | [Design index](04-design/README.md) |
| Lifecycle and practical scenarios | [Workflows](05-workflows/end-to-end-sdlc.md) |
| Installation and CLI | [Getting started](06-guides/getting-started.md) |
| Testing and security | [Quality](07-quality/testing-strategy.md) |
| Release criteria and operations | [Release](08-release-operations/release-readiness.md) |

## Precedence

1. Observed Python source and executed tests determine **current implementation claims**.
2. `shared/` contains intended cross-skill standards; distinguish advisory prose from runtime enforcement.
3. `skills/*/SKILL.md` and each skill's `references/`, `templates/`, `examples/` define AI procedures and artifact formats.
4. `docs/` explains current behavior, usage and risks. Proposed capabilities are not production guarantees.
5. Proposals are explicitly labeled **planned**. A missing or unexecuted test is `NOT_RUN`, not `PASS`.

The current source package includes tests and a Python project manifest. Consult the validation report for the scope and limits of the recorded results.

## Practical workflows

- [Three supported entry paths](05-workflows/three-primary-workflows.md)
- [Universal Agent Harness practical guide](05-workflows/CoreBase%20DevFlow%20%E2%80%94%20Complete%20Practical%20Guide%20for%20Universal%20Agent%20Harness.md)
- [Skill usage and artifact responsibilities](06-guides/skill-usage-and-artifacts.md)
