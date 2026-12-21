# OPlague
<p align="center"><img src="assets/ivan-vhs-brand.svg" alt="Ivan-VHS engineering portfolio — OPlague" width="100%"></p>

[Ivan-VHS brand standard](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_BRAND_STANDARD_V1.md)

OPlague is a local workbench for investigating computer devices and driver packages. It collects read-only device information, inspects selected package metadata, compares hardware identifiers and builds source-attributed reports. Its purpose is to help a user understand what a package or device record actually says — not to install a driver or make the decision on the user's behalf.

<p align="center"><img src="assets/oplague-workbench-preview.svg" alt="Illustrative OPlague inspection workbench layout; no live device data is shown" width="100%"></p>

[Quick start](#get-started) · [Feature matrix](docs/FEATURES.md) · [OPL language](docs/OPL_LANGUAGE_V1.md) · [UDRV format](docs/UDRV_FORMAT_V1.md) · [Evidence Case guide](docs/OPLAGUE_EVIDENCE_CASE_V1.md) · [Security](SECURITY.md) · [Українська](README.uk.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)

## What OPlague helps you inspect

- **Device inventory.** Read Windows Plug-and-Play identifiers, status and manufacturer metadata without changing device configuration.
- **Driver-package metadata.** Inspect INF, ZIP and UDRV metadata under explicit limits for paths, entry counts, sizes and compression.
- **Signature information.** Read Authenticode signer, timestamp and signature-status metadata for selected files. This is not a general malware or safety verdict.
- **Hardware-ID candidates.** Normalize identifiers and show exact-match relationships. A match is a lead for manual review, not proof of compatibility.
- **Local evidence.** Produce ordered reports, versioned JSON snapshots, content fingerprints and hash-linked evidence cases.
- **Repeatable inspection.** Use OPL, a bounded language for typed, read-only inspection workflows over supported package and configuration formats.
- **Offline workflows across platforms.** Supported file and report workflows run on Windows, Linux and macOS. Live Plug-and-Play inventory is Windows-only.

## Get started

**Requirements:** Python 3.10+. Windows is required for live device inventory; supported offline file and report workflows can run on other platforms.

Launch the desktop workbench:

~~~sh
python oplague_app.py
~~~

Inspect a UDRV package and emit JSON:

~~~sh
python tools/udrv_inspector.py path/to/package.udrv --json
~~~

Validate and run the included OPL example:

~~~sh
python -m oplague.lang check examples/config-audit.opl
python -m oplague.lang run examples/config-audit.opl
~~~

Run the offline test suite:

~~~sh
python -m unittest discover -s tests -v
~~~

See the [OPL v1 reference](docs/OPL_LANGUAGE_V1.md) for the supported language slice and the [Evidence Case guide](docs/OPLAGUE_EVIDENCE_CASE_V1.md) for local evidence-ledger commands.

## Safety model — read-only by design

OPlague is an inspection tool, not a driver manager, updater, installer or repair utility.

- It does not install, remove, enable, disable, unload or modify drivers or devices.
- It does not load or execute inspected binaries and does not extract imported driver archives.
- Parsers treat imported files as untrusted data and enforce resource/path limits.
- Hashes identify content and help detect changes; they are not publisher signatures.
- Evidence ledgers are hash-linked and tamper-evident, but a hash chain is not a digital signature.
- Compatibility candidates and telemetry are evidence for review, not automatic approval or instructions to apply.

## Interface identity

OPlague's desktop presentation belongs to **MORA**, the shared Ivan-VHS design system. The common theme names are **MORA Light** and **MORA Dark**; device state, signature information, warnings and errors remain explicitly labelled and are never communicated by brand colour alone.

## Explore the project

[Feature matrix](docs/FEATURES.md) · [Architecture](docs/ARCHITECTURE.md) · [Information architecture](docs/INFORMATION_ARCHITECTURE.md) · [OPL language reference](docs/OPL_LANGUAGE_V1.md) · [UDRV format](docs/UDRV_FORMAT_V1.md) · [Release distribution](docs/RELEASE.md) · [Documentation index](docs/README.md)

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

## Ecosystem mesh

This repository participates in the reciprocal [Ivan-VHS eight-repository mesh](docs/IVAN_VHS_EIGHT_REPOSITORY_MESH_V1.md). The local peer profile defines its exports, imports and boundaries; runtime integration is claimed only after pair-level verification.
