# OPlague: Device and Driver Management Workbench

![OPlague — Ivan-VHS portfolio hero](docs/uiux/hero.svg)

**IVAN-VHS / IMPERIAL NOIR & GLASS.** This repository is part of an evidence-led engineering portfolio. The shared parent layer unifies contrast, typography and a restrained gold signal; the product's own identity, technical scope and maturity remain authoritative. [Portfolio brand standard](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_PORTFOLIO_BRAND_STANDARD_V1.md).


<p align="center"><strong>A Windows device, driver, and package inspection workbench.</strong></p>
<p align="center">[English](README.md) · [简体中文](README.zh-CN.md) · [Русский](README.ru.md) · [Українська](README.uk.md)</p>

![OPlague — project visual preview](docs/uiux/hero.svg)

![OPlague visual preview](docs/uiux/hero.svg)


**Hardware inventory, driver intelligence and controlled lifecycle workbench.**

OPlague is not globally read-only. The Workbench combines device inventory, package inspection, evidence records, change planning and a controlled hardware-lifecycle path. Inventory and package inspection remain non-mutating. A separate Windows driver-store adapter supports only explicitly approved install/update operations through the fixed System32 `pnputil.exe`; it rechecks the plan digest, package and selected-INF hashes, current PnP target and exact live Hardware ID, requires passed audit/trusted-signature evidence in the reviewed plan, administrator elevation and a full-digest operator confirmation. Windows remains the final driver-signing and installation-policy gate. Device removal/enable/disable, firmware flashing, arbitrary installers, automatic rollback and recovery are not implemented.

