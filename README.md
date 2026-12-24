# OPlague

## Repository map

> One-screen navigation by functional area. Paths are unchanged; this map groups the existing tree.

- **Native product:** [apps/](apps/) · [crates/](crates/) · [oplague/](oplague/) · [oplag/](oplag/) · [src/](src/) · [native/](native/)
- **Operator UI:** [control-center/](control-center/) · [assets/](assets/) · [design-system/](design-system/) · [site/](site/)
- **Contracts and policy:** [contracts/](contracts/) · [schemas/](schemas/) · [data/](data/) · [policy/](policy/) · [security/](security/)
- **Verification:** [tests/](tests/) · [examples/](examples/)
- **Documentation:** [docs/](docs/) · [ARCHITECTURE.md](ARCHITECTURE.md) · [CONTRIBUTING.md](CONTRIBUTING.md)
- **Integrations:** [integrations/](integrations/) · [ecosystem/](ecosystem/) · [federation/](federation/) · [reaper/](reaper/) · [reaper_ecosystem/](reaper_ecosystem/)
- **Tooling and CI:** [.github/](.github/) · [automation/](automation/) · [scripts/](scripts/) · [tools/](tools/) · [packaging/](packaging/) · [distribution/](distribution/)
- **Governance:** [.architecture/](.architecture/) · [.vhs/](.vhs/) · [.migration/](.migration/) · [audit/](audit/)
- **Root:** [CMakeLists.txt](CMakeLists.txt) · [Cargo.toml](Cargo.toml) · [pyproject.toml](pyproject.toml) · [README.md](README.md) · [LICENSE](LICENSE)
> Portfolio map: [Ivan-VHS project portfolio](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_PORTFOLIO_INDEX.md).
<p align="center"><img src="assets/ivan-vhs-brand.svg" alt="Ivan-VHS engineering portfolio — OPlague" width="100%"></p>

**Windows device inventory, driver analysis and controlled device/driver management.**

OPlague collects local device metadata, inspects driver packages and produces source-attributed evidence. It also provides a separate, explicitly approved Windows management path for PnP devices and the Driver Store.

**Native applications:** [GitHub Releases — no binary package currently published](https://github.com/Ivan-VHS/OPlague/releases) · [Python/Tk Workbench source](oplague_app.py) · [Rust/Slint Workbench source](apps/desktop/) · [HTML preview](control-center/).

The `desktop-build.yml` workflow is configured to prepare desktop release packages on version tags (`v*`). The current Releases page contains only `preview-2026-12-04` and no attached binary assets (checked 2026-12-22); no packaged Workbench is currently downloadable, so use the source entry points above.


![OPlague — Evidence Inspection Bench](docs/uiux/hero.svg)

**Visual atlas:** [Identity Profile](docs/visual-atlas/IDENTITY.md) · [Repository Atlas (SVG)](docs/visual-atlas/atlas.svg) · [Tooling Map (SVG)](docs/visual-atlas/TOOLING.svg).

**OPlague visual identity:** the product-local Imperial Blue / Charcoal / Alabaster palette and restrained glass rules are documented in [OPlague Imperial Noir & Glass](docs/uiux/OPLAGUE_IMPERIAL_NOIR_GLASS_V1.md). This scoped palette does not replace the shared IVHS Triad 22 for other repositories.

**Hardware inventory, driver intelligence and controlled lifecycle workbench.**

OPlague is not globally read-only. The Workbench combines device inventory, package inspection, evidence records, change planning and a controlled hardware-lifecycle path. Inventory and package inspection remain non-mutating; install, remove, enable, disable and update actions belong to a separate typed host broker and require operator approval, administrator authorization, exact device matching, integrity checks, recovery and post-change verification. The current packaged inspection adapters do not yet ship a qualified driver/device mutation backend.

OPlague brings device discovery, package evidence, compatibility reasoning, change planning and recovery review into one operator station. Inspection remains non-mutating by default. System-changing driver operations are a separate lifecycle path and must not be exposed until the Pytyliki-owned native privilege broker, recovery checks, exact-plan approval and post-operation verification are implemented and qualified.

## Internal frontend migration

The current HTML/JavaScript/CSS, Slint and Tkinter surfaces are tracked in [Internal Frontend Migration v1](docs/INTERNAL_FRONTEND_MIGRATION_V1.md), `.vhs/frontend-migration.v1.json` and `examples/frontend-migration.oplag`. Reaper is the target language for view/application semantics; Pytyliki is the intended native host/rendering owner. OPLAG only records the inventory; it does not render UI. Existing frontends remain compatibility surfaces until the replacement is executable and parity-tested.


## Device and driver management

The desktop includes a dedicated management tab. It supports enabling, disabling or restarting one selected PnP device; staging a signed INF package; installing/updating a package for one evidence-matched device; and removing an unused, non-boot-critical OEM package.

Each change is previewed, revalidated and confirmed with a typed challenge. The user must launch OPlague in an elevated Windows session; the application does not elevate itself. Previous driver packages are exported before update/removal. Automatic rollback is limited to the verified single-device update case.

Read-only inventory and package inspection remain available as evidence workflows. The separate management path is Windows-only; firmware flashing, forced package removal, raw device IOCTLs and arbitrary registry edits are not supported.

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
- Prepare typed hardware/driver change plans for operator review; execution is gated on a qualified platform broker.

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
| OPL v1 | Typed, bounded, workspace-confined inspection and change-planning flows | Arbitrary host-code execution; privileged changes require a separate qualified broker |
| Evidence Case v1 | Local JSON records and append-only hash chain | Digital signature or non-repudiation |
| Rust desktop workspace | Slint-based inventory front end | Full parity with every Python inspection path |

Live Plug-and-Play collection is Windows-specific. Offline package and saved-report workflows can run on supported hosts. Imported files are untrusted input and remain subject to parser and resource limits.

Inspection remains non-mutating. Device and Driver Store changes require an exact target, an expiring plan, typed confirmation, an already elevated Windows session, package/signature checks, post-state verification and a local audit record. OPlague does not flash firmware, execute package payloads, load inspected DLLs, force-delete active drivers or certify device compatibility. A hash identifies bytes; it is not a publisher signature.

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
          evidence + change plan
                  |
                  v
             local JSON report
                  |
                  v
       approved transaction plan
                  |
        PnPUtil + audit + verify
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
- [Steward transaction architecture](docs/DRIVER_TRANSACTION_ARCHITECTURE_V1.md)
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
