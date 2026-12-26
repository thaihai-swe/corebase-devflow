# Write an actionable request

Give the agent a source, an observable change, a boundary and a stopping point. Separate facts from guesses.

**Too broad:** “Fix checkout.”

**Investigate:** “In our test environment, a repeat cancellation appears to change inventory twice. Compare stock before and after both calls. Reproduce first; report the failing assertion and stop before editing.”

**Specify:** “For paid cancellations, use the refund policy at the supplied revision. Keep the existing response shape. Ask the owner about expired orders. Draft criteria only.”

**Resume:** “Compare the recorded task revision with the current diff. List stale checks and missing permissions before continuing.”

## Ask for a review before writing

Choose one request. These examples use Codex syntax; use `/` instead of `$` for Claude Code.

**Clarify a decision:** `$devflow-product-define Check the retention policy first. For account deletion, ask the first unresolved question only. Do not edit files.`

If policy is silent, a useful question is: “When an account has invoices under retention, should deletion disable access while preserving invoices, or should we reject the request?” If policy already settles that case, cite it instead. An answer about access does not establish how long to keep records.

**Assess an existing boundary:** `$devflow-architecture-design Assess only: trace cancellation eligibility through the API and worker. Should both call one policy? Report in chat without edits.`

Look for evidence that the rules actually change together. A useful assessment cites callers and tests, compares keeping separate rules with sharing one policy, and names a check and rollback path. Similar names alone do not justify merging responsibilities. Missing requirements are a gap, not permission to invent a target design.

Remove credentials and customer data. If a prompt contradicts an approved contract, surface the disagreement rather than treating the prompt as a new approval.
