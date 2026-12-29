# CoreBase DevFlow — Repository-Native AI Engineering Harness

**Engineer software with AI. Not just generate code.**

[Build an AI software factory](docs/guides/team-adoption.md) with your existing tools. DevFlow connects specifications, authorized changes and verification evidence. Your team controls acceptance and release.

Start with one question. For example, in Codex:

- `$devflow-engineering-investigate Why does retrying a cancellation issue two refunds? Reproduce it without changing code.`
- `$devflow-engineering-specify Define cancellation rules using our current API. Which decision needs an owner?`
- `$devflow-quality-verify Check FEAT-001 against the original evidence. Would the tests catch a duplicate refund?`

These are alternatives, not steps. For interrupted work, [check what is safe to resume](docs/guides/adaptive-work.md#continue-safely).

CoreBase DevFlow helps AI coding agents understand existing systems, produce testable specifications, implement authorized changes, verify actual outcomes and keep engineering knowledge current throughout the software lifecycle.

> The AI provides intelligence. DevFlow provides engineering discipline. The repository preserves knowledge. Evidence establishes confidence. Humans retain authority.

The [five pillars](docs/specs/product-and-requirements.md#product-identity-and-positioning) are Living Knowledge, Adaptive Workflow, Context Engineering, Reliable Execution and Engineering Assurance.

You invoke one of 16 skills at a time. The skills use a **zero-dependency Python 3.9+ runtime** to assemble relevant context, apply templates, and track tasks in JSON ledgers. You don’t need to run internal CLI commands. Your coding host provides the model, file tools, and execution permissions.

**Try the [specification workflow](docs/guides/specification-driven-development.md).** Ask the agent to turn one request into observable criteria, identify the most consequential unanswered question and stop before coding. Then [inspect engineering status](docs/guides/reliable-execution.md#engineering-status) to see which criteria have tests, tasks and fresh verification.

Install in an existing project:

```bash
bash /absolute/path/to/corebase-devflow/install.sh --target /path/to/project
```

In a terminal, choose the operation, host and documents by number. Review before confirming. For scripts, use `--non-interactive`.

- [How a governed AI software factory works](docs/guides/governed-factory.md) — follow a refund request through planning, independent verification and a reviewed improvement.
- [Inspect factory operations](docs/guides/factory-operations.md) — locate stale evidence, review improvement candidates and preview activities without invoking a skill.
- [Choose the smallest safe workflow](docs/guides/adaptive-work.md) — start with one intent, resume interrupted work and protect existing projects.
- [What makes DevFlow different?](docs/guides/what-makes-devflow-different.md) — specification-driven development and how to measure its value.
- [AI software factory architecture](docs/guides/architecture-overview.md#ai-software-factory-architecture) — what DevFlow owns and what stays with your team, host and delivery tools.
- [Quickstart](QUICKSTART.md) — installation, host discovery and your first skill.
- [Onboarding guide](docs/guides/onboarding.md) — skill-first walkthrough of all 16 skills.
- [Workflow playbook](docs/guides/workflows.md) — feature, bug-fix, greenfield, brownfield, milestone, and recovery flows.
- [Optional tools](docs/guides/installation-and-setup.md#optional-providers-and-host-integration) — Context Mode for large tool outputs, GitNexus MCP for code relationships. Neither is required.
- [Documentation index](docs/README.md) — guides, reference, and diagrams.
- [Maintainer guide](docs/specs/README.md) — specifications and contract checks.

Code-change verification uses **OpenCodeReview delegation** with your coding host’s model. You can install or update the CLI globally via npm, use an existing executable, or skip setup; skipping leaves that review blocked but other work usable. Scripts can opt in with `--install-ocr`. No separate OCR API key is needed. See [OCR setup](docs/guides/installation-and-setup.md#opencodereview-delegation-setup).

## Artifact-first work, canonical JSON task ledger & boundaries

- Installation creates `artifacts/work/`, `artifacts/milestones/`, `artifacts/releases/` and `artifacts/archive/` without sample work or placeholder records.
- Active work lives only under `artifacts/work/{work-id-and-name}/` (`FEAT-001`, `BUG-001`, `EN-001`) without requiring milestones.
- Structured task plans use `implementation-tasks.json` with deterministic updates, `task approve --actor --note`, `task authorize`, `task next`, `task graph`, `task check --run`, and `task verify --from-report`.
- Installation adds host skills, `.corebase-devflow/`, and missing project starters including `AGENTS.md`. [Choose foundation (default), full or applicable topics](docs/reference/target-project-structure.md). Product documentation and diagrams stay on the [documentation site](https://thaihai-swe.github.io/corebase-devflow/).
- Boundaries: DevFlow does not enforce host permissions, auto-invoke skills, manage host context windows, or grant human approval. Structural `PASS` (`exit 0`) is never a production or semantic certification.

[Explore engineering traceability](docs/specs/engineering-traceability.md) — generate an offline HTML report for one work item, inspect test results and find missing links. [View the payment retry example](website/src/public/examples/payment-retry.html).

## For maintainers: reproduce the checks

Users can start with a skill; these commands are for evaluating the source checkout.

- `python3 tools/assess_quality.py --offline-suite` checks contracts, tests, scenarios and host layouts without running a model.
- `python3 tools/assess_quality.py --benchmark-transport` compares response bytes and calls across formats.
- `python3 tools/benchmark_retrieval.py` times repeated excerpts from the architecture guide. Use `--project PATH --file RELATIVE.md` for another local checkout. Review the reported status alongside timings.
- `python3 tools/assess_quality.py --benchmark-feature` measures context selection for a fixture.

Report the revision and environment with measurements. Payload size is not actual token cost or engineering quality. See [live pilot evaluation](docs/guides/live-pilot-evaluation.md) for independent outcome comparisons.
