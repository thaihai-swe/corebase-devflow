# Engineering contract and failure semantics

## Authority and boundaries

The shared Context Engineer is a capability within the explicitly selected skill, not a new actor or autonomous service. Read-only context assemblening, scoped symbol fallback and freshness checks live in `runtime/devflow_runtime/context/`; structural evidence validation lives in `runtime/devflow_runtime/validators/`. The contract and project repository remain authoritative; selected context and receipts are derived observations.
The project repository owns requirements, code, verification and approvals. DevFlow owns skill instructions and installer-managed files identified by SHA-256. Host permission controls inference, context-window allocation and tool execution; a skills package cannot assert that permissions were granted. Each manually invoked `SKILL.md` follows its `references/contract.json`, and cross-skill context and provenance rules are defined in `shared/`. Project standards and domain indexes point to canonical rules by scope and bounded context; examples and knowledge notes never become instruction authority. The project retains canonical requirements, decisions, tests and knowledge. Deterministic Python utilities can inspect sources, validate structure, update authorized canonical task state, execute explicitly trusted configured quality/provider commands, and evaluate recorded evidence; they do not prove semantic correctness, grant host permissions, or approve engineering outcomes. Instruction trust and engineering-source authority are distinct (see [context design](../design/context-knowledge-design.md)).

## Configuration precedence
Explicit install flags take precedence over documented defaults. Named host aliases are normalized to a dedicated project-relative host directory. Existing adopter documents are preserved, never overwritten by scaffolding. There is no independent kit configuration registry.

## Artifact semantics
Document states, check outcomes and human approval are separate dimensions defined in [engineering integrity](../../shared/engineering-integrity.md#states-and-evidence). Canonical task execution and independent verification use the distinct states in [task workflow](../../shared/task-workflow.md#ownership-and-lifecycle). Validators inspect structure and provenance; they cannot grant approval or refresh stale evidence by inference.

## Handoff contract
A handoff states source revision and working-tree status, work ID, upstream artifact paths, consumed AC/TEST/TASK identifiers, completed and pending tasks, one next bounded action, produced artifacts, blockers, verification status, and next stage. Missing fields are reported, not guessed. A `suggested_next_manual_skill` is a suggestion only; the user explicitly invokes each subsequent skill. If preconditions fail, write an explicit blocker report without fabricating implementation evidence.

## Failure and recovery
Installer preflight identifies unowned paths, modified ownership entries, unsafe symlinks and manifests. Writes use atomic replacement; errors attempt compensating rollback. A system crash or power interruption cannot be claimed transactional: inspect managed-file hashes and rerun validate before further actions. Never automatically delete an unowned artifact. An interrupted engineering stage resumes from repository revision and artifact provenance, not assistant conversation memory.

## Design tradeoffs
No daemon, task scheduler or central orchestration store is provided. This reduces portability cost, but skill compliance depends on host behavior and independent project checks. Optional structural validators cannot certify semantic correctness or human approval.


Runtime implementations live under `runtime/` in the same layout used by installed projects. Task state, progressive context, read-only impact assessment and evidence-backed gates have separate owners. See [runtime responsibilities](../reference/runtime-interface.md). Maintainer entry points in `tools/` delegate to those modules.

### Workflow, living specification and context assembly interfaces

`runtime/devflow_runtime/workflow/router.py` is a thin read-only adapter over the existing artifact/assurance checks and route definitions. `runtime/devflow_runtime/workflow/living_specs.py` validates optional inline deltas and generates digest-bound previews for the existing project SRS; ownership and authorization stay with the project. `runtime/devflow_runtime/context/cli.py` composes the existing auto-handoff resolver and bounded retrieval into `context assemble`. These functions are installed as part of the deterministic runtime, not new services. The dependency direction remains host → selected skill → utility → project sources. The project SRS, task YAML and evidence remain authoritative; derived handoff receipts remain disposable.

### Shared path-safety boundary

`runtime/devflow_runtime/common.py::project_file` is the one portable project-path resolver for task source paths, artifact validation and assurance. It rejects traversal, absolute paths, malformed components, and symlink components. This is a filesystem containment boundary, not authorization to read arbitrary content. Context retrieval applies additional sensitive-path and file-type restrictions. Public compatibility functions remain in their respective modules and delegate to the shared resolver.

## Dependency rules for maintenance

Keep the executable boundary thin: `runtime/bin/corebase-devflow` routes only an explicit command to its owning domain CLI. Business rules belong in the named runtime component, not in the shell dispatcher or `tools/` compatibility wrappers. `runtime/devflow_runtime/common.py` owns transport-neutral identifiers, path containment and result/schema primitives. `runtime/devflow_runtime/tasks/` is the only writer of canonical task state; `runtime/devflow_runtime/context/` returns derived projections and never becomes an alternative task store. `runtime/devflow_runtime/workflow/` composes read-only checks, while validators and assurance are responsible for their respective diagnostics.

Do not add new orchestration, plugin registries, or release-packaging executables to solve simple file/CLI maintenance problems. The project repository remains the source of truth. Installer ownership metadata (`.corebase-devflow/manifest.json`) is required and is not release metadata.

### Context source boundary reuse

`context_harness/context_sources.py::safe_file` delegates lexical containment and symlink checks to `common.py::project_file`. It then applies context-specific denylisted directories and sensitive filename/extension restrictions. This separation prevents inconsistent containment logic without allowing the artifact/task readers to bypass their own domain contracts or relaxing the context read policy.


### Shared workspace location ownership

`runtime/devflow_runtime/common.py::resolve_feature_workspace` is the canonical work workspace
locator used by task storage, workflow, roadmap, and assurance. Artifact validation
retains a compatibility wrapper for the prior import path. Locating a workspace
does not validate or authorize its contents. Domain-specific checks remain in
their owning modules.
