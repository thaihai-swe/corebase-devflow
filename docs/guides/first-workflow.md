# Your first workflow: specify one retry

Use the disposable orders project from [workshop step 1](workshop.md). Run the supplied baseline checks first. If they fail, resolve the setup before asking an agent to change anything.

1. Open the temporary project in your [host](hosts/README.md). Without a host, do the comparison on paper.
2. Select `devflow-engineering-specify` and ask: “Use docs/requirements.md. Specify a repeated paid cancellation. Limit edits to this work’s specification. Do not implement.”
3. Compare the proposed criteria with the source. Ask which observable effect would reveal a second refund even if both responses looked identical.
4. Inspect the work record and diff. Expect a requirement linked to an acceptance criterion, not application changes. An example criterion: after two identical requests the refund count is one and stock has been restored only once.
5. If an effect is unspecified, ask its owner and keep it unresolved. Otherwise review the criterion before separately selecting `devflow-engineering-tests` for an independent check.

The result is a reviewable expectation, not proof of an implementation. [Practice detecting a regression](workshop.md) or [improve your input](writing-effective-inputs.md).
