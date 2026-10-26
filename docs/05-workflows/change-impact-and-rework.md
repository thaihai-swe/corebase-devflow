# Change impact and rework

When a requirement or source changes:

1. Compare the changed file with its recorded digest; identify whether it is a registered mandatory source.
2. Run context compilation to make stale required sources explicit.
3. Use `link` relationships to determine known dependents. Missing links mean impact coverage cannot be guaranteed.
4. Run `invalidate --source <artifact-ID-or-source>` for the applicable known source/link graph.
5. Review changes to specification, design, tasks, tests, approvals and evidence.
6. Do not simply acknowledge invalidation and accept: rerun checks and any required reviews; confirm gate state.

The current graph supports explicit directed edges. It is not a complete code dependency index. Human review remains necessary for semantic impacts and security changes.
