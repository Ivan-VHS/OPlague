# OPlague — read-only hardware inventory and driver package analysis

OPlague is a read-only workbench for inspecting local hardware and analyzing selected driver-package files. It collects Windows Plug-and-Play metadata, parses bounded INF/ZIP/UDRV inputs, compares exact hardware identifiers and produces evidence-oriented reports without installing or loading drivers.

[![CI](https://github.com/Ivan-VHS/OPlague/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/OPlague/actions/workflows/ci.yml)
[![Desktop Build](https://github.com/Ivan-VHS/OPlague/actions/workflows/desktop-build.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/OPlague/actions/workflows/desktop-build.yml)
[![CodeQL](https://github.com/Ivan-VHS/OPlague/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/OPlague/actions/workflows/codeql.yml)

## Primary use cases

- Inspect local Plug-and-Play device identity, status and manufacturer metadata on Windows.
- Review selected driver-package metadata and archive structure without extracting or executing payloads.
- Compare normalized hardware IDs to produce candidates for manual review.
- Preserve ordered, source-attributed inspection evidence and local snapshots.
- Run bounded, read-only OPL inspection programs and export structured reports.

## Capabilities and boundaries

| Component | Scope | What it does not establish |
|---|---|---|
| Device inventory | Windows PnP identifiers, status and manufacturer | Driver health certification |
| INF and ZIP inspection | Bounded metadata, paths, sizes, hashes and archive-risk indicators | Malware verdict or package safety guarantee |
| Authenticode inspection | Signature, signer and timestamp metadata for selected files | Proof that a signed driver is safe |
| Hardware-ID matching | Exact normalized identifiers and candidate relationships | Full device compatibility |
| UDRV v1 | Versioned manifest and file-integrity metadata | Driver installation or loading |
| OPL v1 | Typed, bounded, workspace-confined inspection plans for supported file formats | Arbitrary host-code execution |
| Evidence Case v1 | Local JSON evidence records and append-only hash chain | Digital signature or non-repudiation |
| Rust desktop workspace | Slint-based inventory front end | The Python workbench's complete inspection feature set |

Live Windows Plug-and-Play collection is Windows-specific. Offline package and saved-report workflows are designed for cross-platform analysis. OPlague does not install, remove, enable, disable or modify drivers; flash firmware; execute package payloads; load inspected DLLs; or certify hardware compatibility. A hash identifies file bytes; it is not a publisher signature.

## Architecture

```text
Selected device / package / saved report
                 │
                 ▼
       bounded read-only adapters
                 │
        ┌────────┴────────┐
        ▼                 ▼
 device identity     package metadata
        │                 │
        └────────┬────────┘
                 ▼
       candidate and evidence model
                 │
                 ▼
         local report / JSON
```

The Python workbench is implemented in the repository's Tkinter application entry point. The Rust workspace contains `oplague-core`, `oplague-hardware` and the Slint desktop target; these are distinct UI and adapter surfaces.

## Requirements

- Python 3.10 or newer for the Python workbench and inspection tools.
- Rust 1.85 or newer for the Cargo workspace (edition 2024).
- Cargo and Git.
- Windows for live PnP collection from the Python workbench.

## Run the Python workbench

From the repository root:

```sh
python oplague_app.py
```

Inspect a selected UDRV package and print JSON:

```sh
python tools/udrv_inspector.py path/to/package.udrv --json
```

Run an OPL inspection example:

```sh
python -m oplague.lang check examples/config-audit.opl
python -m oplague.lang run examples/config-audit.opl
```

Run the Python test suite:

```sh
python -m unittest discover -s tests -v
```

## Desktop screenshot generation

The Windows capture workflow builds the Slint desktop target with `cargo build -p oplague-desktop`, launches the compiled application and writes `assets/screenshots/oplague-workbench.png`. The image is added to the documentation only after a successful build and visible-window capture.

## Build the Rust workspace

```sh
cargo build --workspace
cargo test --workspace
cargo run -p oplague-desktop
```

The workspace is configured with Rust edition 2024, Rust 1.85 and a policy that forbids unsafe Rust in workspace crates. The Slint desktop application is under `apps/desktop`.

## Evidence and configuration

Inspection is deliberately bounded. Package-size, archive-entry, expanded-size, compression-ratio and INF-size limits are defined by the inspection implementation. Treat imported files as untrusted input and review the report's source, warnings and unknown fields before drawing conclusions.

The rollback-evidence tool accepts an explicit snapshot and package path:

```sh
python -m tools.rollback_evidence --snapshot path/to/before-change.snapshot.json --package archive/previous-driver.udrv
```

The generated result is evidence for review; it does not perform a rollback or change driver state.

## Documentation

- [Feature matrix](docs/FEATURES.md)
- [Architecture and inspection pipeline](docs/ARCHITECTURE.md)
- [UDRV v1 format](docs/UDRV_FORMAT_V1.md)
- [OPL language](docs/OPL_LANGUAGE_V1.md)
- [Evidence Case v1](docs/OPLAGUE_EVIDENCE_CASE_V1.md)
- [Security policy](SECURITY.md)

## Contributing and license

Read [CONTRIBUTING.md](CONTRIBUTING.md) before changing parsers, schemas, matching or evidence semantics. OPlague is distributed under [Apache-2.0](LICENSE).


## Native C11 + Swift archive preflight

[`native/`](native/README.md) contains a bounded C11 archive-entry policy and a Swift 6 typed facade. It rejects traversal, absolute and drive-qualified paths, forbidden path bytes, and entry/aggregate size overruns. It is metadata preflight only: it does not extract archives or install/load drivers. Run `swift test --package-path native`.
