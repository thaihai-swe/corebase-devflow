# Greenfield development guide

**Example:** appointment-booking API.

1. Init and discover business assumptions, audience, availability model, and security requirements.
2. Product creates user journeys, FRs, NFRs, exclusions and measurable acceptance criteria.
3. Architecture defines API, service, data store, identity/trust and booking concurrency boundaries.
4. Roadmap defines foundation, availability, booking, reschedule and release milestones.
5. Milestone breaks booking into slot retrieval, reservation creation, duplicate prevention and integration acceptance.
6. Specify a duplicate-booking feature (no two confirmations for the same exclusive slot), design transaction boundaries, and define concurrency tests.
7. Implement on a branch, execute tests, review negative cases, and record evidence.
8. Milestone verification aggregates individual feature results and integrated API behavior.

**Caution:** steps 2–8 require an AI host and developer work; the CLI cannot create a complete production booking service automatically.
