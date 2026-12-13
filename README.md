# OPlague

**Windows device inventory, driver analysis and controlled device/driver management.**

OPlague collects local device metadata, inspects driver packages and produces source-attributed evidence. It also provides a separate, explicitly approved Windows management path for PnP devices and the Driver Store.

[![CI](https://github.com/Ivan-VHS/OPlague/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/OPlague/actions/workflows/ci.yml)
[![Desktop build](https://github.com/Ivan-VHS/OPlague/actions/workflows/desktop-build.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/OPlague/actions/workflows/desktop-build.yml)
[![CodeQL](https://github.com/Ivan-VHS/OPlague/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/OPlague/actions/workflows/codeql.yml)

## Desktop application

[**Download OPlague Workbench — Windows x64**](https://github.com/Ivan-VHS/OPlague/releases)

The portable release contains the Windows desktop workbench packaged with its Python runtime. Version tags (v*) build and attach OPlague-windows-x64.zip. The Rust/Slint desktop remains separately buildable with `cargo run -p oplague-desktop`.



## Device and driver management

The desktop includes a dedicated management tab. It supports enabling, disabling or restarting one selected PnP device; staging a signed INF package; installing/updating a package for one evidence-matched device; and removing an unused, non-boot-critical OEM package.

Each change is previewed, revalidated and confirmed with a typed challenge. The user must launch OPlague in an elevated Windows session; the application does not elevate itself. Previous driver packages are exported before update/removal. Automatic rollback is limited to the verified single-device update case.

Read-only inventory and package inspection remain available as evidence workflows. The separate management path is Windows-only; firmware flashing, forced package removal, raw device IOCTLs and arbitrary registry edits are not supported.

## Primary workflows

- Inspect Windows Plug-and-Play device identity, status and manufacturer metadata.
- Parse bounded INF, ZIP and UDRV package inputs.
- Compare normalized hardware identifiers and produce candidates for manual review.
- Inspect selected Authenticode signature metadata.
- Preserve ordered inspection evidence in local JSON records.
- Check and run bounded OPL inspection plans for supported inputs.

## Capabilities and boundaries

| Component | Responsibility | Does not establish |
|---|---|---|
| Device inventory | Windows PnP metadata | Driver health certification |
| Device management | Enable, disable and restart one PnP instance | Explicit plan, confirmation and elevation |
| Driver Store management | Stage/install signed INF packages; remove unused OEM packages | Backup, audit, no force removal; Windows ranking still applies |
| Package inspection | Bounded paths, entries, sizes, hashes and metadata | Malware verdict or safety guarantee |
| Signature inspection | Signer, signature and timestamp metadata | That a signed driver is safe |
| Hardware-ID matching | Exact normalized identifiers and candidate relations | Complete hardware compatibility |
| UDRV v1 | Versioned manifest and file-integrity metadata | Driver installation or loading |
| OPL v1 | Typed, bounded, workspace-confined inspection plans | Arbitrary host-code execution |
| Evidence Case v1 | Local JSON records and append-only hash chain | Digital signature or non-repudiation |
| Rust desktop workspace | Slint-based inventory front end | Full parity with every Python inspection path |

Live Plug-and-Play collection is Windows-specific. Offline package and saved-report workflows can run on supported hosts. Imported files are untrusted input and remain subject to parser and resource limits.

Inspection remains non-mutating. Device and Driver Store changes require an exact target, an expiring plan, typed confirmation, an already elevated Windows session, package/signature checks, post-state verification and a local audit record. OPlague does not flash firmware, execute package payloads, load inspected DLLs, force-delete active drivers or certify device compatibility. A hash identifies bytes; it is not a publisher signature.

## Architecture

~~~text
device / driver package / saved report
                  |
                  v
        bounded inspection adapters
                  |
          +-------+-------+
          v               v
      device facts    package facts
          +-------+-------+
                  v
          candidate + evidence model
                  |
                  v
             local JSON report
                  |
                  v
       approved transaction plan
                  |
        PnPUtil + audit + verify
~~~

The Python workbench is launched from oplague_app.py. The Rust workspace contains oplague-core, oplague-hardware and oplague-desktop; it is a separate application and adapter surface.

## Requirements

- Python 3.10 or newer for the Python workbench and tools.
- Rust 1.85 or newer and Cargo for the Rust workspace.
- Windows for live Plug-and-Play collection.

## Run the Python workbench

~~~sh
python oplague_app.py
~~~

Inspect a UDRV package and emit JSON:

~~~sh
python tools/udrv_inspector.py path/to/package.udrv --json
~~~

Check and run the OPL example:

~~~sh
python -m oplague.lang check examples/config-audit.opl
python -m oplague.lang run examples/config-audit.opl
~~~

Run Python tests:

~~~sh
python -m unittest discover -s tests -v
~~~

## Build the Rust workspace

~~~sh
cargo build --workspace
cargo test --workspace
~~~

Run the Slint desktop target:

~~~sh
cargo run -p oplague-desktop
~~~

The workspace uses Rust edition 2024 and forbids unsafe Rust in workspace crates. The desktop target does not make Windows-only device collection portable.

## Evidence review

Review input provenance, parser warnings, unknown fields and resource-limit outcomes before acting on a report. A candidate match is not a compatibility decision. A hash chain provides integrity linkage, not a digital signature.

## Documentation and license

- [Documentation index](docs/README.md) — complete topic catalog and implementation boundaries.
- [Documentation control](docs/DOCUMENTATION_CONTROL.md)
- [Unified documentation standard](docs/UNIFIED_DOCUMENTATION_STANDARD.md) — evidence, maturity, safety and localization gates.
- [Compression and integrity standard](docs/DOCUMENTATION_COMPRESSION_STANDARD.md) — lossless documentation maintenance.
- [Architecture](docs/ARCHITECTURE.md)
- [Feature matrix](docs/FEATURES.md)
- [UDRV v1 format](docs/UDRV_FORMAT_V1.md)
- [OPL language](docs/OPL_LANGUAGE_V1.md)
- [Evidence Case v1](docs/OPLAGUE_EVIDENCE_CASE_V1.md)
- [Security policy](SECURITY.md)
- [Contributing](CONTRIBUTING.md)

OPlague is distributed under [Apache-2.0](LICENSE).

## Shared visual system

This repository follows the [IVHS Triad 22 color system](design-system/IVHS_COLOR_SYSTEM_V1.md). Validate the canonical 22-color token contract with `python design-system/validate_palette.py`.


## New contributor resources

- [Getting started](GETTING_STARTED.md) — build, run, and verify the first supported workflow.
- [FAQ](FAQ.md) — answers to common beginner questions and project boundaries.
