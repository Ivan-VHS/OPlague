<!-- OPlague README · English · top-tier repository identity v1 -->
<!-- OPlague / editorial README identity 2027 -->
<div align="center">
<img src="docs/brand/readme-cover-2027.svg" alt="OPlague editorial identity cover" width="100%" />
<h1>OPlague — Windows Device &amp; Driver Management Workbench</h1>
<p><strong>Inspect package evidence. Review compatibility. Apply only deliberate, audited changes.</strong></p>
<p><a href="README.md">English</a> · <a href="README.uk.md">Українська</a> · <a href="README.ru.md">Русский</a> · <a href="README.zh-CN.md">简体中文</a></p>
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

## Visual identity and evidence

The cover is an editorial brand asset, not a product screenshot. Existing vector previews are treated as design or workflow illustrations, not captured runtime evidence. A genuine OPlague screen must come from a named Windows build and carry its commit, build configuration and capture context.

---

> 先审证据，再动设备。
