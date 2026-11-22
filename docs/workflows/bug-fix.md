# Focused bug fix

**Trigger:** reproducible defect with bounded expected behavior.

1. Observe failure and capture the exact reproduction, environment and current revision. If not reproducible, investigate rather than asserting a cause.
2. With `devflow-engineering-tests`, define the regression case and expected result (normally observe it fail before the fix).
3. Use `devflow-development-tasks` only when tasks/dependencies are nontrivial; implement smallest authorized fix with `devflow-development-implement`.
4. Run the regression plus affected surrounding tests, then `devflow-quality-verify` evaluates evidence.

Every skill requires a separate explicit user invocation. Use the shortest safe flow. Existing requirements/design may be cited rather than rewritten if unchanged. For new standalone scope without valid requirements, invoke specify first to create `artifacts/{work-id-and-name}/requirements.md` (for example BUG-001); no milestone or invented project SRS is needed. An interface/security impact requires wider engineering-design and review stages. A nonpassing test leaves the defect OPEN, not approved.

For a small localized fix, `workflow route --profile quick` is advisory. Escalate material security, public interfaces, migrations, sensitive data or production impact.
