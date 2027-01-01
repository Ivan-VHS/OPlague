# OPlague — Application Modularization v1

**Product boundary:** Windows Device & Driver Management Workbench  
**Portfolio task:** `2027-01-01-application-modularization`  
**Status:** canonical target map created; source migration is not yet claimed complete.

## User-facing product

Keep the complete OPlague experience intact. The user reaches a cohesive product through its canonical entry points: apps/desktop/Cargo.toml desktop host. Internal modules are implementation boundaries, not separately installed applications or fragmented user workflows.

## Canonical module ownership

| Module | Responsibility | Owns | Contract |
|---|---|---|---|
| `device-inventory` | Collect and normalize Plug-and-Play device identity, status and manufacturer metadata without mutating devices. | hardware IDs, device status, manufacturer metadata | inventory evidence contract |
| `package-inspection` | Parse INF, ZIP and UDRV packages within explicit path, entry-count, size and decompression bounds. | package manifests, file inventories, hashes | package inspection contract |
| `compatibility-analysis` | Compare normalized device identifiers and present bounded compatibility candidates for human review. | normalized identifiers, candidate relations | compatibility graph contract |
| `evidence-ledger` | Own ordered inspection records, provenance, hashes and review receipts without conflating integrity with publisher trust. | inspection history, trust evidence, receipt | evidence ledger contract |
| `guarded-management` | Route authorized PnP and signed-INF operations through the explicit Windows host boundary. | authorization decision, management result | management adapter contract |
| `desktop-shell` | Expose inventory, inspection, review and guarded management in one Windows workbench UI. | navigation, session, command routing | desktop application API |

Implementation roots currently identified: `apps/desktop/`, `src/`, `config/`, `tests/`. The manifest `config/application-modules.v1.json` is the machine-readable module ownership map.

## Canonical data and compatibility

- APIs, ABI, schemas and stable identifiers stay canonical under their current owners.
- Domain data, project/workspace state, preferences and project history stay in the canonical stores described in the manifest: Versioned device inventory, package, compatibility and management contracts remain canonical under OPlague ownership. Device identity, package metadata, hashes, signatures, compatibility candidates and ordered evidence remain owned by the evidence/domain modules. Desktop preferences, review thresholds and safety defaults use one persisted workbench settings store. Device snapshots, package inspections, compatibility reviews and management receipts retain project and audit history. Publisher, package hash, OS build, driver ABI, profile and inspection-tool versions remain provenance fields.
- Old entry points are not renamed or deleted during the initial inventory. Exact legacy aliases will be added only after locating real callers and entry paths; none are guessed in this first map.
- Once identified, each old entry point becomes a thin facade to its canonical module. It must not own duplicate state or repeat implementation logic.

## Migration order

1. Inventory actual files, callers, settings stores, serialized formats, generated outputs and entry points.
2. Consolidate one responsibility at a time behind the module's canonical API.
3. Add compatibility facades and migrate internal callers in controlled batches.
4. Verify parity for normal, boundary, failure, persistence, restart and recovery behavior.
5. Remove superseded code and aliases only after every cleanup gate is evidenced.

## Cleanup is deliberately gated

Do not delete legacy implementation, user data, project files, settings or history in this phase. Old implementation code is removed only after no live callers remain, supported consumers have migrated, parity tests pass, rollback is proven, and build/CI/package/docs no longer reference it. Preserve Git provenance and record every retirement with successor module and verification evidence.

The portfolio-wide rules are maintained in [Reaper's modularization standard](https://github.com/Ivan-VHS/Reaper/blob/main/docs/APPLICATION_MODULARIZATION_PORTFOLIO_STANDARD_V1.md). The canonical manifest shape is defined by [application-modules.v1.schema.json](https://github.com/Ivan-VHS/Reaper/blob/main/schemas/application-modules.v1.schema.json).

## Existing local task-path compatibility

This repository's current local portfolio workflow still consumes `config/.portfolio/task.json`. It is retained as a temporary compatibility mirror of the canonical root `.portfolio/task.json`; its pre-migration content is archived under `config/.portfolio/history/`. Remove this path only after the workflow and all callers migrate and CI verifies the root path exclusively.
