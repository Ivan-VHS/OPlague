# OPlague

**Read-only hardware inventory and driver-package analysis.**

OPlague collects local device metadata, inspects selected driver-package files and produces source-attributed evidence. Its inspection path is read-only: it does not install, load or modify drivers.

[![CI](https://github.com/Ivan-VHS/OPlague/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/OPlague/actions/workflows/ci.yml)
[![Desktop build](https://github.com/Ivan-VHS/OPlague/actions/workflows/desktop-build.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/OPlague/actions/workflows/desktop-build.yml)
[![CodeQL](https://github.com/Ivan-VHS/OPlague/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/OPlague/actions/workflows/codeql.yml)

## Desktop application

[**Download OPlague Workbench — Windows x64**](https://github.com/Ivan-VHS/OPlague/releases)

The portable release contains the Windows desktop workbench packaged with its Python runtime. Version tags (v*) build and attach OPlague-windows-x64.zip. The Rust/Slint desktop remains separately buildable with `cargo run -p oplague-desktop`.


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
| Package inspection | Bounded paths, entries, sizes, hashes and metadata | Malware verdict or safety guarantee |
| Signature inspection | Signer, signature and timestamp metadata | That a signed driver is safe |
| Hardware-ID matching | Exact normalized identifiers and candidate relations | Complete hardware compatibility |
| UDRV v1 | Versioned manifest and file-integrity metadata | Driver installation or loading |
| OPL v1 | Typed, bounded, workspace-confined inspection plans | Arbitrary host-code execution |
| Evidence Case v1 | Local JSON records and append-only hash chain | Digital signature or non-repudiation |
| Rust desktop workspace | Slint-based inventory front end | Full parity with every Python inspection path |

Live Plug-and-Play collection is Windows-specific. Offline package and saved-report workflows can run on supported hosts. Imported files are untrusted input and remain subject to parser and resource limits.

OPlague does not install, remove, enable, disable or modify drivers; flash firmware; execute package payloads; load inspected DLLs; or certify device compatibility. A hash identifies bytes; it is not a publisher signature.

## Architecture

~~~text
device / driver package / saved report
                  |
                  v
        bounded read-only adapters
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
- [Documentation control](docs/DOCUMENTATION_CONTROL.md) — evidence, maturity, safety and localization gates.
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


## Driver & Shell Manager v1

OPlague now includes a platform-independent policy/planning layer for deterministic
driver-candidate review, exact hardware-ID matching, version pinning, offline
catalog metadata, protected cache-retention plans, preflight checks, a transaction
state machine, explicit-consent aggregate telemetry and quiet shell-notification
rules.

This layer is deliberately **plan-only**. It does not install, remove, enable,
disable, load or roll back drivers. No privileged system service, production cloud
provider, artifact downloader or native tray/context-menu provider is claimed as
implemented. A successful preflight is not an execution authorization.

- [Driver & Shell Manager v1 architecture](docs/DRIVER_SHELL_MANAGER_V1.md)
- [ADR-0003: plan-only driver operation boundary](docs/adr/0003-driver-manager-plan-only-boundary.md)
- Rust crate: crates/oplague-manager/

Reaper now supplies both the bounded UDRV resource-budget policy and a fail-closed
operation-preflight contract that can only admit a plan for display;
 Pytyliki processor evidence and MEMENTO local-first records are optional peer
contracts, not implicit runtime dependencies.
