# OPlague
<p align="center"><img src="assets/ivan-vhs-brand.svg" alt="Ivan-VHS engineering portfolio — OPlague" width="100%"></p>

![Ivan-VHS](assets/ivan-vhs-brand.svg)

**Read-only hardware inventory and driver-package analysis.**

OPlague collects local device metadata, inspects selected driver-package files and produces source-attributed evidence. Inspection is read-only and never launches imported input as a side effect. Separately reviewed user-mode code may be run only through an explicit, isolated test workflow when a qualified runner is available; this does not authorize driver, installer or firmware execution.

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
| OPLAG v2 | Typed, provider-neutral cloud resource and workload plans | Cloud API access, provisioning or remote execution |
| Evidence Case v1 | Local JSON records and append-only hash chain | Digital signature or non-repudiation |
| Rust desktop workspace | Slint-based inventory front end | Full parity with every Python inspection path |

Live Plug-and-Play collection is Windows-specific. Offline package and saved-report workflows can run on supported hosts. Imported files are untrusted input and remain subject to parser and resource limits.

OPlague does not install, remove, enable, disable or modify drivers; flash firmware; execute driver/installer payloads; load inspected DLLs; or certify device compatibility. Inspection does not prevent a separately selected user-mode executable or test from being launched through an isolated runner when that capability is implemented. A hash identifies bytes; it is not a publisher signature.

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

Validate and run the included OPL example:

~~~sh
python -m oplague.lang check examples/config-audit.opl
python -m oplague.lang run examples/config-audit.opl
~~~

Check and compile a provider-neutral OPLAG v2 cloud plan:

~~~sh
python -m oplag check examples/cloud-platform.oplag
python -m oplag build examples/cloud-platform.oplag --output build/cloud-platform.manifest.json
~~~

Run Python tests:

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

## Folder Command Deck

See [apps/desktop/COMMAND_DECK.md](apps/desktop/COMMAND_DECK.md) for the app-specific Capability Index, Context Workbench and Live State / Schema / Execution Log contract. The deck preserves the current implementation and adapter boundaries.

## Documentation and license

- [Architecture](docs/ARCHITECTURE.md)
- [Feature matrix](docs/FEATURES.md)
- [UDRV v1 format](docs/UDRV_FORMAT_V1.md)
- [OPL language](docs/OPL_LANGUAGE_V1.md)
- [OPLAG Cloud Language v2](docs/OPLAG_CLOUD_LANGUAGE_V2.md) — typed cloud resource declarations, deterministic manifests and strict no-provisioning boundaries.
- [Evidence Case v1](docs/OPLAGUE_EVIDENCE_CASE_V1.md)
- [Security policy](SECURITY.md)
- [Contributing](CONTRIBUTING.md)

OPlague is distributed under [Apache-2.0](LICENSE).

## Sovereign repository operations

This repository follows the [IVHS Triad 22 color system](design-system/IVHS_COLOR_SYSTEM_V1.md). Validate the canonical 22-color token contract with `python design-system/validate_palette.py`.

## Governance: approvals, amounts and language choice

See [the approval, amounts and language policy](docs/APPROVAL_BUDGET_LANGUAGE_POLICY_V1.md) and [its machine-readable profile](governance/approval-policy.v1.json). C, C++ and C# are accepted by module ownership and target constraints; no blanket migration is required. Non-zero spending remains blocked until currency, budget and approval bands are configured. Policy files do not replace verified GitHub Rulesets or CI enforcement.
