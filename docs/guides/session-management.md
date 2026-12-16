# Resume an interrupted session

1. Confirm repository, branch and work ID. Preserve local edits. Ask the host to run `workflow resume --work-id FEAT-001 --format slim` with your ID. Use full JSON if the summary requests it.
2. Compare the reported revision, current diff and task record. Reload changed or uncertain sources. A recorded pass describes the earlier run only.
3. If interrupted during a write, find out whether it committed before considering a retry. For example, inspect the refund record instead of resending a request. Follow the [recovery table](adaptive-work.md#continue-safely) for unmatched receipts or pending checks.
4. Hand off: “Completed ___ at revision ___. Unverified ___. Next permitted action ___. Decision needed from ___.” Block on missing authority or evidence. Select the next skill explicitly.
