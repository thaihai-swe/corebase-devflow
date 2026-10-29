> **Reference status:** This document preserves the previous design and workflow detail. The old context compiler and engineering harness are removed. Commands and machine-enforcement descriptions for those components are not current instructions. Provider catalogs and engineering methods remain part of the workflow. See [current documentation status](../README.md).

# AI host and harness architecture deep dive

DevFlow sits between an AI coding host and a project repository. It is not the AI itself. It supplies skill instructions, selects project context, and records engineering work and evidence. The host runs the model and tools. Project files remain the authoritative content.

This guide is for developers who use DevFlow and developers who maintain it. It distinguishes the intended workflow from the behavior in the inspected source. For command details, see the [CLI reference](../guides/cli-reference.md). For context details, see [context and memory](../guides/context-and-memory.md).

## 1. Architecture in one view

```text
 User request
      |
      v
 AI coding host: model, conversation, file tools, command permissions
      |
      +---- reads ----> Skill instructions, references, templates
      |
      +---- invokes --> Context compiler ---- reads ---> Project files
      |                       |                          and harness state
      |                       v
      |                 Selected text and metadata
      |                       |
      |<----------------------+
      |
      +---- reads and writes --------------------------> Project files
      |
      +---- invokes --> Harness runtime: tasks, artifacts, reviews,
                         checks, workflow and acceptance
                                      |
                                      v
                           .devflow/project.json
                           Operational records and references
```

The arrows are calls and data transfers. They are not proof that a host integration has been tested. The host must choose to read the skills and invoke the CLI. DevFlow does not automatically run a model or the next skill.

| Component | Owns | Main purpose | Does not establish |
|---|---|---|---|
| User | Request and decisions | Define the desired outcome | That the implementation meets it |
| Coding host | Model, conversation, tools, permissions | Perform AI-assisted work | That the agent followed every instruction |
| Skills | Procedures, references, templates | Guide the agent's work | That a command ran or a review occurred |
| Context compiler | Selection and delivery metadata | Prepare a bounded project briefing | That the AI understood or retained it |
| Project repository | Requirements, design, source, tests, artifacts | Hold authoritative project content | That the content is correct or approved |
| Harness runtime | Tasks, records, checks and gates | Make declared work and evidence inspectable | That all dependencies were declared |
| Local state | Operational records and references | Persist harness decisions across calls | Authenticated identity or an isolated runtime |

## 2. The coding host and the skills

The coding host is the environment that calls the model and provides file and command tools. It owns model invocation, the host conversation, tool permissions, and process isolation. DevFlow does not replace those controls.

The skill packages under [`skills/`](../../skills/) contain `SKILL.md` files and supporting references and templates. A skill tells the agent how to perform a class of work and what output to prepare. The agent or host must read those files. The context compiler does not automatically add skill instructions to its project context pack.

Skill instructions are not executable security policy. Selecting a skill does not prove that the host invoked the harness. A recorded skill invocation is evidence that a CLI caller created a record; it does not prove that a model understood or followed the instructions. Live host integration remains unverified.

## 3. Project content and harness state

A consuming project owns its requirements, architecture documents, code, tests, and delivery artifacts. The harness records paths, digests, status, relationships, and evidence in `.devflow/project.json`. Project document bodies remain in the project files; context packs are transient.

For example, a registered source contains a path, a trust label, a SHA-256 digest, and the work items for which it is required. The digest gives the harness a baseline for change detection. It does not contain the document text or prove that the document is correct.

Trust labels are caller-supplied metadata. A project file can still contain malicious instructions. The host must apply its own trust and permission rules. The local state file does not authenticate a caller or reviewer.

The state implementation in `specharness/state.py` (`../../specharness/state.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`) provides project-relative path validation, JSON persistence, atomic replacement, and locking for cooperating writers. It does not lock all project source files or provide multi-tenant isolation.

## 4. One request through the layers

The example uses `FEAT-001` as a work item. Paths are examples in a consuming repository. Create the request file before registering it.

