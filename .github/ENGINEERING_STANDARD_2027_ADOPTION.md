# Engineering Standard 2027 — OPlague adoption

**Baseline:** [Ivan-VHS Engineering Standard 2027](https://github.com/Ivan-VHS/Reaper/blob/main/.github/ENGINEERING_STANDARD_2027.md), v1.0, 2026-12-28. This document supplements `AGENTS.md`, the VHS workstream map, language profiles and device-transaction safeguards.

## Repository-specific acceptance rules

1. Keep OPL and OPLAG distinct until a versioned migration proves their compatibility. Parser support, a language catalogue entry or an external executable does not establish integrated runtime support.
2. Keep device and driver inventory read-only by default. Metadata matches are evidence candidates, not proof of compatibility or permission to mutate the host.
3. Every privileged PnP/Driver Store transaction must pass through the guarded device-management path: exact target, fresh evidence, expiring plan, typed confirmation, already-elevated session, allowlisted argument vector, post-state verification and an auditable receipt.
4. Never weaken driver signature enforcement or use force-removal as a generic recovery path. Fail closed when device identity, authorization or post-state is ambiguous.
5. Separate external-process execution from semantic import, lowering or in-process execution. The latter requires a versioned adapter, source-map/diagnostic bridge, sandbox and conformance evidence.
6. Use Rust formatting, workspace tests and linting as separate signals; run Clippy on PR-relevant code, not only on a scheduled/manual run. Add negative tests for stale evidence, expired plans, missing devices, malformed identifiers and partial failure.
7. Preserve provenance for package metadata, driver sources, signatures, licenses and scan results.

## Existing verification and first improvements

- Recursive tree snapshot: **1,467 entries**; **111** workflow definitions.
- The inspected CI workflow runs Rust formatting/tests and a native desktop build; Clippy is currently scheduled/manual. Add a targeted PR lint lane if it can be made stable and bounded.
- Audit action pins, CI token permissions and duplication between security, language and ecosystem workflows before adding more pipelines.

## GitHub protection gap observed

The active API-visible main ruleset contains only a branch-deletion prohibition. It does not itself declare PR requirements, required checks or a non-fast-forward prohibition. Classic branch protection could not be read by the connected integration (HTTP 403), so separate protection remains unverified.

**Required settings follow-up:** require PR-based changes, non-fast-forward/force-push prevention and the real native/security conformance checks on `main`.
