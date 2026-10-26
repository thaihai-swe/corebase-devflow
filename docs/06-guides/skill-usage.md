# Skills use and invocation

Each `skills/devflow-<name>/SKILL.md` defines entry conditions and output responsibilities. Its `references/` and `templates/` provide focused guidance; `examples/` shows illustrative handoffs.

Suggested order: init → discover → product → architecture → roadmap → milestone → specify → design → tests → tasks → implement → verify → release. Decision, knowledge, maintain are available as needed.

Natural-language requests (e.g., "Use devflow-engineering-specify for M04-S01") are *host prompts*, not built-in terminal commands. The current CLI `skills` command lists skills but does not cause an AI host to invoke a skill. Confirm how your coding host discovers skill folders before relying on invocation semantics.
