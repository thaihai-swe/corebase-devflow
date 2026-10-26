# Milestone-driven delivery

**Illustration:** Existing Universal Agent Harness has completed M3 and selects M4-S01 Tool Descriptor & Registration.

1. Verify M3 completion using external evidence and register appropriate prerequisite tasks in SpecHarness.
2. Register M4 requirements and kernel architecture as required context sources for M04-S01.
3. Compile context for `specharness-specify`, explicitly resolve stale/missing sources.
4. Produce feature specification including tool name identity, schemas, security effects, catalog registration and run-scoped exposure.
5. Capture reviews; design Python contracts; write tests and implementation tasks.
6. Implement in the *target* repository, not the SpecHarness package unless explicitly developing SpecHarness itself.
7. Run tests, require security review where necessary, and verify M04-S01 against declared checks.
8. Proceed to M04-S02 only when its prerequisites are accepted; close M4 only after integration checks.

**Data caveat:** This example illustrates a consuming project's workflow. The uploaded ZIP contains no actual Universal Agent Harness code or accepted M3 verification records.
