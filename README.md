# OPlague

> Portfolio map: [Ivan-VHS project portfolio](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_PORTFOLIO_INDEX.md).

> **Shared experience system:** [IVHS Modern Editorial 2027](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVHS_MODERN_EDITORIAL_2027.md).
<p align="center"><img src="assets/ivan-vhs-brand.svg" alt="Ivan-VHS engineering portfolio — OPlague" width="100%"></p>

**Read-only Windows device inventory, driver evidence and compatibility workbench.**

OPlague collects local device metadata, inspects driver packages and produces source-attributed evidence. It provides non-mutating inventory, package analysis, signature evidence, compatibility comparison and review plans only.

**Нативные приложения:** [Portable Workbench release (Tk)](https://github.com/Ivan-VHS/OPlague/releases) · [Rust/Slint Workbench](apps/desktop/) · [HTML preview](control-center/).


![OPlague — Evidence Inspection Bench](docs/uiux/hero.svg)

**Visual atlas:** [Identity Profile](docs/visual-atlas/IDENTITY.md) · [Repository Atlas (SVG)](docs/visual-atlas/atlas.svg) · [Tooling Map (SVG)](docs/visual-atlas/TOOLING.svg).

**OPlague visual identity:** the product-local Imperial Blue / Charcoal / Alabaster palette and restrained glass rules are documented in [OPlague Imperial Noir & Glass](docs/uiux/OPLAGUE_IMPERIAL_NOIR_GLASS_V1.md). This scoped palette does not replace the shared IVHS Triad 22 for other repositories.

**Hardware inventory, driver intelligence and read-only evidence workbench.**

OPlague is a read-only hardware and driver evidence workbench. It combines device inventory, package inspection, source-attributed evidence, compatibility analysis and descriptive change plans. No OPlague component invokes a privileged broker or changes host device or Driver Store state.

OPlague brings device discovery, package evidence, compatibility reasoning and non-mutating change planning into one operator station. Plans are review records only; no system-changing driver operation is exposed or executed.

## Internal frontend migration

The current HTML/JavaScript/CSS, Slint and Tkinter surfaces are tracked in [Internal Frontend Migration v1](docs/INTERNAL_FRONTEND_MIGRATION_V1.md), `.vhs/frontend-migration.v1.json` and `examples/frontend-migration.oplag`. Reaper is the target language for view/application semantics; Pytyliki is the intended native host/rendering owner. OPLAG only records the inventory; it does not render UI. Existing frontends remain compatibility surfaces until the replacement is executable and parity-tested.


## Device and driver management

The desktop exposes device inventory, package evidence, signature metadata, compatibility comparisons and descriptive driver-change plans for human review. A plan is a report, not an authorization token or an executable transaction.

OPlague never stages, installs, updates, removes, enables, disables, restarts, unloads or rolls back devices or drivers. It does not invoke PnPUtil, launch an elevated service, or request administrator privileges. Firmware flashing, raw device IOCTLs and arbitrary registry edits are also outside the product boundary.

## Primary workflows

- Inspect Windows Plug-and-Play device identity, status and manufacturer metadata.
- Parse bounded INF, ZIP and UDRV package inputs.
- Compare normalized hardware identifiers and produce candidates for manual review.
- Inspect INF metadata, package structure, catalog signatures and file hashes.
- Compare exact hardware identifiers and rank candidate packages for manual review.
- Generate non-mutating review plans and local evidence records; no change is applied.
- Inspect selected Authenticode signature metadata.
- Preserve ordered inspection evidence in local JSON records.
- Check and run bounded OPL inspection plans for supported inputs.
- Prepare typed hardware/driver change plans for operator review; execution is gated on a qualified platform broker.

## Capabilities and boundaries

| Component | Responsibility | Does not establish |
|---|---|---|
| Device inventory | Windows PnP metadata | Driver health certification |
| Device inventory | Collect PnP identity, IDs and status | Read-only; no device lifecycle changes |
| Driver package evidence | Inspect INF metadata, signatures, IDs and hashes | No staging, install, update, removal or rollback |
| Package inspection | Bounded paths, entries, sizes, hashes and metadata | Malware verdict or safety guarantee |
| Signature inspection | Signer, signature and timestamp metadata | That a signed driver is safe |
| Hardware-ID matching | Exact normalized identifiers and candidate relations | Complete hardware compatibility |
| UDRV v1 | Versioned manifest and file-integrity metadata | Driver installation or loading |
| OPL v1 | Typed, bounded, workspace-confined inspection and change-planning flows | Arbitrary host-code execution; privileged changes require a separate qualified broker |
| Evidence Case v1 | Local JSON records and append-only hash chain | Digital signature or non-repudiation |
| Rust desktop workspace | Slint-based inventory front end | Full parity with every Python inspection path |

Live Plug-and-Play collection is Windows-specific. Offline package and saved-report workflows can run on supported hosts. Imported files are untrusted input and remain subject to parser and resource limits.

OPlague is read-only: inventory, package inspection, signature checks, compatibility analysis and plans do not alter host state. OPlague never installs, updates, removes, enables, disables, restarts, unloads or rolls back devices/drivers. It does not execute package payloads, load inspected DLLs, or certify device compatibility. A hash identifies bytes; it is not a publisher signature.

## Architecture

```text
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
       read-only review plan
                  |
        local evidence report
~~~

The Python workbench is launched from `oplague_app.py`. The Rust workspace contains `oplague-core`, `oplague-hardware` and `oplague-desktop`; it is a separate application and adapter surface.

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

```sh
python oplague_app.py
```

Create a non-mutating review plan (the input JSON contains device, package path, INF path, direct-ID match, audit state and signature state):

~~~sh
python -m tools.oplague_cli dry-run plan driver-plan-input.json > driver-plan.json
~~~

Inspect INF evidence and compare candidate packages (read-only):

~~~sh
python -m tools.oplague_cli inf inspect path/to/package.inf
python -m tools.oplage_cli compatibility device.json packages.json
~~~

Inspect a UDRV package and emit JSON:

```sh
python tools/udrv_inspector.py path/to/package.udrv --json
```

Validate and run the included OPL example:

```sh
python -m oplague.lang check examples/config-audit.opl
python -m oplague.lang run examples/config-audit.opl
```

Check and compile a provider-neutral OPLAG v2 cloud plan:

~~~sh
python -m oplag check examples/cloud-platform.oplag
python -m oplag build examples/cloud-platform.oplag --output build/cloud-platform.manifest.json
~~~

Run Python tests:

```sh
python -m unittest discover -s tests -v
```

See the [OPL v1 reference](docs/OPL_LANGUAGE_V1.md) for the supported language slice and the [Evidence Case guide](docs/OPLAGUE_EVIDENCE_CASE_V1.md) for local evidence-ledger commands.

```sh
cargo build --workspace
cargo test --workspace
```

OPlague is an inspection tool, not a driver manager, updater, installer or repair utility.

```sh
cargo run -p oplague-desktop
```

The workspace uses Rust edition 2024 and denies unsafe Rust by default. Slint-generated bindings use a narrowly scoped code-generation exception; the native desktop target does not make Windows-only device collection portable.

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
- [Historical driver transaction proposal (retired)](docs/DRIVER_TRANSACTION_ARCHITECTURE_V1.md)
- [ChatGPT × GitHub Steward Station](docs/CHATGPT_GITHUB_STATION_V1.md)
- [Security policy](SECURITY.md)
- [Contributing](CONTRIBUTING.md)

OPlague is distributed under [Apache-2.0](LICENSE).

Read [CONTRIBUTING.md](CONTRIBUTING.md) before changing parsers, schemas, matching or evidence semantics. OPlague is distributed under [Apache-2.0](LICENSE).


## Native C11 + Swift archive preflight

- [Getting started](GETTING_STARTED.md) — build, run, and verify the first supported workflow.
- [FAQ](FAQ.md) — answers to common beginner questions and project boundaries.


## Federated toolchain

OPlague publishes its read-only Python, Rust and OPL verification stages in .vhs/toolchain.json. From a local Reaper checkout, invoke:

~~~sh
python tools/federated_toolchain.py --project oplague
~~~

The shared runner does not install, remove, enable, disable or load drivers. See [VHS Federated Toolchain](docs/VHS_FEDERATED_TOOLCHAIN.md).


## Product core audit

The selected main-application modules, observed implementation status, source paths and productization gates are recorded in [PRODUCT_CORE_AUDIT_V1.json](product-core/PRODUCT_CORE_AUDIT_V1.json). The manifest is an audited selection and integration contract; its status labels do not claim runtime or release verification.
