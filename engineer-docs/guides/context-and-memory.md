> **Reference status:** This document preserves the previous design and workflow detail. The old context compiler and engineering harness are removed. Commands and machine-enforcement descriptions for those components are not current instructions. Provider catalogs and engineering methods remain part of the workflow. See [current documentation status](../README.md).

# Context and memory deep dive

This guide explains how DevFlow selects information for an AI task. It also explains what persists between invocations. Read the [architecture](../architecture/architecture-overview.md) first. Use the [skill guide](skill-catalogue.md) to identify each skill's documents. Use the [cost guide](context-cost.md) to interpret size measurements.

The implementation authorities are context_engine.py (`../../specharness/context_engine.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`), routes.py (`../../specharness/routes.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`), text_sections.py (`../../specharness/text_sections.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`), session.py (`../../specharness/session.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`), and knowledge_engine.py (`../../specharness/knowledge_engine.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`).

## 1. Four different kinds of information

| Kind | Where it lives | What it does | How the AI receives it |
|---|---|---|---|
| Skill instructions | `skills/devflow-*/SKILL.md`, references, checklist, template | Defines the AI's method and owned output | The host or agent reads the files. The compiler does not automatically add them |
| Project and feature documents | Project `docs/`, source tree, `artifacts/{id}/` | Defines current facts, requirements, design, and evidence | Compiled source text or direct file reads through host tools |
| Conversation delivery records | `conversation_sessions` in `.devflow/project.json` | Records which selected sections were acknowledged in a named conversation | Used to decide which text to send again; it does not store document bodies |
| Recorded knowledge | `knowledge` in `.devflow/project.json`, linked to a source file | Stores a reusable finding with a source digest | Current findings can enter a context pack; `recall` returns one exact key |

A context pack is a briefing. It contains selected document text and metadata. A fingerprint is a SHA-256 digest. DevFlow uses fingerprints to detect changed content. A fingerprint does not give the AI the original text.

## 2. How context reaches the AI

```mermaid
sequenceDiagram
    participant U as User
    participant A as AI in coding host
    participant C as DevFlow CLI
    participant F as Project files and state
    U->>A: Invoke a skill with task and intent
    A->>F: Read SKILL.md and focused references
    A->>C: Run skill-begin or compile through a tool
    C->>F: Read sources, artifacts, and fingerprints
    C-->>A: Tool result with selected text and metadata
    A->>C: context-ack after receiving the pack
    A->>F: Inspect more files and perform the skill
```

This is an operating pattern for an agent with shell and file tools. DevFlow does not call a model API. The tool result can give context directly to the agent; the user does not need to paste it when the agent runs the command itself.

The skill packages describe local harness use as optional. Selecting a skill alone does not prove that the agent ran the CLI. Host support for skill selection and tool-result delivery is external. Live host integration remains unverified. Read `skill_invocations` and command results when you need evidence that the wrapper was used.

## 3. What the compiler considers

The compiler builds candidates, checks required inputs, ranks candidates, then applies budgets.

| Source | How it enters selection | Required by default? | Important limit |
|---|---|---|---|
| Registered project source | `source --path … --trust … --required-for …` | Yes when `required_for` contains the task or `*` | A changed registered digest blocks required context |
| Registered task artifact | Artifact belongs to the work item | Earlier artifacts are required by the strict skill contract | Required specifications and designs also need current approval |
| Project foundation | Existing files under `docs/00-project/` | No | Candidates are `project-context.md`, `glossary.md`, `code-design.md`, `engineering-conventions.md` |
| Root rules | Existing `AGENTS.md` | No, unless registered as required | Compiler selection does not replace the host's own instruction loading |
| Recorded finding | Matching work-item ID or built-in skill tags | No | Stale findings are omitted |

The strict compiler checks earlier delivery stages, required artifacts, and reviews. `READY` does not prove that every relevant project fact was selected.

Task metadata and session checkpoints are not automatically formatted into narrative source text. The context result names the task. `session-status` returns checkpoints separately. The agent must inspect those records when resuming work.

## 4. Register sources and inspect other files

Registration records a file path, trust label, digest, and required work-item IDs:

```bash
python3 -m specharness source --path docs/request.md --trust authoritative_project --required-for FEAT-001
```

The current compiler selects whole registered files. It does not support project-configured section selection or automatic search roots. Read other relevant files with host tools. Required source files must fit the applicable total and channel budgets.

## 5. Search and sections

The Markdown section parser also supports trace anchors elsewhere in the runtime. It is not a configurable context selection interface. The compiler has no configured search roots, so it does not automatically retrieve code excerpts. The host must inspect relevant code and tests directly.

## 6. Required content and optional content

Required entries sort before optional entries. Optional entries sort by relevance score and path. Work-item knowledge matches receive a higher score than tag-only matches.

The compiler enforces both the total budget and each channel budget. Required content that does not fit causes `CONTEXT_INCOMPLETE`. It does not silently shorten that content. Optional content can be omitted. Explanations state why.

