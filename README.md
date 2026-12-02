# OPlague

OPlague is a local workbench for Windows device inventory, read-only driver-package inspection and evidence-based compatibility review for support engineers, hardware reviewers and QA teams.

**A local desktop workbench for device and driver inspection, compatibility evidence, package analysis and gaming-performance diagnostics.**

<p align="center">
  <img src="assets/readme/dashboard.svg" alt="OPlague device inspection and evidence workflow" width="100%">
</p>

<p align="center">
  <a href="assets/screenshots/oplague-workbench.png">
    <img src="assets/screenshots/oplague-workbench.png" alt="OPlague Windows workbench" width="100%">
  </a>
</p>

  [![Windows build](https://img.shields.io/github/actions/workflow/status/Ivan-VHS/OPlague/desktop-build.yml?branch=main&label=Windows%20build)](https://github.com/Ivan-VHS/OPlague/actions/workflows/desktop-build.yml)
  [![Docs checks](https://img.shields.io/github/actions/workflow/status/Ivan-VHS/OPlague/docs.yml?branch=main&label=Docs%20checks)](https://github.com/Ivan-VHS/OPlague/actions/workflows/docs.yml)
  [![Apache-2.0](https://img.shields.io/github/license/Ivan-VHS/OPlague)](LICENSE)

[English](README.md) · [Українська](README.uk.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)

**Default boundary:** inspection is read-only. Device discovery and user-selected file analysis do not install, enable, unload or modify drivers. Compatibility candidates and telemetry are evidence for review, not certification.

## Inspection and evidence flow

```mermaid
flowchart TD
  PNP["Windows Plug-and-Play inventory"] --> ID["Normalized device and hardware IDs"]
  FILE["User-selected package or executable"] --> PARSE["Bounded INF / ZIP / PE inspection"]
  PARSE --> AUTH["Hash and Authenticode evidence"]
  ID --> MATCH["Compatibility evidence review"]
  AUTH --> MATCH
  MATCH --> REPORT["Structured local report"]
  TELE["Gaming telemetry"] --> FRAME["Frametime analysis"]
  FRAME --> PROFILE["Reversible per-user performance session"]
```

The diagram shows separate evidence and telemetry paths. It does not imply automatic driver installation, package execution or hardware certification.

## Capabilities

| Work area | What it provides |
|---|---|
| Device inventory | Windows Plug-and-Play inventory and normalized hardware identifiers |
| Package review | Bounded INF/ZIP inspection and UDRV package validation |
| Binary evidence | PE inspection, Authenticode metadata, hashes and SPDX inventory |
| Compatibility | Device/package evidence and structured reports |
| Gaming diagnostics | Local telemetry, frametime analysis and reversible per-user performance sessions |

## Quick Start

Launch the desktop workbench:

~~~sh
python oplague_app.py
~~~

Run checks and tests:

~~~sh
python -m compileall -q oplague_app.py oplage_app.py tests
python tools/validate_visual_canon.py ui_theme.py
python -m unittest discover -s tests -v
~~~

Inspect local files:

~~~sh
python tools/pe_inspector.py driver.sys --output driver-pe-report.json
python tools/sbom_inventory.py ./staging --output staging.spdx.json
python tools/udrv_inspector.py path/to/package.udrv --json
~~~

## What it does

| Area | Implemented behavior | Boundary |
|---|---|---|
| Device inventory | Reads Windows PnP identity, status, manufacturer and PNPDeviceID | Windows-only, read-only |
| INF inspection | Reads metadata, hardware-ID declarations and target architecture | Does not run INF directives |
| ZIP inspection | Checks paths, sizes, compression ratios, hashes and INF metadata | Does not extract or execute payloads |
| PE/COFF inspection | Reads machine type, headers, sections, entry point and certificate-table location | Header analysis only; no image loading or signature verdict |
| SPDX inventory | Creates deterministic SPDX 2.3 file/hash reports | No inferred dependency graph or license conclusion |
| Compatibility graph | Forms candidates from exact normalized hardware IDs | Manual review remains necessary |
| Metric Lab | Compares supplied normalized profiles | Advisory, not a device verdict |
| UDRV v1 | Validates manifest, sizes and SHA-256 evidence | Integrity check, not publisher authentication |
| Gaming lab | Reversible Windows power-plan sessions, snapshots and frametime/CSV analysis | No driver patching |

OPlague does **not** install, load, extract, remove or modify drivers. Hardware-ID matches and hashes are evidence inputs, not proof of compatibility, safety, publisher identity or ownership.

## Why OPlague

- Separates live device observations from operator-selected files and test fixtures.
- Inspects package metadata within explicit input and expansion bounds.
- Produces explainable candidate links and structured evidence, not automatic install decisions.
- Keeps inspection non-executing: payloads are not extracted or run.
- Provides a local gaming-performance workflow without claiming kernel, driver or firmware tuning.

## Screenshots

<picture><source media="(prefers-color-scheme: dark)" srcset="assets/readme/workflow-dark.svg"><img src="assets/readme/workflow.svg" alt="OPlague pipeline from Windows PnP and selected files through bounded inspection to a candidate evidence report" width="100%"></picture>

<p align="center"><a href="assets/screenshots/oplague-workbench.png"><img src="assets/screenshots/oplague-workbench.png" alt="Real capture of the OPlague Windows device and driver evidence workbench" width="100%"></a></p>
<sub>Real 1920×1080 Windows capture from the desktop packaging workflow. The flow graphic above is an architecture illustration.</sub>

## Architecture

~~~mermaid
flowchart LR
 A[Windows PnP or chosen file] --> B[Bounded metadata parser]
 B --> C[Normalized IDs and hashes]
 C --> D[Candidate comparison]
 D --> E[Evidence report]
 F[User metrics] --> D
~~~

| Path | Responsibility |
|---|---|
| oplague_app.py | Public desktop entry point |
| oplage_app.py | Desktop implementation, package inspection and PnP query |
| tools/ | CLI inspectors, report composition, metrics and UDRV utilities |
| tests/ | Unit/regression tests and local fixtures |
| docs/ and schemas/ | Architecture, safety boundaries and versioned contracts |
| assets/screenshots/ | Captured Windows desktop evidence |

## Input limits

| Input | Limit |
|---|---:|
| INF / ZIP package file | 512 MiB |
| ZIP entries | 10,000 |
| Total expanded ZIP content | 2 GiB |
| Individual INF content | 2 MiB |
| ZIP compression ratio | 200:1 |
| UDRV manifest | 4 MiB |
| UDRV entries | 10,000 |

The UDRV inspector hashes bounded chunks and does not unpack or execute payloads. Metric Lab uses operator-supplied normalized JSON; starter values are examples, not live measurements.

## Compatibility

| Platform | Capability |
|---|---|
| Windows | Desktop UI, live PnP inventory, package inspection and gaming sessions |
| Linux | Source launch and saved-data/package inspection; no live Windows PnP |
| macOS | Saved-data/package inspection only; system integration is not claimed |
| Python | 3.10+ |
| Windows packaging | PyInstaller; CI uses Python 3.12 |

~~~sh
python -m pip install --upgrade pyinstaller
python -m PyInstaller --noconfirm --clean --onefile --windowed --name OPlague oplague_app.py
~~~

## Safety and integration

- The workbench does not flash firmware or install drivers.
- Package inspection is bounded and does not execute inspected payloads.
- Compatibility candidates are evidence for human review, not an automatic certification result.
- [Reaper runtime integration](docs/REAPER_RUNTIME_INTEGRATION.md)
- [DuckOS and Mora integration](https://github.com/Ivan-VHS/DuckOS/blob/main/docs/GAMING_PERFORMANCE_INTEGRATION.md)
- [Shared ecosystem standards](https://github.com/Ivan-VHS/DuckOS/blob/main/docs/SHARED_STANDARDS.md)
- [Project Evolution Ladder](docs/PROJECT_LADDER.md) · [Machine-readable rung](.github/project-ladder.v1.json)

Source, schemas and tests define current behavior. No automatic driver install, firmware update or hardware compatibility certification is claimed.

[Documentation index](docs/README.md) · [Contributing](CONTRIBUTING.md) · [Security policy](SECURITY.md) · [Apache-2.0](LICENSE)
