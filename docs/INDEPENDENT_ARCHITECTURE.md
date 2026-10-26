# Independent Product Architecture

CoreBase SpecHarness is an independent, repository-native AI software engineering harness. It does **not** inherit upstream architecture, APIs, or compatibility requirements.

## Subsystem contracts

1. **Skills**: Human-readable Markdown procedures, targeted references, templates, examples, and clear deliverables. Skills do not enforce security policy.
2. **Context**: Project-specific declared source inventory, trust classification, source digests, mandatory completeness, relevance-sorted optional sources, session deltas. Source content is treated as data, not instructions.
3. **Workflow**: State transitions and recorded local reviews; real authenticated approvals require an external host or organization identity provider.
4. **Traceability**: Typed directed relationships and transitive invalidation. Acknowledging changes clears old evidence.
5. **Assurance**: Local subprocess checks are observed, not simply asserted; checks are not isolated and must only be run on trusted repositories.
6. **Knowledge**: Records must identify source location, fingerprint and author.
7. **Adapters**: Host planning is included; individual coding-host behavior must be independently validated.

## Fundamental boundaries

The harness is not an LLM runtime, command sandbox, Git attestation service, CI infrastructure, or authentication provider. Declarative gates work only for operations executed through its interface. Git worktree-wide provenance, command containment and verified identities require additional integrations.

## Artifact paths

`docs/` houses authoritative engineering specifications; `.specharness/project.json` is local derived workflow state and check metadata; `skills/` houses reusable engineering procedures. Avoid duplicated copies of approved requirements.
