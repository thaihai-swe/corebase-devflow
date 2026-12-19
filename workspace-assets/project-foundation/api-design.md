# API Design

<!-- devflow:starter -->

Link native API specifications. Explain compatibility, authorization and retry behavior without duplicating fields.

## Contract review

Identify the caller, operation, required permissions and authoritative interface. Distinguish absent, empty and invalid values. Describe observable side effects and error semantics.

## Retries and compatibility

Explain whether repeating a request can duplicate work. Specify how callers distinguish a rejected request from an unknown outcome. Identify affected consumers before changing fields or defaults.

## Verification

Link contract checks for valid requests, denied access, invalid input and compatibility with supported consumers.
