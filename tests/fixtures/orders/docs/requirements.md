# Order cancellation

Reserve positive integer quantities within available stock. Invalid requests change nothing.

- AC-001: Cancelling a paid reservation restores the full quantity, records one refund request and emits one cancellation event. Retries do not repeat these effects.
- AC-002: Shipped orders cannot be cancelled.
- AC-003: Unpaid orders create no refund row.
- AC-004: Event insertion failure rolls back the complete cancellation.
