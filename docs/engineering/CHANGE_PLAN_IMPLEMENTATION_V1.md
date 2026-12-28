# Repository change-plan implementation — wave 1

**Date:** 2026-12-28  
**Branch:** `maintenance/plan-wave-1-20261228`  
**Scope:** Safe device/package inspection and guarded Windows management.

## Ownership boundaries

OPlague owns Windows device inventory, bounded driver-package inspection, signature/hash/device-ID evidence and the explicitly authorized device-management transaction. Reaper remains the separate language/toolchain owner. DAK may consume exported evidence but does not inherit OPlague's Windows device-management authority.

## Wave 1 acceptance

- [ ] Enforce file-count, depth, decompression and byte limits before parsing imported packages.
- [ ] Reject path traversal, unsafe links, malformed metadata and parser-limit violations.
- [ ] Never execute imported driver payloads during inspection.
- [ ] Separate cryptographic facts, missing evidence and candidate hardware matches from compatibility conclusions.
- [ ] Expire plans and compare the live baseline/target again immediately before apply.
- [ ] Require elevation, typed confirmation, a constrained action allowlist and mandatory post-apply state re-query.
- [ ] Keep saved-package inspection distinct from Windows-only live Plug-and-Play management.

## Existing verification entry point

```sh
make check
```

## Safety rule

A matching hardware ID is candidate evidence, not a compatibility guarantee. An interrupted or denied operation must never be reported as successful.
