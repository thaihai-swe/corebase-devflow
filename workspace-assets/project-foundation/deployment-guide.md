# Deployment Guide

<!-- devflow:starter -->

Document prerequisites, deployment steps, validation signals and rollback conditions. Execution requires separate authorization.

## Before deployment

Identify the authorized target, candidate artifact, prerequisites, access boundaries and expected health signals. Confirm who can stop or reverse the deployment and which steps are irreversible.

## Execution plan

For each approved step, link the maintained command or automation, required inputs, expected result and stop condition. Keep credentials outside the guide.

## Validation and recovery

Compare observed signals to the agreed baseline. State when to pause, escalate or request rollback. Include recovery verification and data reconciliation, not just process restart.
