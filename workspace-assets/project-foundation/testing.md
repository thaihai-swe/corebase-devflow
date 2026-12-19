# Testing

<!-- devflow:starter -->

Describe test layers, fixture isolation, regression expectations and required evidence. Keep commands in development setup.

## Recommended practices

Derive expected outcomes from requirements or contracts, not the code under test. Prefer checks that fail for a meaningful defect. Keep assertions specific enough to distinguish a correct result from an unrelated success.

## Test selection

Use focused tests for local logic, integration or contract tests for boundaries and end-to-end checks for critical user journeys. Match the layer to the failure being investigated. Link applicable project gates and any authorized omissions.

## Boundary conditions

Partition inputs by expected behavior. Exercise values on either side of a boundary and at the boundary itself. Consider empty, malformed and repeated inputs, interruption and recovery when applicable.

## Test isolation

Use independent fixtures and non-sensitive data. Control clocks and randomness where they affect results. Clean up resources on failure. Do not hide intermittent failures behind retries.

## Regression testing

Establish the expected behavior from an independent source. Reproduce the defect when practical, then demonstrate that the check distinguishes the faulty behavior from the correction. Check adjacent behavior without weakening existing assertions.

## Verification evidence

Record the revision, environment, command or method, expectation, actual result and limitations. Retain the original failure when a retry succeeds. Distinguish failed, blocked and unexecuted checks. Passing checks do not establish acceptance.
