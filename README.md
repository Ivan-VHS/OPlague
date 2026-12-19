# OPlague

> **Product system:** [PRODUCT_SYSTEM.md](PRODUCT_SYSTEM.md)

**Главный центр приложения:** [Control Center](control-center/) · [Карта системы](CONTROL_CENTER.md).


![OPlague unified UI/UX hero](docs/uiux/hero.svg)

**Unified UI/UX 2026:** shared components, accessibility and motion contract; [50-pattern product UX specification](docs/UTKA_UNIFIED_UI_UX_2026.md) (design inventory, not an implementation-status claim).

**OPlague visual identity:** the product-local Imperial Blue / Charcoal / Alabaster palette and restrained glass rules are documented in [OPlague Imperial Noir & Glass](docs/uiux/OPLAGUE_IMPERIAL_NOIR_GLASS_V1.md). This scoped palette does not replace the shared IVHS Triad 22 for other repositories.


**Hardware inventory, driver intelligence and controlled lifecycle workbench.**

OPlague is not globally read-only. The Workbench combines device inventory, package inspection, evidence records, change planning and a controlled hardware-lifecycle path. Inventory and package inspection remain non-mutating; install, remove, enable, disable and update actions belong to a separate typed host broker and require operator approval, administrator authorization, exact device matching, integrity checks, recovery and post-change verification. The current packaged inspection adapters do not yet ship a qualified driver/device mutation backend.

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
- Prepare typed hardware/driver change plans for operator review; execution is gated on a qualified platform broker.

## Capabilities and boundaries

| Component | Responsibility | Does not establish |
|---|---|---|
| Device inventory | Windows PnP metadata | Driver health certification |
| Package inspection | Bounded paths, entries, sizes, hashes and metadata | Malware verdict or safety guarantee |
| Signature inspection | Signer, signature and timestamp metadata | That a signed driver is safe |
| Hardware-ID matching | Exact normalized identifiers and candidate relations | Complete hardware compatibility |
| UDRV v1 | Versioned manifest and file-integrity metadata | Driver installation or loading |
| OPL v1 | Typed, bounded, workspace-confined inspection and change-planning flows | Arbitrary host-code execution; privileged changes require a separate qualified broker |
| Evidence Case v1 | Local JSON records and append-only hash chain | Digital signature or non-repudiation |
| Rust desktop workspace | Slint-based inventory front end | Full parity with every Python inspection path |

Live Plug-and-Play collection is Windows-specific. Offline package and saved-report workflows can run on supported hosts. Imported files are untrusted input and remain subject to parser and resource limits.

The shipped inspection adapters do not install, remove, enable, disable or modify drivers; flash firmware; execute package payloads; or load inspected DLLs. The Workbench is designed to support controlled lifecycle operations through a separate allow-listed broker, but those operations remain unavailable until their platform adapter, authorization path, recovery behavior and verification tests are qualified. OPlague does not certify device compatibility. A hash identifies bytes; it is not a publisher signature.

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
          evidence + change plan
                  |
          operator review / approval
                  |
          qualified host broker
                  |
        verify + recovery receipt
                  |
             local JSON case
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

The [IVHS Triad 22 color system](design-system/IVHS_COLOR_SYSTEM_V1.md) remains the canonical cross-repository design system. OPlague has a documented product-local five-color exception for its own Workbench, Control Center, Mora theme, Slint desktop and product site; this does not alter the shared 22-color palette. Validate the canonical token contract with `python design-system/validate_palette.py`.


## New contributor resources

- [Getting started](GETTING_STARTED.md) — build, run, and verify the first supported workflow.
- [FAQ](FAQ.md) — answers to common beginner questions and project boundaries.