[![CI](https://github.com/Ivan-VHS/OPlague/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/OPlague/actions/workflows/ci.yml)
[![Desktop build](https://github.com/Ivan-VHS/OPlague/actions/workflows/desktop-build.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/OPlague/actions/workflows/desktop-build.yml)
[![CodeQL](https://github.com/Ivan-VHS/OPlague/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/OPlague/actions/workflows/codeql.yml)

## Desktop application

> Current inspection Workbench interface preview.
## Repository map

> **Design system:** [Shared IVHS design system](design-system/README.md) · [Color](design-system/IVHS_COLOR_SYSTEM_V1.md) · [Typography](design-system/TYPOGRAPHY_SYSTEM_V1.md)


> **Experience system:** [IVHS Design System 2027](https://github.com/Ivan-VHS/Reaper/blob/chore/ivhs-experience-system-2026-12/docs/IVHS_DESIGN_SYSTEM_2027.md) · [Local product profile](docs/IVHS_EXPERIENCE_PROFILE.md)

> Portfolio map: [Ivan-VHS project portfolio](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_PORTFOLIO_INDEX.md).

> **Shared experience system:** [IVHS Modern Editorial 2027](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVHS_MODERN_EDITORIAL_2027.md).
<p align="center"><img src="assets/ivan-vhs-brand.svg" alt="Ivan-VHS engineering portfolio — OPlague" width="100%"></p>

**English** · [Українська](README.uk.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)

## What it does

- Collects present Windows Plug and Play device records through a fixed, read-only query.
- Inspects INF metadata and ZIP package structure with bounded file, path, entry and decompression limits.
- Validates UDRV manifests, payload inventories, declared sizes and hashes without executing package payloads.
- Produces ordered inspection reports and reproducible summary fingerprints.
- Compares normalized device profiles and creates candidate compatibility links only from exact hardware-ID matches.
- Offers an opt-in native metric cross-check through the Pytyliki ABI.

## Safety model

Inspection is non-mutating by default. Candidate compatibility is evidence for review, not a driver recommendation or certification. PnP and Driver Store changes are separate transactions that require explicit approval and an auditable record. A package present on disk is not automatically trusted or installed.

![OPLAGUE — visual concept board](docs/uiux/concept-board.svg)

> **Visual concept:** [Open board](docs/uiux/concept-board.svg) · [Refresh specification](docs/uiux/CONCEPT_REFRESH_2026.md) — concept reference, not a live build screenshot.

**OPlague visual identity:** the Python/Tk Workbench and compiled Slint desktop use the shared Obsidian / Carbon / Chalk / Signal Yellow frame. Hardware status colors remain semantically distinct. See [OPlague Imperial Noir / IVHS 2027](docs/uiux/OPLAGUE_IMPERIAL_NOIR_GLASS_V1.md) for the full screen and dialog inventory.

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
- Prepare typed hardware/driver plans; a separate Windows install/update command can apply an INF-bound plan through System32 `pnputil.exe` after current-device, file-digest, policy-evidence, elevation and operator-confirmation checks.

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
| OPL v1 | Typed, bounded, workspace-confined inspection and change-planning flows | Arbitrary host-code execution or implicit privileged changes |
| Evidence Case v1 | Local JSON records and append-only hash chain | Digital signature or non-repudiation |
| Rust desktop workspace | Slint-based inventory front end | Full parity with every Python inspection path |

Live Plug-and-Play collection is Windows-specific. Offline package and saved-report workflows can run on supported hosts. Imported files are untrusted input and remain subject to parser and resource limits.

Inspection adapters do not mutate drivers, flash firmware, execute package payloads or load inspected DLLs. Separately, the Windows driver-store adapter supports only install/update of a selected INF through the fixed System32 `pnputil.exe`. The apply path rechecks the package and INF SHA-256 values, selected target presence, live Hardware ID and explicit full-plan-hash confirmation; Windows remains the final driver-signing and installation-policy gate. Removal/disable, firmware changes, arbitrary installers, rollback and automatic recovery are not implemented. OPlague does not certify device compatibility. A hash identifies bytes; it is not a publisher signature.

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
          operator review / approval
                  |
          qualified host broker
                  |
        verify + recovery receipt
                  |
             local JSON case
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

**Explore:** [Evidence-First Workbench Experience v1](docs/DEVICE_WORKBENCH_EXPERIENCE_V1.md) · [Documentation](docs/) · [Architecture](docs/ARCHITECTURE.md) · [Security](SECURITY.md) · [Releases](https://github.com/Ivan-VHS/OPlague/releases) · [License](LICENSE) · [Licensing & collaboration](LICENSING_AND_COLLABORATION.md)

A generated map of the product surfaces, module roots, architecture registries, entry points, tests and CI delivery paths.

Run `python tools/repository_atlas.py` to create `ATLAS.html` (interactive dashboard) and `ATLAS.md` (GitHub-renderable map). Run `python tools/repository_atlas.py --check` to validate discovered architecture JSON files.

The **Repository Atlas** GitHub Actions workflow publishes both reports as a downloadable artifact on pushes to `main`; it can also be started manually from Actions.

## Visual help and quick reference

Create an install/update plan from reviewed device/package evidence. Bind the exact selected INF to the plan before reviewing it:

~~~sh
python tools/oplague_cli.py dry-run plan reports/driver-plan-input.json --inf staging/network-driver/net.inf > reports/driver-plan.json
~~~

After checking the plan's target, package audit/signature evidence, warnings and `plan_sha256`, apply it from an elevated Windows terminal. Use the operation and full digest printed in the reviewed plan:

~~~sh
python tools/oplague_cli.py apply reports/driver-plan.json \
  --package vault/network-driver.zip \
  --package-root staging/network-driver \
  --inf staging/network-driver/net.inf \
  --confirm "INSTALL DRIVER <full-plan-sha256>"
~~~

Plan creation is always non-mutating. An install/update plan without `--inf` has no apply capability. The apply command rechecks both file digests, the actual INF Hardware ID and current live PnP Hardware ID, and invokes only Windows System32 `pnputil.exe` without a shell.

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


## Search visibility and product growth

- [Getting started](GETTING_STARTED.md) — build, run, and verify the first supported workflow.
- [FAQ](FAQ.md) — answers to common beginner questions and project boundaries.

## Human Agency

[Human Agency implementation and verification](docs/HUMAN_AGENCY_V1.md)
