# Changelog

## Unreleased — kit 0.0.1

- Unified the product name and added checks for package versions against `devflow_runtime.__version__`.
- Separated knowledge metadata, trust rules and command capture while retaining existing imports. Repeated excerpts reuse redaction within one request.
- Added responsive Mermaid diagrams with source fallback and browser checks for the production site.
- Added checksum verification for pinned bootstrap archives and rehearsal tests for upgrade and rollback.

Development installs still follow `main` by default. A full commit ID now requires `DEVFLOW_SHA256`. See the [installation guide](docs/guides/installation-and-setup.md) before upgrading. This entry is not a release or approval.
