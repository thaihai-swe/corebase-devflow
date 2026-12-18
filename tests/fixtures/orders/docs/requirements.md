# Order cancellation

Reserve positive integer quantities within available stock. Invalid requests change nothing.

- AC-001: Cancelling a paid reservation restores the full quantity, records one refund request and emits one cancellation event. Retries do not repeat these effects.
- AC-002: Shipped orders cannot be cancelled.
- AC-003: Unpaid orders create no refund row.
- AC-004: Event insertion failure rolls back the complete cancellation.
- AC-005: Boolean quantities are invalid. Reserving exactly the remaining stock is valid.
- AC-006: Unknown orders leave state unchanged. A failed refund insert rolls back; retry after recovery records a single refund and event.
- AC-007: Cancellation affects only the selected order and its SKU. Consumers receive `order_id` and `kind: cancelled`.
- AC-008: Failed order insertion restores the entire pre-reservation state.