`CONTEXT_INCOMPLETE` means this briefing cannot satisfy declared prerequisites. `READY` means the compiler's checks passed. It does not mean the briefing contains every fact needed to solve the task.

Inspect selection without printing source bodies:

```bash
python3 -m specharness context-explain --task FEAT-001 --skill devflow-development-implement --budget 20000 --budget-unit bytes
```

`context-explain` describes selection before conversation reuse. It does not report a conversation's actual delta delivery. Use a conversation-aware `compile` result for that.

## 7. Conversation acknowledgment and reuse

Without `--conversation`, compilation returns full selected content. It does not reuse old fingerprints.

With an explicit conversation ID, the compiler compares selected sections with that conversation's acknowledged baseline. The state key contains both the conversation ID and the work-item ID. Two chats with different IDs do not share the baseline.

```bash
python3 -m specharness compile --task FEAT-001 --skill devflow-engineering-specify --conversation chat-001
python3 -m specharness context-ack --task FEAT-001 --conversation chat-001 --pack PACK-returned-id
```

Use the actual pack ID. Acknowledge only after the agent receives the text. Compiling twice without acknowledgment can return the same text twice.

| Event | Delivery result |
|---|---|
| First pack in a conversation | All selected sections |
| Same selected content after acknowledgment | No repeated section bodies |
| A newly selected section | That section's text |
| Selected section text changed | Changed section text, if source baseline checks pass |
| Previously selected content disappears from selection | A `removed` identifier; removal can result from source availability or budget changes |
| Different work item or conversation ID | Full selected content |
| Context reset | Clear that conversation's baseline and return full selected content |

Acknowledgment checks current source digests, finding text, generation, and baseline. A source change between compile and acknowledgment makes acknowledgment fail. Compile again after resolving any controlled-source changes.

The baseline becomes the latest acknowledged selected manifest. It is not a permanent union of every source ever seen. A section omitted from that manifest can be sent again if it is selected later. Shared unchanged sections can be reused across skills while they remain in the baseline.

The compiler selects content under budgets before it removes acknowledged text. Reuse reduces delivery size. It does not free selection budget for more optional sources in the same compilation.

## 8. New chats, compaction, and checkpoints

DevFlow cannot detect whether an AI host compacted its conversation. Persisted fingerprints do not establish that the AI still has document text.

| Situation | Required operating action |
|---|---|
| New chat | Choose a new conversation ID |
| Same ID after context loss or host compaction | Pass `--reset-context` |
| Agent needs progress and blockers | Read `session-status` |
| Work needs to pause | Record `session-checkpoint` with the next action |

```bash
python3 -m specharness compile --task FEAT-001 --skill devflow-development-implement --conversation chat-001 --reset-context
python3 -m specharness session-checkpoint --task FEAT-001 --conversation chat-001 --objective 'Add parser' --progress 'Parser written' --blocker 'Regression check pending' --decision 'Reuse existing error type' --next-action 'Run declared checks'
python3 -m specharness session-status --task FEAT-001 --conversation chat-001
```

Checkpoint records persist objective, progress, blockers, decisions, next action, and timestamp. They do not mark a stage complete. They do not replace the implementation record or verification evidence. Pending context packs are bounded to 20 per conversation record; compile again if an older pack expired.

## 9. Durable project knowledge

```bash
python3 -m specharness remember --key parser-errors --source docs/03-architecture/architecture-overview.md --finding 'Reuse the existing parser error interface' --actor alice --tag architecture --work-item FEAT-001
python3 -m specharness recall --key parser-errors
```

`remember` stores one finding with the current digest of an existing source. Reusing a key replaces its record. It does not approve the finding or write a project memory document. The `system-knowledge` skill can author that document separately.

`recall` returns a record with a computed `CURRENT` or `STALE` status. Context compilation selects findings linked to the task or matching the skill's fixed tags. It omits stale findings. Current means the cited source digest still matches. It does not prove that the finding is correct.

There is no automatic lesson promotion, memory compaction, expiry policy, or domain-trigger directory loader. Memory documents enter the pack through normal source registration. Review findings when their sources change.

## 10. Failure diagnosis

| Observation | Check | Action |
|---|---|---|
| Required source is stale | Registered digest versus current file | Review the change; update the baseline and repeat affected work |
| Required content exceeds budget | `missing_required`, channel and total usage | Use a smaller source file or increase the total budget; channel limits also apply |
| Repeated text is still delivered | Conversation ID, work item, acknowledgment | Acknowledge the received pack; use the same live conversation |
| AI lacks text after compaction | Baseline exists but host lost content | Reset context and deliver again |
| Finding is absent | Work-item/tag match and source freshness | Inspect the finding and its source |
| Expected code is absent | Source registration | Register it or read it through host tools |

For artifact reviews, declared-input evidence, and acceptance, continue with the [runtime workflow](runtime-workflow.md). These are harness checks, separate from context delivery.
