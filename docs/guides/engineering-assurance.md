# Engineering assurance

Use two reviews. **Specification:** would the proposed checks catch the wrong behavior? **Engineering:** does the changed revision pass those checks without regressions? If the specification says only “successful response”, passing a response test does not establish retry safety.

| Point | Evidence to inspect | Stop when |
|---|---|---|
| Before editing | Source, criterion, observable failure and independent test plan | The expected value comes only from the implementation |
| Verification | Original output, command, revision, negative cases and diff | Output is missing or applies to older code |
| Before release | Target environment, reviewed rollback, monitoring, accountable owner and required approvals | An applicable check or decision is unresolved |
| After release | Actual observations for that version and window, compared with agreed limits | A signal is absent or outside tolerance; escalate to the owner |

`devflow-quality-release` prepares an assessment, not a deployment. A successful rehearsal is not a production observation. Feed confirmed discrepancies back into [knowledge review](living-knowledge.md); do not silently relax a criterion to turn a failure into a pass.

## Release decisions

```text
Before: candidate → rollback rehearsal → owner decision
After authorized deployment: observation → compare → escalate or record
```

[Related diagrams and sources](../visualizations/README.md#07-quality-and-governance)
