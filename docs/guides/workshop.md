# Workshop: prevent a duplicate refund

Use a disposable project. No deployment, live model, API key or production data is needed for the first exercise. Run the shell examples from the kit root using Bash and Python 3.9+.

## 1. Rehearse a change offline

```bash
lab=$(mktemp -d)
cp -R tests/fixtures/orders/. "$lab/"
bash install.sh --target "$lab" --host codex --no-init
(
  cd "$lab" || exit 1
  df=./.corebase-devflow/bin/corebase-devflow
  "$df" workflow inventory
  "$df" workflow route --intent investigate --risk billing
  python3 -m unittest discover -s tests -p 'check_*.py'
)
```

Expect inventory to find `docs/requirements.md`, routing to recommend investigation first with billing safeguards, and all baseline checks to pass. This is an intentionally working baseline. In the disposable copy only, change the stock restoration arguments from `(qty, sku)` to `(1, sku)`. Run the same tests again. `test_paid_replay` should fail: a three-item reservation must restore **three**, not one. Undo just that edit and rerun. The exercise leaves the temporary project in `$lab` for inspection.

## 2. Practice with a reviewer

Use an authorized coding host only if you want to try the skills. The facilitator plays the product owner. Give the developer this request without the expected outcomes: “A customer tries to cancel a paid order twice. Define the behavior.”

1. Select `devflow-product-discover` to trace the order handler, stock mutation and event consumer. Distinguish current behavior from desired behavior. Ask what is unknown about payment processing.
2. Separately select `devflow-engineering-specify`. Ask the owner about retries, shipped orders, unpaid orders and transaction failure. Capture testable criteria without prescribing code. Stop on unresolved decisions.
3. Review the first spec before looking at tests. Can a second person predict stock, refund count and event count? Run `check --work-id ID --spec` with the actual ID. A structural pass cannot resolve an ambiguous expectation.
4. Only after the review, use the test skill to plan independent checks. Challenge the plan with the one-unit defect above. Record what caught it and whether an unnecessary artifact changed any decision.

## 3. Team exercise

Give two groups the API producer and JavaScript consumer. Propose renaming `order_id`. Each owner records their revision and consumer constraint. Compare the [contract and unit checks](../reference/cli-and-api.md#conditional-design-and-delivery-checks) before planning. Have both tasks declare the same schema target; inspect the overlap before splitting ownership. Do not start tasks from this recommendation.

Close by recording a proposed retry lesson and asking a different team to explain where it should **not** apply. Use the [learning loop](living-knowledge.md#from-correction-to-prevention). For evaluation on real repositories use the [pilot guide](live-pilot-evaluation.md), not this public rehearsal as a hidden benchmark.

## Facilitator debrief

Have each group name one missing assertion and demonstrate a failure the current suite would miss. Compare with the [cookbook](../examples/README.md). Separate mistakes in the rule from mistakes in the implementation. Record whether the exercise changed a decision.
