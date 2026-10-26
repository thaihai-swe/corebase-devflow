# Product overview

**CoreBase SpecHarness** is a repository-native, Python-based engineering support harness for AI coding assistants and human developers. It combines sixteen structured engineering skills, project-local records, selected context, workflow controls, source-based traceability, quality evidence and sourced knowledge.

## Problem

Generative assistants can produce plans and code while overlooking approved requirements, changes, relevant design constraints or whether tests actually ran. SpecHarness supplies repeatable procedures and locally checkable prerequisites. It **does not** guarantee software correctness or replace code review, CI, secure execution or host permission enforcement.

## Audience and deployment model

- Engineers using an AI coding host to work on new or existing repositories.
- Tech leads reviewing feature, development-step and milestone completeness.
- Maintainers extending skills, contracts and adapters.

The current distribution is a local Python package and Markdown skill repository. It requires no hosted server, model-provider API, database server or vector index. The AI host reads skill instructions and performs code changes separately.

## Main capabilities

Skills: `skills/specharness-*/SKILL.md`; context: `specharness/context_engine.py`; state/evidence: `specharness/engine.py`; transitions: `specharness/workflow.py`; reviews: `specharness/assurance.py`; knowledge: `specharness/knowledge_engine.py`; session delta: `specharness/session.py`.

## Meaning of current maturity

**Supervised engineering pilot:** reasonable for non-production demonstrations and reviewed developer workflows. **Production gatekeeper / untrusted command runner:** not certified; host integrations, authentication, sandboxing and robust end-to-end deployment tests remain outstanding.