### 4.1 Register the work and its source

After initializing the target repository, a caller can register a task and a required request source:

```bash
python3 -m specharness task --id FEAT-001 --scope feature --check feature-tests
python3 -m specharness source --path docs/requests/feature-001.md \
  --trust authoritative_project --required-for FEAT-001
```

The task ID joins subsequent records. Source registration records the current digest. If a required registered file later changes, a context or gate check can report it as stale. Registration is explicit: DevFlow does not discover every relevant requirement or code dependency.

### 4.2 Prepare a briefing

The agent reads the relevant skill and can request context:

```bash
python3 -m specharness compile --task FEAT-001 --skill devflow-engineering-specify
```

The CLI dispatches to `specharness/context_engine.py` (`../../specharness/context_engine.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`). The current compiler collects candidates, checks required registered source digests, ranks candidates, applies total and channel budgets, and returns selected text and metadata. Required content that does not fit is reported as incomplete; optional content can be omitted. `READY` means the compiler's checks passed. It does not mean the pack contains every fact needed for the task.

The host can read more files with its own tools. A context pack is a briefing, not a sandbox or a replacement for investigation.

For strict tasks, the compiler checks built-in skill prerequisites. Register required project sources and inspect other files through host tools. See section 7.

### 4.3 Perform work and record outputs

The host performs the edits and invokes commands. The harness can record skill invocations and artifact metadata. Artifact registration references an existing or intended project path; it is not a substitute for authoring or reviewing the document.

The strict workflow connects specification, design, tests, tasks, implementation, and verification. `specharness/skill_lifecycle.py` (`../../specharness/skill_lifecycle.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`) checks prerequisites, required output headings, ownership, handoffs, and stage transitions. These structural checks do not establish the quality of an artifact.

### 4.4 Run checks and evaluate acceptance

A declared check can be confirmed and executed through the runtime. `run-check` captures required sources and declared file inputs, runs the command outside the state lock, then checks the snapshot again before recording the result. It records status, output, and a run ID. Commands run with the caller's privileges; the runner is not a sandbox.

The gate evaluates declared checks, prerequisite tasks, reviews, required source freshness, invalidation, and policy conditions. `gate` reads the decision. `accept` evaluates the same gate while holding the mutation lock before recording acceptance. A manually entered passing claim is not independently verified execution evidence.

A passing check proves only what its command and declared inputs cover. Files omitted from the input declaration can change without making that evidence stale. Reviewer identities are self-declared. Human review and independent CI remain necessary.

## 5. Context selection and delivery

The compiler's job is to supply bounded, traceable input, not to decide the whole solution.

| Input | How it can enter the current compiler | Important boundary |
|---|---|---|
| Registered source | Source record in project state | A changed required digest makes context stale |
| Task artifact | Artifact record associated with a work item | Intended skill-specific requirements depend on the disconnected route |
| Foundation document | Existing files under `docs/00-project/` | Optional unless separately required |
| Root instructions | Existing `AGENTS.md` | Host instruction loading remains separate |
| Project finding | A current source-linked knowledge record | Current source digest does not prove the finding is correct |
| Code and tests | Host file and search tools | The compiler has no configured search roots |

Selection uses a total budget and channel budgets. The default unit is UTF-8 bytes; character budgets are available. The token estimate is a character-based heuristic, not a model tokenizer or a measurement of the full host prompt. Required content is not silently truncated. Optional content can be omitted.

The compiler has no configured search roots. Use host tools to inspect code and tests. No general secret redaction is provided.

## 6. Why `conversation_sessions` exists

`conversation_sessions` is a collection in `.devflow/project.json`. It is not the host's conversation transcript and does not store the source document bodies. `specharness/session.py` (`../../specharness/session.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`) uses it for two separate purposes:

1. Record acknowledged section fingerprints so later compilations can omit unchanged text.
2. Record progress checkpoints for a work item and conversation.

### 6.1 Full delivery and reuse

Without a conversation ID, compilation returns the full selected content. With an explicit conversation ID, the harness can compare the selected sections with the acknowledged baseline for that conversation and work item.

