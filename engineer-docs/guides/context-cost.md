> **Reference status:** This document preserves the previous design and workflow detail. The old context compiler and engineering harness are removed. Commands and machine-enforcement descriptions for those components are not current instructions. Provider catalogs and engineering methods remain part of the workflow. See [current documentation status](../README.md).

# Context and token cost deep dive

This guide explains what DevFlow measures, what the AI receives, and which costs remain outside the compiler. Read [context and memory](context-and-memory.md) for selection and conversation behavior. Read the [skill matrices](skill-catalogue.md) for the document flow of each skill.

The source authorities are context_engine.py (`../../specharness/context_engine.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`), session.py (`../../specharness/session.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`), the CLI (`../../specharness/__main__.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`), and the measurement tool (`../../tools/context_cost_report.py`, removed; retrieve from Git revision `6d5c417b16c227caba3fb957f33748f8d8daac40`).

## 1. Four quantities that must stay separate

| Quantity | What it counts | Current measurement |
|---|---|---|
| Selected source text | All text selected before conversation reuse | `used_bytes`, `used_characters`, `estimated_tokens` |
| Delivered source text | New or changed selected sections after acknowledged reuse | `delivery_bytes` on conversation results; sum delivered `sources[].text` for character estimates |
| Serialized tool result | JSON field names, paths, digests, explanations, manifests, and text | Not budgeted by the compiler; the measurement tool reports it for its fixture |
| Actual model input/output | Host instructions, skill reads, conversation, tool results, output, and any other host content | [UNKNOWN] without the host's token/usage records |

The compiler's budget is a limit on selected source text. It is not a limit on the complete model prompt or CLI JSON response.

## 2. What a skill invocation can add to the conversation

```text
Host instructions and tool definitions
  + user's request and earlier conversation
  + skill instruction file
  + procedure, template, checklist, and shared contracts read as needed
  + context CLI result
  + direct source/test/config reads
  + check output, reviews, coverage, and progress results
  + AI-authored engineering documents and replies
```

Only the selected source bodies in the context result are included in the compiler's source budget. The compiler does not automatically include or count the skill package. It also does not count direct file reads, host messages, generated output, or whole-conversation history.

Conversation-aware results include text under both `sources` and `changed`. Passing the full JSON result through a tool can repeat the same text in both fields. A metadata-rich result can also remain large when delivered source text is empty. The runtime does not provide a token-minimal host adapter that removes this overhead.

## 3. Units, defaults, and estimator

DevFlow measures UTF-8 bytes and Unicode characters. It estimates tokens as:

```text
estimated_tokens = ceil(selected_characters / 4)
```

There is no model tokenizer in the compiler. Code, non-English text, identifiers, and JSON can differ substantially from this estimate. The field is diagnostic. It is not a bill or an exact model-window count.

| CLI entry point | Default source budget | Default unit |
|---|---:|---|
| `context` | 15,000 | bytes |
| `compile`, `delta`, `context-explain`, `skill-begin` | 20,000 | bytes |

`--budget-unit characters` changes the accounting unit. Default numeric channel limits use the chosen unit too.

| Channel | Default limit | Content |
|---|---:|---|
| rules | 4,000 | Root rules such as selected `AGENTS.md` |
| project | 4,000 | Registered project sources and findings |
| artifacts | 8,000 | Registered task artifacts |
| retrieved | 4,000 | Reserved for retrieved excerpts; no search roots are configured |

Both total and channel limits apply. Raising the total alone does not fix an artifact-channel overflow. Required content that does not fit returns `CONTEXT_INCOMPLETE`. Optional content is omitted with an explanation. There is no automatic output-token reserve or total-conversation hard cap.

For example, 5,000 ASCII characters use 5,000 bytes and have an estimate of 1,250 tokens. A project-channel source of that size exceeds the default 4,000-byte channel limit even when the total budget is 20,000 bytes. Multibyte text can reach a byte limit with fewer characters.

Legacy `used_chars` reports bytes. `budget_chars` is a legacy numeric alias. Use explicit unit fields and `used_bytes`/`used_characters` for new integrations.

## 4. Measured skill-resource sizes

The following snapshot was measured from this checkout on 28 October 2026. Reproduce it with:

```bash
python3 -B tools/context_cost_report.py
python3 -B tools/context_cost_report.py --json
```

The tool reads the skill files and creates a temporary project for the delivery example. It does not change this project's task state, run AI calls, or run verification commands.

`All local resources` means this skill's `SKILL.md`, procedure, checklist, and Markdown templates. It excludes shared contracts, project files, host instructions, and generated output. A progressive read can use less. A real invocation can read much more. Values are character-based estimates, not tokenizer measurements.

