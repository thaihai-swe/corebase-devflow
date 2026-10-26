# ADR-003 — Structured skill packages

**Status:** Adopted.

**Decision:** Preserve sixteen `specharness-*` skills. Each owns a stage or supporting discipline; its `SKILL.md` is the entrypoint and `references/`, `templates/`, `examples/` provide progressively loaded detail.

**Consequence:** No executable enforcement inside prompts. Skill outputs must still satisfy explicit runtime/API validation and human review.
