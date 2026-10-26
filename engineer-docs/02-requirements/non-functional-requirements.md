# Non-functional requirements and verification status

| ID | Quality expectation | Evidence / gap |
|---|---|---|
| NFR-01 | No silent loss of mandatory context | Baseline covered by context tests; char-budget semantics |
| NFR-02 | File-backed write integrity | Atomic replace, fsync, POSIX flock; power-loss matrix not tested |
| NFR-03 | Traceable decisions | Source-scoped review records, not authenticated identity |
| NFR-04 | Repeatable local checks | Executed command captures exit and output; not sandboxed |
| NFR-05 | Safe relative path access | `within()` resolves and rejects root escapes; race/symlink attacks require further analysis |
| NFR-06 | Host portability | Python 3.11+ intended; POSIX lock currently restricts cross-platform behavior |
| NFR-07 | Recoverable sessions | Delta tracking exists; interrupted-step recovery unproven |
| NFR-08 | Performance | No representative large-repo latency or context-quality benchmark yet |
| NFR-09 | Confidentiality | No documented secrets filtering or isolation guarantee |
| NFR-10 | Usability | CLI and skill docs available; actual host invocation not validated |

Quantitative SLAs, concurrency envelopes, supported OS matrix and context relevance benchmarks must be established before general production release.
