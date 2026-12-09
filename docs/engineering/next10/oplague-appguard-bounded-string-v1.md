# NEXT-10: OPlague AppGuard bounded string checks

## Outcome
Make identifier and relative-path validation stop at their configured byte ceilings rather than scanning the entire NUL-terminated input. Keep decisions, audit semantics, public ABI and read-only boundaries unchanged.

## Rolling horizon

| # | Stage / outcome | Evidence / acceptance gate | Risk / contingency | Confidence | Status |
|---|---|---|---|---|---|
| 1 | Inspect AppGuard limits, callers and C smoke tests | Confirm configured identifier/path ceilings | Keep scope in the existing guard module | High | Verified |
| 2 | Add bounded NUL-length helper | Scan no further than the limit plus terminator; reject over-limit | Avoid limit-plus-one overflow | High | Ready |
| 3 | Use bounded length for identifiers | Exact limit accepted; one byte over denied | Preserve the identifier allowlist | High | Ready |
| 4 | Use bounded length and bounded searches for paths | Exact limit accepted; one byte over denied | Avoid unbounded strlen/strchr scans | High | Ready |
| 5 | Add exact-boundary and over-limit regressions | C tests assert limits and audit counts | Preserve audit callback behavior | High | Predicted |
| 6 | Run standalone AppGuard smoke test | C executable passes with strict warnings | Use repository-supported compiler | Medium | Predicted |
| 7 | Run sanitizer coverage | ASan/UBSan report no invalid access or overflow | Keep fixtures NUL-terminated and in-bounds | Medium | Predicted |
| 8 | Review read-only/security guarantees | No filesystem, driver or process side effects | None expected | High | Predicted |
| 9 | Run repository test/build matrix | Rust workspace and Python tests remain green | C fixture workflow may be separate from Cargo CI | Medium | Predicted |
| 10 | Review PR checks and refresh next work | Verified checks and next bounded-input targets recorded | Do not label this a full antivirus engine | High | Predicted |

## Known / Inferred / Unknown

- Known: AppGuard exposes configurable identifier/path byte ceilings but uses strlen and strchr during validation. Existing tests cover normal paths and traversal, not exact maximum lengths.
- Inferred: Bounded scans cap attacker-controlled validation work at the configured ceiling while preserving current decisions.
- Unknown: Which external binaries compile the embedded AppGuard source directly. Public signatures and structures remain unchanged.
