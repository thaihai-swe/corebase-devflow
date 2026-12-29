# Tool Providers

<!-- devflow:starter -->

Describe approved host integrations, their limits, data boundaries and fallback. Do not include credentials or enable providers here.

## Optional integrations

Native search, editing and project checks are the starting point. Use additional tools only where useful and permitted.

## GitNexus

Explore dependencies and change impact. Verify repository identity and index freshness, then confirm relationships in source. Fall back to search and diff. Indexing requires separate permission.

## Context Mode

Filter bulky logs or search results. Verify that known failures, exit codes and raw evidence remain accessible. Use bounded native retrieval for small results or when filtering obscures relevant details.

## OpenCodeReview

Code-change engineering verification uses OCR delegation: the CLI selects files and resolves rules; the coding host model reviews actual changes. Use the installer’s explicit OCR setup option or a compatible existing CLI; no separate OCR provider/API key or upstream review skill is needed. Missing OCR blocks that review, not unrelated work. Retain scope, rule groups, per-entry coverage, findings and snapshot-bound evidence. Host permissions, costs and data boundaries still apply. Delegation does not establish independence or acceptance.

## Project decisions

Record host, provider, approved scope, authority, data boundaries, configuration reference and last availability check separately. Installer guide selection does not install, enable, verify or authorize a tool.
