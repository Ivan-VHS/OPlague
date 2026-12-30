# Project Atlas — OPlague

> A source-linked map of device inventory, topology, driver-package inspection and compatibility analysis.

**Mission.** Read-only hardware inventory and driver-package analysis with source-attributed inspection evidence. The product separates observation and compatibility analysis from any privileged system-changing operation.

## Start here

[README](README.md) · [Architecture](ARCHITECTURE.md) · [Getting Started](GETTING_STARTED.md) · [Control Center](control-center/index.html) · [Component catalogue](control-center/catalog.json) · [CI](https://github.com/Ivan-VHS/OPlague/actions)

## Inspection and decision path

This flow is intentionally read-only through inspection and planning. The existence of a change planner or a privileged-operation contract does not mean that arbitrary driver installation, kernel mutation or device configuration is enabled.

```mermaid
flowchart LR
    N0["Workbench / CLI"]
    N1["Device inventory"]
    N2["Topology graph"]
    N3["UDRV package contract"]
    N4["Package inspection"]
    N5["Compatibility analysis"]
    N6["Change planning"]
    N7["Evidence and verification"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
    N4 --> N5
    N5 --> N6
    N6 --> N7
```

| Stage | Source | Responsibility |
|---|---|---|
| Workbench / CLI | [`apps/desktop/src/main.rs`](apps/desktop/src/main.rs) | Operator surface for inventory and inspection workflows. |
| Device inventory | [`src/inventory/mod.rs`](src/inventory/mod.rs) | Collect and normalize device facts with source provenance. |
| Topology graph | [`src/inventory`](src/inventory) | Connect devices, parent-child relationships and resource views. |
| UDRV package contract | [`src/udrv.rs`](src/udrv.rs) | Typed package metadata, versioning and validation boundary. |
| Package inspection | [`tools/udrv_inspector.py`](tools/udrv_inspector.py) | Inspect package layout and integrity without installing it. |
| Compatibility analysis | [`tools/driver_compatibility.py`](tools/driver_compatibility.py) | Compare device identifiers, package metadata and target platform. |
| Change planning | [`src`](src) | Prepare a typed, reviewable plan before any privileged action. |
| Evidence and verification | [`tests`](tests) | Keep parser fixtures, negative cases and inspection evidence reproducible. |

## System boundaries

- **Facts before inference:** preserve the source and collection time for every device property; unknown values remain unknown.
- **Topology is evidence:** parent/child and resource relationships must be traceable to collected facts, not guessed from display names.
- **Package inspection is not installation:** parsing, signature inspection and compatibility matching do not change the host.
- **Compatibility is graded:** separate exact identifier matches, heuristics, unsupported cases and verified compatibility.
- **Privileged operations stay narrow:** any future mutation must use an allow-listed typed request, explicit approval, authorization checks and an auditable result. No arbitrary shell execution.
- **Fail closed:** malformed manifests, invalid paths, missing provenance and unknown signatures must not be treated as safe.

## Component constellation

The [Control Center catalogue](control-center/catalog.json) is the authoritative inventory for the Rust/Slint Workbench, CLI, inventory core, topology graph, UDRV contract, package inspector, compatibility tools, change planning, security boundary, build and quality layers. Its maturity labels remain authoritative.

## Verification route

- [Control Center catalogue validator](control-center/validate.py)
- [Repository completeness verifier](tools/verify_repository_completeness.py)
- [Rust workspace and crate tests](Cargo.toml) and [test fixtures](tests)
- [CI and recorded check results](https://github.com/Ivan-VHS/OPlague/actions)

The dashboard is a navigation map, not a live hardware scan. Device state and package evidence must be collected by the real inspection tools and bound to a specific host snapshot.

---
*Atlas schema: v1 · Repository: `Ivan-VHS/OPlague` · Updated: 2026-12-27*
