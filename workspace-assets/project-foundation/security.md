# Security

<!-- devflow:starter -->

Specify required input validation, access checks, secret handling and review rules.

## Recommended practices

Identify the assets at stake and who can cross each trust boundary. Default to the least access necessary. Use maintained security libraries and established project controls.

## Input and output boundaries

Validate type, size, range and permitted values at the receiving boundary. Keep data separate from executable instructions. Encode output for its destination and avoid exposing implementation details in errors.

## Access control

Verify identity and permission for the requested action and resource at the enforcement boundary. Do not rely on client-side restrictions. Check denied access as well as expected access.

## Secrets and privacy

Use approved secret storage. Keep credentials out of source, logs, examples and fixtures. Collect only needed data and follow applicable access, retention and deletion rules. Escalate suspected exposure through the authorized response process.

## Security review

Identify changed privileges, dependencies and data flows. Link controls to verification evidence and unresolved gaps. Record applicable policies and their scope; this guidance does not establish compliance.
