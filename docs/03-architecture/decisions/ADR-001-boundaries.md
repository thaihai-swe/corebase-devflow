# ADR-001 — Repository-native harness; no replacement AI loop

**Status:** Adopted in current implementation.

**Context:** AI coding hosts already provide model execution and tool permissions; a second agent loop would duplicate orchestration and enlarge attack surface.

**Decision:** Keep SpecHarness focused on engineering procedures, context, project state, and quality gates. Rely on host adapters for model/tool execution, permissions and task activation.

**Consequences:** Lower deployment complexity; real host integration and authenticated execution remain external dependencies. Host plans alone are insufficient to claim support.
