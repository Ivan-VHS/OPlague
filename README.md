<!-- OPlague README · en · project maintainer: Ivan-VHS -->
<div align="center">
<img src="assets/screenshots/oplague-workbench.png" alt="OPlague desktop workbench screenshot" width="100%" />
<img src="docs/uiux/oplague-prism-field-preview.svg" alt="OPlague device and package evidence visual" width="49%" />
<img src="assets/ui/oplague-prism-route.svg" alt="OPlague inspection route visual" width="49%" />

# OPlague — Windows Device & Driver Management Workbench

**Inspect package evidence. Review compatibility. Apply only deliberate, audited changes.**

[English](README.md) · [Українська](README.uk.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)

<img src="https://img.shields.io/badge/Platform-Windows-171717?style=for-the-badge" alt="Windows" />
<img src="https://img.shields.io/badge/Desktop-Python%20%2B%20Tk-f0c94a?style=for-the-badge" alt="Python and Tk" />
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
| Desktop workbench | Python / Tk |
| Native workspace | Rust |
| Primary target | Windows |
| Package formats | INF, ZIP and UDRV |
| Evidence | Manifests, hashes and selected signature metadata |

## Quick start

**Launch the Python workbench**

```powershell
py -3 oplague_app.py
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

## Maintainer

[ Ivan-VHS ](https://github.com/Ivan-VHS)

## Visual asset upscaling

This repository includes the optional [VHS Upscale Fabric workflow](upscaling/README.md) for bounded, offline image enlargement. Install its isolated dependency with `python -m pip install -r tools/requirements-upscale.txt`, then run `python tools/upscale_assets.py path/to/image.png --scale 2`. The repository profile and its schema are in `upscaling/`; original source assets are never overwritten.
