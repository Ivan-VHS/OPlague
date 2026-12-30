# OPlague: Device and Driver Management Workbench

> **Product experience:** [IVHS Modern Product System 2027](docs/IVHS_MODERN_PRODUCT_SYSTEM_2027.md)

> **Design system:** [Shared IVHS design system](design-system/README.md) · [Color](design-system/IVHS_COLOR_SYSTEM_V1.md) · [Typography](design-system/TYPOGRAPHY_SYSTEM_V1.md)


> **Experience system:** [IVHS Design System 2027](https://github.com/Ivan-VHS/Reaper/blob/chore/ivhs-experience-system-2026-12/docs/IVHS_DESIGN_SYSTEM_2027.md) · [Local product profile](docs/IVHS_EXPERIENCE_PROFILE.md)

> Portfolio map: [Ivan-VHS project portfolio](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_PORTFOLIO_INDEX.md).

> **Shared experience system:** [IVHS Modern Editorial 2027](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVHS_MODERN_EDITORIAL_2027.md).
<p align="center"><img src="assets/ivan-vhs-brand.svg" alt="Ivan-VHS engineering portfolio — OPlague" width="100%"></p>

**English** · [Українська](README.uk.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)

## What it does

- Collects present Windows Plug and Play device records through a fixed, read-only query.
- Inspects INF metadata and ZIP package structure with bounded file, path, entry and decompression limits.
- Validates UDRV manifests, payload inventories, declared sizes and hashes without executing package payloads.
- Produces ordered inspection reports and reproducible summary fingerprints.
- Compares normalized device profiles and creates candidate compatibility links only from exact hardware-ID matches.
- Offers an opt-in native metric cross-check through the Pytyliki ABI.

## Safety model

Inspection is non-mutating by default. Candidate compatibility is evidence for review, not a driver recommendation or certification. PnP and Driver Store changes are separate transactions that require explicit approval and an auditable record. A package present on disk is not automatically trusted or installed.

![OPLAGUE — visual concept board](docs/uiux/concept-board.svg)

> **Visual concept:** [Open board](docs/uiux/concept-board.svg) · [Refresh specification](docs/uiux/CONCEPT_REFRESH_2026.md) — concept reference, not a live build screenshot.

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
