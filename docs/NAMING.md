# Naming decision

**Keep:** CoreBase SpecHarness (brand/product), `specharness-` (all 16 public skills), `specharness` (harness module). The name is recognizable, matches upstream reputation and the product remains spec-driven even as control/context grow.

Avoid `delivery-*`, `spec-*`, `harness-*` as simultaneous canonical skill prefixes. During upstream migration expose old commands as deprecated aliases, and point all of them to one canonical skill/engine. Do not rename public GitHub repo automatically.

The following remain *internal* subsystem names, not public skills: `context-compiler`, `lifecycle-controller`, `traceability-index`, `change-impact`, `evidence-ledger`, `knowledge-store`.
