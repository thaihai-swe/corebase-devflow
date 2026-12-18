# Engineering cookbook

Choose a scenario, not a sequence. Select the named skill manually. Each prompt is illustrative. Only the five local orders checks below are executable examples; the other scenarios require your own decisions and evidence.

## Start a product or adopt a repository

**New product — `devflow-product-define`.** “Define a reservation service for a single shop.” Ask who owns stock and whether backorders exist. Draft the smallest scope: reserve available inventory, reject excess requests. Review a ten-item stock example with the owner: should requesting eleven reject the whole order? Record the answer and exclude payment settlement until requested.

**Existing project — `devflow-product-discover`.** “Trace cancellation from policy to storage without changing files.” In the [workshop copy](../guides/workshop.md), follow `docs/requirements.md` → `src/orders.py` → `tests/check_orders.py`. Compare the actual persisted effects with the policy. Report missing rules separately from observed implementation; ask before updating the project profile.

## Feature, defect or incident?

**New feature — `devflow-engineering-specify`.** “Allow cancellation of unpaid reservations.” Ask whether a refund should exist. Record the criterion: stock restored, no refund row. Plan separate assertions for both: `test_unpaid` checks only the refund side. Review [the specification](../guides/specification-driven-development.md) before implementation.

**Known bug — `devflow-engineering-specify`.** “Restoration increments by one regardless of reservation size.” In the workshop copy introduce the one-unit defect. Record expected stock 10, actual 8 after cancelling three. Require a failing `test_paid_replay` before an authorized repair and all five checks after. A single-item test would miss this.

**Incident — `devflow-engineering-investigate`.** “An event write failed; did we partially cancel?” Use the local `test_rollback` simulation only. Compare all four tables before and after failure. The injected error and unchanged snapshot establish local rollback, not what happened in production. Request redacted incident evidence before attributing a real cause.

## Run the local checks

From the disposable project root, not the kit root:

```bash
python3 -m unittest discover -s tests -p 'check_*.py' -v
```

| Check | Expected observation on the original fixture |
|---|---|
| `test_invalid_quantity` | Invalid inputs leave the snapshot unchanged. |
| `test_paid_replay` | Stock returns to ten. One refund and event survive a retry unchanged. |
| `test_shipped` | Cancellation is rejected without mutation. |
| `test_unpaid` | No refund is recorded. |
| `test_rollback` | Event failure rolls back all effects. |

## Change boundaries safely

**Refactor — `devflow-engineering-design`.** “Extract stock restoration without changing behavior.” Capture the baseline behavior and side effects. Keep transaction ownership in the caller. Compare pre/post results and inspect the failure path for an early commit. Reject a refactor that breaks rollback even if successful calls match.

**API change — `devflow-engineering-design`.** “Rename the order identifier in a proposed event.” List consumers and supported versions. Agree on an overlap period or a versioned contract. Run old and new payloads through each reader. Keep the old field until its owner confirms migration.

**Migration — `devflow-engineering-design`.** “Add a cancellation timestamp.” In a disposable database, seed active and historical orders. Decide what unknown historical time means before backfill. Rehearse upgrade and restore, compare row counts, null semantics and old-reader behavior. Document the recovery point. Do not run against shared data.

## Coordinate delivery

**Parallel work — `devflow-development-tasks`.** “Split contract and consumer work.” Map targets and dependencies. If both tasks edit the schema, give one owner the schema and mark the reader dependent on it. Check the revised overlap report and require integrated verification before closure.

**Interrupted work — `devflow-development-implement`.** “Inspect only; my session ended after a write.” Compare the receipt, diff and recorded task revision using [session recovery](../guides/session-management.md). If the write landed but tests did not run, request verification rather than replaying the edit.

**Requirement change — `devflow-engineering-specify`.** “Revisit the shipped-order rule.” Record the existing prohibition and proposed exception. Identify affected consumers and `test_shipped`. Get owner confirmation before changing the expected result. Keep the retry constraint and rerun unaffected regression cases too.

**Multiple repositories — `devflow-engineering-design`.** “Coordinate the producer and mobile reader.” Pin each revision, owner and compatibility check. Ask the reader owner to test the proposed event independently. Link their result to the producer decision. A missing consumer report remains unresolved even if producer tests pass.

**Release — `devflow-quality-release`.** “Assess the retry fix without deploying.” Collect the reviewed build, rollback rehearsal, duplicate-refund signal and owner. Record missing evidence before launch. After an authorized deployment, compare actual counts and traffic over the agreed window. Zero duplicates with no traffic is inconclusive.
