# OPlague — Windows Device & Driver Management Workbench

> Inspect Windows hardware, examine driver packages, compare device identifiers, and review controlled device-management actions with traceable evidence.

[English (US)](README.md) · [Українська](README.uk.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)
<p align="center"><img src="docs/uiux/hero.svg" alt="OPlague device and driver management workbench preview" width="100%"></p>
<p align="center"><sub>Visual concept preview — not a verified screenshot of the running Workbench.</sub></p>


OPlague is a hardware inventory and driver-lifecycle workbench for Windows. It combines bounded package inspection, device evidence, compatibility candidates, local reports, and a separately gated management path. Its central rule is simple: inspection is non-mutating; system changes require an exact target, explicit approval, and post-operation verification.

## What it does

- **Device inventory:** collect Windows Plug-and-Play identity, status, and manufacturer metadata.
- **Driver-package inspection:** parse INF, ZIP, and UDRV inputs with limits on paths, entries, sizes, and decompression.
- **Integrity evidence:** validate manifests, file inventories, declared sizes, hashes, and selected Authenticode metadata.
- **Compatibility review:** compare normalized hardware IDs and create candidate relations for manual review.
- **Local evidence:** preserve ordered inspection results and summary fingerprints in local records.
- **Controlled management:** support selected PnP device actions and signed INF workflows through the Windows management path.

## Safety model

Inspection does not execute package payloads, load inspected DLLs, or change device state. A matching hardware ID is evidence for review, not a complete compatibility certification. A hash identifies bytes; it is not a publisher signature, and a valid signature does not prove that a driver is safe.

Device or Driver Store changes are separate transactions. They require an exact device or package, a reviewed plan, typed confirmation, an already elevated Windows session, integrity checks, an audit record, and post-change verification. Package export is used before supported update/removal flows; rollback is limited to the verified single-device update case.

OPlague does not flash firmware, force-delete active drivers, perform arbitrary registry edits, or expose raw device IOCTLs as a general-purpose interface.

## Workbench and technology

- Python desktop workbench for inspection and local workflows.
- Rust workspace with Slint desktop components and hardware adapters.
- Python 3.10+ for the Python workbench and tooling.
- Rust 1.85+ and Cargo for the Rust workspace.
- Windows for live Plug-and-Play collection and device-management operations. Offline package and saved-report workflows are available on supported hosts.

## Verify the repository

Run the unified verification entry point from the repository root:

```sh
make check
```

This runs the Python checks and the Rust workspace formatting, tests, Clippy, and Slint desktop build. Windows packaging and smoke tests are maintained as a separate platform workflow.

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Device Workbench experience](docs/DEVICE_WORKBENCH_EXPERIENCE_V1.md)
- [Internal frontend migration](docs/INTERNAL_FRONTEND_MIGRATION_V1.md)
- [Security policy](SECURITY.md)
- [Releases](https://github.com/Ivan-VHS/OPlague/releases)
- [Contributing](CONTRIBUTING.md) · [License](LICENSE)

## Search terms

Windows device manager · driver package inspection · Plug and Play inventory · INF package validation · hardware ID matching · Driver Store workflow · Authenticode metadata · Rust Slint desktop · Windows driver lifecycle
