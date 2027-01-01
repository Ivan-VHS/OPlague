<!-- OPlague README · en · project maintainer: Ivan-VHS -->
<div align="center">
<img src="assets/screenshots/oplague-workbench.png" alt="OPlague desktop workbench screenshot" width="100%" />
<img src="docs/uiux/oplague-prism-field-preview.svg" alt="OPlague device and package evidence visual" width="49%" />
<img src="assets/ui/oplague-prism-route.svg" alt="OPlague inspection route visual" width="49%" />

# OPlague — Windows Device & Driver Management Workbench

**Inspect package evidence. Review compatibility. Apply only deliberate, audited changes.**

[English](README.md) · [Українська](README.uk.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)

<img src="https://img.shields.io/badge/Platform-Windows-171717?style=for-the-badge" alt="Windows" />
<img src="https://img.shields.io/badge/Desktop-Rust%20%2B%20Slint-f0c94a?style=for-the-badge" alt="Rust and Slint" />
<img src="https://img.shields.io/badge/Native-Rust-171717?style=for-the-badge" alt="Rust workspace" />
<img src="https://img.shields.io/badge/README-4_languages-f0c94a?style=for-the-badge" alt="Four languages" />
</div>

## About

OPlague is a Windows-first workbench for device inventory, driver-package inspection, compatibility review and carefully guarded management actions. The project separates read-only evidence collection from operations that can change device state.

## Core capabilities

- Collect Plug-and-Play device identity, status and manufacturer metadata.
- Inspect INF, ZIP and UDRV packages with path, entry-count, size and decompression limits.
- Validate manifests, file inventories, declared sizes, hashes and selected Authenticode metadata.
- Compare normalized hardware IDs and produce candidate compatibility relations for human review.
- Keep ordered local evidence records and summary fingerprints.
- Support selected PnP actions and signed-INF workflows through the Windows management path.

## Inspection path

`Inventory → parse within limits → validate integrity evidence → compare hardware identifiers → review → explicitly authorize any management action.`

## Technology

| Area | Details |
|---|---|
| Workflow and application policy | Reaper (.rpr) |\n| Native desktop host | Rust / Slint |
| Native workspace | Rust |
| Primary target | Windows |
| Package formats | INF, ZIP and UDRV |
| Evidence | Manifests, hashes and selected signature metadata |

## Quick start

**Launch the native desktop workbench**

```powershell
cargo run --manifest-path apps/desktop/Cargo.toml
```

**Build and test the Rust workspace**

```bash
cargo build --workspace
cargo test --workspace
```

## Safety model

Inspection does not execute package payloads, load inspected DLLs or change device state. A matching hardware ID is a review signal, not a compatibility certification. A hash identifies bytes; it is not a publisher signature. Management actions must remain explicit and authorized.

## Documentation

- [Device compatibility graph](docs/DEVICE_COMPATIBILITY_GRAPH.md)
- [UDRV package format](docs/UDRV_FORMAT_V1.md)
- [Red Sparrow safety guard](docs/RED_SPARROW_GUARD.md)
- [Unified project contract](docs/UNIFIED_PROJECT_CONTRACT.md)
- [Security policy](SECURITY.md)
- [Contributing](CONTRIBUTING.md)
- [License](LICENSE)


Device inspection remains read-only by default. Device mutations stay behind explicit, host-owned authorization and confirmation.

## Reaper-first architecture

Reaper (`.rpr`) is the canonical language for this repository's application logic, domain rules, workflow orchestration, validation, tests and developer tools. Native components are retained only for the documented platform, ABI, hardware, rendering, media or real-time boundaries. Python is not an accepted target dependency for shipped runtime or first-party tooling; remaining legacy paths are migration work and must be replaced behavior-first with parity evidence. See [Reaper-first architecture](docs/REAPER_FIRST_ARCHITECTURE_V1.md).

## Maintainer

[ Ivan-VHS ](https://github.com/Ivan-VHS)

<!-- REPO_LAYOUT_START -->
## Repository Structure

| Path | Description |
| :--- | :--- |
| `src/` | Source code, core runtime, modules, apps, and platform components (27 moved) |
| `tests/` | Tests, conformance suites, benchmarks, audits, and verification evidence (1 moved) |
| `docs/` | Documentation, translations, architecture specs, sites, and licenses (50 moved) |
| `scripts/` | Build manifests, automation scripts, packaging, deploy, and release tooling (19 moved) |
| `config/` | Configuration files, dotfiles, contracts, schemas, policies, assets, and layout map (`config/LAYOUT_MAP.json`) (69 moved) |
| `.github/` | GitHub Actions workflows and repository automation |

> Full path mapping from the previous layout is recorded in [`config/LAYOUT_MAP.json`](config/LAYOUT_MAP.json).
<!-- REPO_LAYOUT_END -->
