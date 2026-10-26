# Release process

1. Select release commit and generate a source inventory.
2. Run unit, integration, security and realistic end-to-end tests in fresh supported environments.
3. Independently validate signed CI evidence, reviewer authorization, dependency policy and vulnerability review.
4. Install into a clean test consumer; test upgrade and rollback from at least one supported prior layout.
5. Validate a real coding-host integration and a representative feature change.
6. Generate clean archive excluding Git history, caches, secret files, OS metadata and temporary workspaces.
7. Review `release-readiness.md`; permit production labeling only when all required gates pass.
8. Publish checksums, compatibility statement and recovery procedure.

This source package documents the process; it does not claim stages 2–5 have been fully executed.
