# Brownfield development guide

1. Discover actual existing code and its tests before changing behavior; register authoritative source references.
2. Preserve existing integration/API contracts and identify consumers; create an ADR only when altering system-level architecture.
3. Specify the delta and regression criteria, including security and migration outcomes.
4. Design minimal changes and list affected modules, data and test suites.
5. Plan tests first or alongside design; implement on a branch.
6. Run appropriate local tests and the project's independent CI; record precise evidence.
7. If a requirement changes, invalidate linked downstream work and rerun affected tests.

Do not treat a positive `gate()` result as proof of full repository regression safety if required tests were not declared.
