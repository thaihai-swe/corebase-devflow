# Code-Design Principles

> Ownership: Project-owned starter (created only when absent; never overwritten by kit upgrades).

Follow the repository's existing approved engineering standards and `AGENTS.md` instructions. This page provides defaults, not an independent higher-priority instruction source.

## Read before you write

- Inspect similar code before adding files; match local structure and style.
- Choose the smallest design that satisfies approved requirements.
- Keep fetching, domain logic, and presentation separated when they change independently.
- Use interfaces only for real boundaries or multiple implementations.
- No speculative wrappers, ports, injection slots, or deep inheritance.
- Preserve invariants behind validated APIs; never expose mutable internal state.
- Compose behavior rather than inherit it.

## One Contract and One Resolution Path

- One spelling and representation per intent.
- One canonical entry point for resolution, loading, and state changes.
- Move repeated caller setup into a shared helper.
- Centralize variant dispatch in one registry/resolver; avoid duplicated switches.
- Keep shared interfaces and implementations aligned; hide concrete-only behavior.

## Failures must reach a decision-maker

- Surface errors to a decision-maker; never return silent empty results.
- Distinguish no result, unavailable dependency, and skipped work.
- Make required setup internal or fail explicitly when absent.
- Validate schemas, docs, config, examples, and code together on behavior changes.

## Abstraction Check & Deep Modules

- Deletion test: keep a module only if deleting it duplicates complexity across callers; collapse it if deletion only concentrates work in one caller.
- Deep modules: maximize behavior behind small, simple public interfaces. Avoid shallow pass-through wrappers.
- Interface is the test surface: callers and tests cross the same seam. Do not invent internal mock seams when the public interface is testable.
- Require two distinct adapters before a permanent seam abstraction. One adapter is a hypothetical seam.

## Conditional architectural patterns (only where justified)

Do not impose Clean Architecture, ports and adapters, or Domain-Driven Design on a simple codebase merely because they appear below. Adopt a pattern only where existing architecture, complexity, coupling, or an approved decision warrants it. Match the project's established approach.

### Clean Architecture & Layering

- **Dependency Direction:** Source dependencies point inward toward core domain logic. Entities do not import persistence, HTTP frameworks, or UI libs.
- **Separation of Concerns:** Isolate business rules from persistence and transport. DB handles or HTTP objects do not pass into pure domain entities.
- **Ports & Adapters:** Where a stable external boundary needs independent implementations or testing, consider a domain port with an outer adapter; do not introduce speculative ports.
- **Rich Models When Needed:** Domain entities with business invariants may own their transitions and validation. Simple transport/data records can remain simple records.

### Domain-Driven Design (DDD)

- **Ubiquitous Language:** Code identifiers match `docs/00-project/glossary.md` and domain packs. Do not substitute generic technical synonyms for business terms.
- **Aggregate Roots:** When transactional invariants span several entities, consider a root that controls consistency and child changes.
- **Value Objects:** Consider immutable value objects for repeatedly validated domain concepts; avoid wrappers that add no invariants.
- **Bounded Contexts:** Do not force a monolithic entity across divergent domains. Use separate models with explicit boundary mappings.

## Verify the path you claim to have fixed

- Run an end-to-end command exercising the changed path and verify side effects.
- Search for equivalent shapes when fixing a repeated defect class.
- Do not claim success from compilation, mocks, or type checks alone when the real path is testable.
