# Engineering Conventions & Code-Design Principles

<!-- devflow:starter -->

Record project-wide rules here. Keep detailed design and testing standards separate.

## Recommended practices

Keep changes focused on the requested outcome. Prefer a straightforward implementation over new infrastructure. Follow local patterns where they serve the same purpose; surface conflicting rules rather than silently choosing one.

## Project Constitution (non-negotiable invariants)

UNKNOWN — Record binding invariants, source and exception authority.

## Naming and code organization (required)

Prefer names that express intent and match the domain vocabulary. Group related responsibilities and avoid unrelated reformatting. Explain non-obvious decisions rather than restating code. Cite local examples and formatter configuration for binding conventions.

## Standards Index (required)

Link applicable standards and approved exceptions with scope and expiry.

## Dependency management

Prefer existing capabilities when sufficient. Before adding a dependency, check maintenance, compatibility, provenance, install scripts, transitive costs and license obligations. Follow native manifest and lockfile conventions. Verify affected builds and behavior after updates.

## Version control

Link the project's branch, commit, review and merge policies, protected paths and required checks. Keep changes independently reviewable. Check the diff for secrets, generated files and unintended deletions. Review does not authorize publishing.
