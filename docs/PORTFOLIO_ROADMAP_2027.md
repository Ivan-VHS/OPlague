# OPlague — Portfolio Roadmap 2027

**Task:** 2027-01-01-portfolio-roadmap-auto-realization
**Role:** Windows device inventory, driver-package evidence and guarded management workbench.

## Baseline
OPlague separates read-only inventory and bounded INF/ZIP/UDRV inspection from selected Windows management actions. Hashes and hardware-ID matches are evidence, not proof of publisher identity or compatibility certification. Reaper owns application policy; Rust/Slint owns the Windows host boundary.

## Stages
1. **P0 — Evidence inventory.** Map inventory collectors, package parsers, schemas, compatibility graph, local evidence store and UI. Gate: each evidence field has a source, validation rule and stable error path.
2. **P1 — Package hardening.** Enforce archive entry, expanded-size, nesting, path and parser budgets. Gate: traversal, decompression-bomb, malformed-INF and corrupt-manifest tests pass.
3. **P2 — Compatibility graph.** Separate device IDs, package claims, OS/architecture constraints, signatures and provenance. Gate: candidate matches remain non-authoritative; conflicts fail closed.
4. **P3 — Reaper policy bridge.** Version request/decision/receipt records. Gate: stale decision rejection, consent and immutable action receipt tests.
5. **P4 — Management safety.** Separate preview from execution, require explicit per-operation confirmation and test rollback/partial failure. Gate: no state change in read-only mode.
6. **P5 — Release.** Build/test the Rust workspace and verify package metadata. Gate: clean tests and reproducible artifact review.

## First slice
Inventory evidence producers; add archive-bound and ambiguous-match negative fixtures; define policy-to-host decision records; add a read-only-by-default regression gate.

## Cross-repository boundaries
Reaper owns deterministic policy. Pytyliki owns bounded read-only hardware discovery. DAK owns OS service/capability boundaries. SAM owns revision-bound review and delivery receipts.

## Completion
A hardware-ID match, hash or recommendation never authorizes driver installation. State-changing Windows actions remain explicitly authorized and auditable.