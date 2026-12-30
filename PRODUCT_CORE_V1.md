# OPlague — Evidence-First Device and Driver Lifecycle

**Document type:** Product Core contract v1  
**Status:** Architecture target and consolidation guide. Inspection capabilities and change-execution capabilities must retain separate maturity labels.

## Signature feature

OPlague converts Windows device and driver-package inputs into reviewable evidence, then provides a controlled path from an exact evidence-backed plan to a verified device change. Its defining feature is an **evidence-first device and driver lifecycle workbench**.

## Canonical product flow

1. Inventory the selected Plug-and-Play device and preserve its exact hardware and instance identity.
2. Inspect INF, ZIP and UDRV inputs within explicit path, size, entry and decompression bounds.
3. Normalize metadata, hashes, signature facts and device identifiers into one evidence record.
4. Compare exact hardware identifiers and produce compatibility candidates for human review.
5. If a qualified mutation backend exists, create a typed change plan with exact target, preconditions, authorization, recovery and verification steps.
6. Revalidate and obtain explicit operator approval before host changes.
7. Verify the resulting device/package state and retain the evidence and recovery outcome.

## One product core

- **Inventory and package core:** owns parsing, limits, normalization, identity matching and evidence fingerprints.
- **Lifecycle policy:** owns plan validation, exact-target checks, approval gates and recovery requirements.
- **Host broker/adapters:** own platform-specific execution and privilege boundaries. A UI must never call privileged operating-system commands directly.
- **Python/Tk and compiled Slint surfaces:** are product frontends over shared application services, not independent copies of device and package rules.
- **Pytyliki integration:** is an optional, versioned metrics cross-check; its absence must not invalidate primary OPlague evidence.

## Integration rules

- Keep inspection non-mutating and distinguish it visibly from change execution.
- Never infer trust from package presence or a filename; retain signature, hash and provenance evidence.
- Bind every mutation plan to one exact device/package identity and revalidate immediately before execution.
- Require explicit elevation, operator confirmation, recovery preparation and post-change verification.
- Until a qualified driver/device mutation backend is shipped and tested, expose planning and evidence—not a false claim of completed lifecycle execution.
- Reuse the existing inventory, package parser, evidence and plan contracts; do not build parallel device registries.

## Acceptance gates

- Malformed or oversized packages are rejected within documented resource bounds.
- Exact hardware-ID matching is tested against near-match and ambiguous fixtures.
- Read-only inventory and package inspection do not modify host state.
- Every supported change has a typed plan, explicit authorization and a recorded post-operation result.
- Unsupported or unavailable host operations fail closed with a clear reason.

## Product boundary

OPlague is a device/driver evidence and lifecycle workbench. It is not a universal firmware flasher, arbitrary registry editor, raw-device IOCTL console or automatic driver recommender. Candidate compatibility is evidence for review, not certification.
