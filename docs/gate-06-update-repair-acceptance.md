# CHEF Gate 06 — Update repair acceptance

Status: implementation and acceptance criteria, not a passed release gate.

Every supported update path must report the failed phase, a sanitized diagnosis,
the chosen repair, attempt count, post-repair validation, and final state.
Never report a candidate smoke test as full host acceptance.

| Fault | Required response | Acceptance evidence |
|---|---|---|
| Temporary network failure, timeout, HTTP 408/429/5xx allowlist | Retry read-only request at most three attempts total with delay | Inject transient success and permanent failure |
| Invalid TLS trust | Stop; use only independently trusted certificate repair where supported; verify again | Negative TLS test; real trusted-CA recovery separate |
| Invalid release metadata, digest or provenance | Fail closed; never execute or activate | Tampered metadata/archive and provenance rejection |
| Missing dependencies | Authorized fixed-provider repair, then rediscover and probe | Missing dependency and post-install verification |
| Candidate startup failure | Keep previous pointer; diagnose before any bounded safe retry | Smoke failure with unchanged pointer |
| Interrupted configuration update | Recover owned checkpoint under lock; verify original state | Fault injection and recovery tests |
| Failure after switching installer | Restore only independently verified previous version; never replay an ambiguous mutating operation | Stable launcher and rollback tests |
| Unknown or unsafe failure | Stop, preserve evidence and old version | Negative tests and unchanged state |

Release discovery retry policy is implemented. Full TLS repair integration,
dependency repair in the update flow, post-switch launcher rollback, actual
signed release validation, and cross-platform acceptance remain open.
No automatic code rewriting, privilege elevation, trust bypass, or blind
retry of mutating operations is permitted.

Gate 06 passes only when the focused tests, combined CI at the same exact
commit, and relevant live-host acceptance evidence pass. A missing or skipped
required test is not a pass. Gate 07 clean-host validation and publication
remain separate gates.
