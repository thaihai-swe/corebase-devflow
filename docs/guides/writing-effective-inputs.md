# Write an actionable request

Give the agent a source, an observable change, a boundary and a stopping point. Separate facts from guesses.

**Too broad:** “Fix checkout.”

**Investigate:** “In the local orders fixture, a repeat cancellation appears to change inventory twice. Compare stock before and after both calls. Reproduce first; report the failing assertion and stop before editing.”

**Specify:** “For paid cancellations, use the refund policy at the supplied revision. Keep the existing response shape. Ask the owner about expired orders. Draft criteria only.”

**Resume:** “Compare the recorded task revision with the current diff. List stale checks and missing permissions before continuing.”

Remove credentials and customer data. If a prompt contradicts an approved contract, surface the disagreement rather than treating the prompt as a new approval.
