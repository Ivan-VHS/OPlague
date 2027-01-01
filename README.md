# OPlague — Windows Device & Driver Management Workbench

> A Windows-first workbench for inspecting device, driver and package evidence, with explicitly approved and audited management actions.

**English** · [Українська](README.uk.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)

## What it does

- **Device inventory:** collect Windows Plug-and-Play identity, status, and manufacturer metadata.
- **Driver-package inspection:** parse INF, ZIP, and UDRV inputs with limits on paths, entries, sizes, and decompression.
- **Integrity evidence:** validate manifests, file inventories, declared sizes, hashes, and selected Authenticode metadata.
- **Compatibility review:** compare normalized hardware IDs and create candidate relations for manual review.
- **Local evidence:** preserve ordered inspection results and summary fingerprints in local records.
- **Controlled management:** support selected PnP device actions and signed INF workflows through the Windows management path.

## Safety model

Inspection does not execute package payloads, load inspected DLLs, or change device state. A matching hardware ID is evidence for review, not a complete compatibility certification. A hash identifies bytes; it is not a publisher signature, and a valid signature does not prove that a driver is safe.

## Quick start

The Python desktop workbench is started from the repository root:

~~~powershell
py -3 oplague_app.py
~~~

The primary desktop experience targets Windows. The Python inspection and analysis tools are designed to keep their data handling bounded and local.

## Native workspace

The repository also contains a Rust workspace for the desktop application and native device-management components. With Rust 1.85 or newer:

~~~bash
cargo build --workspace
cargo test --workspace
~~~

## Documentation

- [Project contract](docs/UNIFIED_PROJECT_CONTRACT.md)
- [Device compatibility graph](docs/DEVICE_COMPATIBILITY_GRAPH.md)
- [UDRV format](docs/UDRV_FORMAT_V1.md)
- [Security guard](docs/RED_SPARROW_GUARD.md)

## Contributing and license

See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md) and [LICENSE](LICENSE).
