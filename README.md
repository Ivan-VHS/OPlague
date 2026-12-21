# OPlague
<p align="center"><img src="assets/ivan-vhs-brand.svg" alt="Ivan-VHS engineering portfolio — OPlague" width="100%"></p>

> **Product system:** [PRODUCT_SYSTEM.md](PRODUCT_SYSTEM.md)
> **Competitive readiness:** [COMPETITIVE_READINESS.md](COMPETITIVE_READINESS.md)

**Windows hardware inventory, driver-package analysis and managed device lifecycle.**

OPlague collects local device metadata, inspects signed driver packages and produces source-attributed evidence. On Windows, its managed operation layer installs and updates verified packages, enables/disables/restarts/removes exact PnP device instances, exports the previous driver package, verifies the resulting state and records recovery outcomes.

![OPlague — Ivan-VHS portfolio hero](docs/uiux/hero.svg)

**IVAN-VHS / IMPERIAL NOIR & GLASS.** This repository is part of an evidence-led engineering portfolio. The shared parent layer unifies contrast, typography and a restrained gold signal; OPlague's read-only scope, evidence model and technical boundaries remain authoritative. [Portfolio brand standard](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_PORTFOLIO_BRAND_STANDARD_V1.md).

[**Windows x64 desktop build workflow**](.github/workflows/desktop-build.yml) · [GitHub Releases](https://github.com/Ivan-VHS/OPlague/releases)

The desktop workflow tests and packages the Windows workbench and publishes `OPlague-windows-x64.zip` on `v*` tags. The separately buildable Rust/Slint desktop remains available from source with `cargo run -p oplague-desktop`. As of 2026-12-09, the published Releases page contains only a source-only preview and no attached Windows binary; the source archive is not the packaged Workbench download.

**Requirements:** Python 3.10+. Windows is required for live device inventory; supported offline file and report workflows can run on other platforms.

## Internal frontend migration

The current HTML/JavaScript/CSS, Slint and Tkinter surfaces are tracked in [Internal Frontend Migration v1](docs/INTERNAL_FRONTEND_MIGRATION_V1.md), `.vhs/frontend-migration.v1.json` and `examples/frontend-migration.oplag`. Reaper is the target language for view/application semantics; Pytyliki is the intended native host/rendering owner. OPLAG only records the inventory; it does not render UI. Existing frontends remain compatibility surfaces until the replacement is executable and parity-tested.

## Primary workflows

- Inspect Windows Plug-and-Play device identity, status and manufacturer metadata.
- Parse bounded INF, ZIP and UDRV package inputs.
- Compare normalized hardware identifiers and produce candidates for manual review.
- Install/update a reviewed signed INF package through the Windows PnPUtil backend.
- Enable, disable, restart or remove one exact PnP device instance.
- Export the current driver package before updates, verify post-operation state, and attempt rollback on a failed update.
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

Driver/device changes require an elevated operator session and the exact confirmation phrase `APPLY OPLAGUE DRIVER CHANGE`. The executor revalidates the package hash, catalogue signature, exact hardware-ID match and affected-device set before using PnPUtil; it never uses shell interpolation or force flags. Package removal is not yet exposed as an automatic cleanup operation. Firmware flashing, executing package payloads, loading inspected DLLs and automatic compatibility certification are outside the driver workflow. A hash identifies bytes; it is not a publisher signature.

## Architecture

~~~text
device / driver package / saved report
                  |
                  v
        bounded discovery and management adapters
                  |
          +-------+-------+
          v               v
      device facts    package facts
          +-------+-------+
                  v
          candidate + evidence model
                  |
                  v
             transaction preview + evidence
~~~

The Python workbench is launched from oplague_app.py. The Rust workspace contains oplague-core, oplague-hardware and oplague-desktop; it is a separate application and adapter surface. The managed Windows operations are available through `tools/oplague_cli.py`; the current Rust Windows device provider is still a separate implementation milestone.

## Requirements

- Python 3.10 or newer for the Python workbench and tools.
- Rust 1.85 or newer and Cargo for the Rust workspace.
- Windows for live Plug-and-Play collection.

## Unified build and test entry point

The Python inspection workbench and Rust/Slint desktop workspace have separate runtime boundaries, but are verified together with one repository command:

~~~sh
make check
~~~

This runs the Python CLI/workbench tests and verification commands, Rust formatting, workspace tests, Clippy and the Slint desktop build. The Windows portable Python package continues to receive its separate Windows packaging and smoke-test workflow.

## Run the Python workbench

~~~sh
python oplague_app.py
~~~

Create a reviewed install/update plan (the input JSON contains device, package path, INF path, direct-ID match, audit state and signature state):

~~~sh
python -m tools.oplague_cli dry-run plan driver-plan-input.json > driver-plan.json
~~~

Apply a reviewed plan or manage one exact PnP device (Windows, elevated terminal):

~~~powershell
python -m tools.oplague_cli driver apply driver-plan.json --backup-dir D:\\OPlagueBackups --confirm "APPLY OPLAGUE DRIVER CHANGE"
python -m tools.oplague_cli driver device restart "PCI\\VEN_1234&DEV_5678\\INSTANCE" --confirm "APPLY OPLAGUE DRIVER CHANGE"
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

## OPL Internet Fullstack preview

OPL v2 adds an application profile alongside the unchanged OPL v1 inspection language. The current preview supports an HTTP development server, typed route declarations, JSON/text/file responses, bounded JSON echo, static assets and route/query interpolation.

```sh
python -m oplague.lang web-check examples/web/hello.opl
python -m oplague.lang serve examples/web/hello.opl
```

This is a development preview, not a production server. Database adapters, application functions, authentication, WebSockets, browser hydration and the native production runtime are staged in [the OPL Internet Fullstack specification](docs/OPL_INTERNET_FULLSTACK_LANGUAGE_V1.md) and [roadmap](docs/OPL_FULLSTACK_ROADMAP.md).

## Evidence review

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


## Driver & Shell Manager v1

- [Getting started](GETTING_STARTED.md) — build, run, and verify the first supported workflow.
- [FAQ](FAQ.md) — answers to common beginner questions and project boundaries.

## Repository engineering completeness

The project-specific 0→100 acceptance map is maintained in [REPOSITORY_ENGINEERING_COMPLETENESS_V1.md](docs/REPOSITORY_ENGINEERING_COMPLETENESS_V1.md). Its machine-readable path and workflow contract is [repository-completeness.v1.json](repository-completeness.v1.json), checked by `python tools/verify_repository_completeness.py`.
