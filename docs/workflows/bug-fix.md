# Focused bug fix

**Trigger:** reproducible defect with bounded expected behavior.

1. Observe failure and capture the exact reproduction, environment and current revision. If not reproducible, investigate rather than asserting a cause.
2. With `devflow-engineering-tests`, define the regression case and expected result (normally observe it fail before the fix).
3. Use `devflow-development-tasks` only when tasks/dependencies are nontrivial; implement smallest authorized fix with `devflow-development-implement`.
4. Run the regression plus affected surrounding tests, then `devflow-quality-verify` evaluates evidence.

Existing requirements/design may be cited rather than rewritten if unchanged. An interface/security impact requires wider engineering-design and review stages. A nonpassing test leaves the defect OPEN, not approved.
