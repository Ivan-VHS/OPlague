# OPlague — Steward Evidence-First Device Lifecycle

**Signature feature:** a single, evidence-led path from Windows device inventory and driver-package inspection to an exact, reviewable lifecycle plan and—only where a qualified backend exists—a verified change receipt.

## The recognizable workflow

**Discover → Inspect → Normalize Evidence → Match Exact Device → Plan → Authorize → Execute through a narrow broker → Verify / Recover.**

The defining product is not a driver catalogue. It is a trustworthy chain that explains what device/package was inspected, why a match is proposed, what the operator approved and what the host actually did.

## The product's defining modules

- **Device Graph:** normalized device identities and relations.
- **Package Lens:** bounded INF/ZIP/UDRV parsing, hashes and signature evidence.
- **Match Desk:** exact hardware-ID comparisons with visible reasons.
- **Driver Plan:** typed, reviewable intended operations and preconditions.
- **Privilege Broker:** narrow allow-listed host changes, only when implemented and qualified.
- **Recovery Point / Change Receipt:** pre-change evidence, ordered results and post-change verification.
- **Workbench:** CLI and desktop views over shared services.

## Canonical implementation authority

- [System architecture](ARCHITECTURE.md) — lifecycle, implemented/planned boundaries and domain ownership.
- [Internal frontend migration](docs/INTERNAL_FRONTEND_MIGRATION_V1.md) — Reaper view semantics and Pytyliki native-host ownership.
- `.vhs/frontend-migration.v1.json` — audited frontend inventory.

This file is a product identity card, not a second driver lifecycle specification.

## Safety boundary

Read-only inventory and package inspection are the delivered baseline. Privileged staging/application, recovery and post-change verification remain gated until the backend, authorisation controls and independent tests exist. A valid signature or candidate match is not permission to execute a package or modify a device.

## Verification focus

Keep malformed/oversized package tests, exact-ID matching tests, inspection non-mutation tests and broker authorization/recovery tests separate. Never promote a planned lifecycle operation to implemented based on a UI control or manifest entry.
