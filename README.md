<!-- OPlague README · English · top-tier repository identity v1 -->
<div align="center">
<img src="config/assets/screenshots/oplague-workbench.png" alt="OPlague desktop workbench screenshot" width="100%" />
<img src="docs/uiux/oplague-prism-field-preview.svg" alt="OPlague device and package evidence visual" width="49%" />
<img src="config/assets/ui/oplague-prism-route.svg" alt="OPlague inspection route visual" width="49%" />

# OPlague — Windows Device & Driver Management Workbench

**Inspect package evidence. Review compatibility. Apply only deliberate, audited changes.**

[English](README.md) · [Українська](README.uk.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)

<img src="https://img.shields.io/badge/Platform-Windows-171717?style=for-the-badge" alt="Windows target" />
<img src="https://img.shields.io/badge/Desktop-Rust%20%2B%20Slint-d4af37?style=for-the-badge" alt="Rust and Slint desktop" />
<img src="https://img.shields.io/badge/Packages-INF%20%7C%20ZIP%20%7C%20UDRV-171717?style=for-the-badge" alt="INF ZIP and UDRV packages" />
</div>

## Overview

OPlague is a Windows-first workbench for device inventory, driver-package inspection, compatibility review and carefully guarded management actions. It keeps read-only evidence collection separate from operations that can change device state.

## Core capabilities

- Collect Plug-and-Play device identity, status and manufacturer metadata.
- Inspect INF, ZIP and UDRV packages with path, entry-count, size and decompression limits.
- Validate manifests, file inventories, declared sizes, hashes and selected Authenticode metadata.
- Compare normalized hardware IDs and present candidate compatibility relations for human review.
- Keep ordered local evidence records and summary fingerprints.
- Perform selected PnP actions and signed-INF workflows only through the Windows management path.

## Inspection and authorization flow

```text
Inventory → parse within limits → validate integrity evidence → compare hardware identifiers → human review → explicitly authorize any management action.
```

## Quick start

Windows is the primary target. The desktop workbench uses the Rust/Slint application; a Rust toolchain is required for workspace builds.

Launch the desktop workbench:

```powershell
cargo run --manifest-path apps/desktop/Cargo.toml
```

## Safety and trust boundaries

Inspection does not execute package payloads, load inspected DLLs or change device state. A matching hardware ID is a review signal, not a compatibility certification. A hash identifies bytes; it is not proof of publisher identity. Management actions must remain explicit and authorized.

## Architecture ownership

Reaper owns application policy, workflow decisions and validation. Rust/Slint provides the native Windows desktop host and its authorized device-management boundary.

## Documentation

- [Device compatibility graph](docs/DEVICE_COMPATIBILITY_GRAPH.md)
- [UDRV package format](docs/UDRV_FORMAT_V1.md)
- [Red Sparrow safety guard](docs/RED_SPARROW_GUARD.md)
- [Unified project contract](docs/UNIFIED_PROJECT_CONTRACT.md)
- [Security policy](docs/SECURITY.md)
- [Contributing](docs/CONTRIBUTING.md)
- [License](LICENSE)

## Build and verify

```bash
cargo build --workspace
cargo test --workspace
```

## Contributing and license

Contributions should follow [CONTRIBUTING.md](docs/CONTRIBUTING.md). Report vulnerabilities using [SECURITY.md](docs/SECURITY.md). Licensing terms are in [LICENSE](LICENSE).

---

<sub>Maintained by [Ivan-VHS](https://github.com/Ivan-VHS). Device changes remain explicit, authorized and separate from read-only inspection.</sub>