| Skill | SKILL.md bytes | SKILL.md estimated tokens | All local resources estimated tokens |
|---|---:|---:|---:|
| devflow-product-init | 4,077 | 1,020 | 1,548 |
| devflow-product-discover | 3,791 | 948 | 1,470 |
| devflow-product-define | 3,783 | 946 | 1,477 |
| devflow-architecture-design | 3,845 | 962 | 1,472 |
| devflow-planning-roadmap | 3,714 | 929 | 1,393 |
| devflow-planning-milestone | 3,983 | 996 | 1,525 |
| devflow-engineering-specify | 4,667 | 1,167 | 1,833 |
| devflow-engineering-design | 4,037 | 1,010 | 1,627 |
| devflow-engineering-tests | 4,513 | 1,129 | 1,937 |
| devflow-development-tasks | 3,858 | 965 | 1,612 |
| devflow-development-implement | 3,966 | 992 | 1,766 |
| devflow-quality-verify | 3,826 | 957 | 1,626 |
| devflow-quality-release | 3,678 | 920 | 1,453 |
| devflow-architecture-decision | 3,620 | 905 | 1,424 |
| devflow-system-knowledge | 3,721 | 931 | 1,458 |
| devflow-system-maintain | 3,738 | 935 | 1,456 |

These numbers change when the skill text changes. Rerun the tool before using them to compare another checkout.

## 5. Measured full delivery and acknowledged reuse

The fixture has one registered request. Each skill selects the same whole file. The fixture contains no full feature implementation and does not measure the six-stage workflow. It isolates source delivery.

| Fixture step | Selected bytes | Delivered source bytes | Delivered source estimate | Complete JSON estimate |
|---|---:|---:|---:|---:|
| First pack | 88 | 88 | 22 | 802 |
| Repeat before acknowledgment | 88 | 88 | 22 | 802 |
| Repeat after acknowledgment | 88 | 0 | 0 | 449 |
| Other skill reuses source | 88 | 0 | 0 | 449 |
| New conversation | 88 | 88 | 22 | 802 |
| Reset original conversation | 88 | 88 | 22 | 802 |

The complete JSON estimate counts `json.dumps(result, indent=2)` plus its printed newline, as used by the CLI. It uses the same character heuristic. It is not a host tokenizer measurement. `skill-begin` adds an invocation wrapper, so its complete result has additional content.

The example shows three different effects:

1. Compilation does not acknowledge delivery. Repeated compilation can repeat source bodies.
2. Acknowledgment removes unchanged section bodies from the next delivery.
3. Zero new source bytes still produces JSON metadata. It does not mean zero model input tokens or zero cost.

Selection budgets apply before reuse. A smaller delta does not allow the current compiler to select extra optional content. The baseline is the latest acknowledged selected manifest. It is not a union of all historical context.

## 6. Per-step cost sources

The [skill catalogue](skill-catalogue.md) gives the exact procedural steps and inputs. This table explains which part can increase context cost at each common step.

| Step | New information that can be read | New output | Included in source budget? |
|---|---|---|---|
| Select skill | Entry instructions | Routing or scope response | No |
| Begin invocation | Selected source sections and JSON metadata | Invocation and context result | Source bodies only |
| Inspect project | Code, tests, relevant docs | Investigation findings | No, unless selected through the compiler |
| Use local method | Procedure, template, checklist, shared contract | Draft reasoning/document | No |
| Execute checks | Commands and actual output | Recorded results and run IDs | No |
| Finish/review | Artifact, current reviews, gate/coverage results | Handoff and review recommendation | No, unless later selected as artifact text |

DevFlow does not measure model reasoning tokens, generated document tokens, whole-run totals, cache charges, or provider usage. Those values remain [UNKNOWN] without host/provider telemetry. No per-skill dollar-cost or full-run token total is claimed here.

## 7. How to measure a real task

Use one work item and record the checkout, registered sources, budget, and conversation identity. Inspect selection first:

```bash
python3 -m specharness context-explain --task FEAT-001 --skill devflow-development-implement --budget 20000 --budget-unit bytes
python3 -m specharness compile --task FEAT-001 --skill devflow-development-implement --budget 20000 --conversation chat-001
```

Record selected bytes/characters, delivered text bytes, omitted sources, and serialized result size. Acknowledge only after receipt. Capture any additional file reads and tool outputs separately. Use the AI host's usage report for actual model input/output and billing. Record whether the host reused cached input or compacted the conversation; DevFlow does not establish either event.

For controlled comparisons, use the same files, source registrations, budget unit, and conversation state. Compare a new conversation with a correctly acknowledged continuation. Do not report fixture savings as production savings.

## 8. Current controls and their limits

| Control | What it can reduce | Limit |
|---|---|---|
| Focused skill-resource reads | Unneeded procedure/reference text | Agent behavior; compiler does not enforce it |
| Channel and total budgets | Selected optional text | Does not bound the JSON result or whole conversation |
| Acknowledged section reuse | Repeated source bodies | Requires a valid live-conversation baseline |
| Checkpoints | Reconstructing progress by rereading history | Agent must read them; compiler does not inject checkpoint prose automatically |

Use smaller relevant documents before increasing budgets. Preserve required facts and review scope. Real billing conclusions require measured host usage and the applicable provider rates.