```text
Compile → receive selected text and pack ID → acknowledge pack
                                               |
                                               v
                                  Save selected manifest as baseline
                                               |
Next compile → return changed or new sections and removed identifiers
```

Acknowledgment is separate from compilation. Before updating the baseline, the runtime checks the pending pack, baseline generation, source digests, and applicable finding text. A pack can be rejected if its sources changed before acknowledgment. The latest acknowledged manifest replaces the prior baseline; it is not a permanent union of all text ever delivered.

Reuse happens after selection and budgeting. It can reduce delivered text, but does not free selection budget for extra sources in that compilation. Actual token or cost savings depend on the host and provider: [UNKNOWN] without measurements in the intended environment.

### 6.2 Context loss and checkpoints

A fingerprint is not document text. The harness cannot detect host conversation compaction or prove that the model still has an acknowledged section. Use a new conversation ID for a new chat. After context loss under the same ID, use `--reset-context` to send a full baseline again.

Checkpoints can record an objective, progress, blockers, decisions, and a next action. They do not complete a workflow stage or replace evidence. `session-status` returns these records separately; checkpoints are not automatically turned into narrative context.

### 6.3 Keep or remove?

The feature is optional. Without `--conversation`, callers get a full briefing each time. That is the simpler operating mode and avoids reliance on a persisted delivery baseline.

Keep deduplication if repeated packs are large, the host reliably acknowledges them and handles context loss, and measurements show a useful benefit. Consider removing or simplifying it if those conditions do not hold. Checkpoints and deduplication solve different problems; assess them separately. Removal changes existing commands and stored-state behavior, so it requires an explicit design decision and migration plan. Do not treat the current session record as a security boundary or proof of model understanding.

## 7. Selecting project context

Register required project files with `source`. The compiler selects whole registered files and available foundation files. Use host tools to inspect additional documents, code, and tests. There is no project-specific route configuration or automatic search-root configuration. Strict delivery uses built-in skill prerequisites.

## 8. Maintainer map

| Question | Start with | Follow the call or record |
|---|---|---|
| How does a command reach the runtime? | `specharness/__main__.py` (`../../specharness/__main__.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`) | CLI dispatch and context entry points |
| How is context assembled? | `specharness/context_engine.py` (`../../specharness/context_engine.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`) | `assemble`, candidate selection, budgets, `_retrieved` |
| Where are intended routes defined? | `specharness/routes.py` (`../../specharness/routes.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`) | `contract`, `prerequisites` |
| How is context reused? | `specharness/session.py` (`../../specharness/session.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`) | `prepare`, `compile_delta`, `acknowledge`, checkpoints |
| What is stored and locked? | `specharness/state.py` (`../../specharness/state.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`) | Load, save, paths, digests and locks |
| How are tasks and checks managed? | `specharness/engine.py` (`../../specharness/engine.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`) | Source registration, `run_check`, `evaluate_gate`, invalidation |
| What happens at skill entry and exit? | `specharness/skill_lifecycle.py` (`../../specharness/skill_lifecycle.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`) | `begin` and `finish`; compare with intended route contracts |
| How are source-linked findings managed? | `specharness/knowledge_engine.py` (`../../specharness/knowledge_engine.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`) | `remember` and `recall` |

See `tests/test_context.py` (`../../tests/test_context.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`) and `tests/test_workflow.py` (`../../tests/test_workflow.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`) for expected contracts. Run the tests against the current working tree before relying on their results.

## 9. Operational decisions

- Use the host's permission and isolation controls. DevFlow does not sandbox checks or authenticate reviewers.
- Register required sources and declare relevant check inputs. Undeclared dependencies cannot be reliably invalidated.
- Prefer full context delivery when the host cannot reliably track acknowledgment and compaction.
- Treat `READY`, a digest, an acknowledgment, and a passing command as narrow statements. None proves overall software correctness.
- Check the current source and test results before relying on documented strict lifecycle or route behavior.
