# Resume an interrupted session

1. Confirm repository, branch and work ID. Preserve local edits. Ask the host to run `workflow resume --work-id FEAT-001 --format slim` with your ID. Use full JSON if the summary requests it.
2. Compare the reported revision, current diff and task record. `recorded_changes` groups ledger paths by task, not the current Git diff. Large file lists may be shortened or omitted to keep recovery information visible. Request `--format json` for all recorded paths. Review `recorded_blockers`, `stale_tasks` and check counts when present. Reload changed or uncertain sources. A recorded pass describes the earlier run only.
3. If interrupted during a write, find out whether it committed before considering a retry. For example, inspect the refund record instead of resending a request. Follow the [recovery table](adaptive-work.md#continue-safely) for unmatched receipts or pending checks.
4. Hand off: “Completed ___ at revision ___. Unverified ___. Next permitted action ___. Decision needed from ___.” Block on missing authority or evidence. Select the next skill explicitly.

## Check workspace health

Ask the host: “Show `workflow status` without changing anything. Which work needs review, which tasks have stale verification, and where is there no readable ledger?”

The unfiltered slim dashboard lists inconsistent items first, then other work needing review. Its 8 KiB summary reports omitted items; ask for JSON to see every workspace. A malformed requirements file can block continuation even when its ledger is readable. If two paths claim one work ID, inspect both before asking the owner to reconcile them; DevFlow does not pick a winner.

For example, **Verified tasks in readable ledgers: 4/4** alongside **Readable ledgers: 1/2** says nothing about task coverage for the second work item. Inspect its reason and blockers. Work needing review counts continuation flags, not release failures. An empty workspace is not a quality verdict.

For one item, ask for `workflow status --work-id FEAT-001 --engineering` with its actual ID. Inspect open decisions, planned criteria, verification gaps, project knowledge changes and release status separately. Use `--format json` to inspect the underlying records. Missing evidence, a stale result and a failed check require different responses. None of these commands approves work.
