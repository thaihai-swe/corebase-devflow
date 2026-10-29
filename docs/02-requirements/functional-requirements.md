# Functional behavior grouped by capability

**Authority:** The requirement text and priority in [product-requirements.md](product-requirements.md) are normative. This guide groups those IDs and defines observable behaviors; it does not introduce replacement identifiers.

## Skill catalog and workflow — DF-PROD-01..03

The package exposes exactly sixteen named skills with `SKILL.md`, procedure, checklist and one output template. Workflows can begin from a bounded existing request without compulsory roadmap work. A feature's scenarios distinguish positive and negative outcomes before implementation. Inspect actual user goals and canonical project sources before creating artifacts.

## Artifact and context — DF-ART-01..03, DF-CTX-01, DF-KNOW-01

Generated work records stable IDs and source references. Planned scenarios are distinct from executed evidence and authorized approval. Requirement changes trigger a documented impact assessment; project memory contains factual findings, provenance and review triggers. Context selection honors required sources before optional enrichment.

## Installation and validation — DF-INST-01..03, DF-VAL-01..02

Apply, dry-run, validate, no-init and uninstall have distinct effects. Hash ownership prevents accidental takeover or deletion. Standalone validators report structural findings, not truth or permission. See [installation design](../04-design/installation-design.md) and [validation design](../04-design/validation-design.md).

## Portability and distribution — DF-PORT-01..02, DF-REL-01

Maintainer tools use Python 3.9+ standard library. Host names map to dedicated project-relative destinations; independent discovery remains external. Distribution excludes caches and OS metadata.

See [acceptance criteria](acceptance-criteria.md) for testable normal, negative, and edge paths.
