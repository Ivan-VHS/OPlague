![Ivan-VHS / OPlague](assets/ivan-vhs-brand.svg)

# OPlague

**Evidence before driver action.**

OPlague is a local hardware-and-driver inspection workbench for IT support teams, system administrators, repair services and driver QA. It combines read-only Windows device inventory with bounded INF, ZIP and UDRV package inspection, hardware-ID matching and source-attributed reports.

**Best for:** understanding what device and package metadata actually show before a separate maintenance decision.

**Signature workflow:** `Inventory → Inspect → Record`

- Review live Plug-and-Play inventory on Windows and inspect selected packages through offline workflows.
- Keep imported files bounded and untrusted; package payloads are not installed, extracted or executed.
- Treat an exact hardware-ID match as a candidate—not a compatibility certificate or safety verdict.

[Feature overview](docs/FEATURES.md) · [UDRV format](docs/UDRV_FORMAT_V1.md) · [Architecture](docs/ARCHITECTURE.md) · [Engineering governance](docs/ENGINEERING_GOVERNANCE_V1.md) · [Security policy](SECURITY.md)

[English](README.md) · [Українська](README.uk.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)

---

## Implementation status and evidence

The current project contract marks read-only Windows Plug-and-Play inventory, bounded INF/ZIP/UDRV inspection, deterministic inspection reports, normalized metric comparison, exact-hardware-ID candidate graphs, versioned device snapshots and read-only NVIDIA telemetry export as implemented. Offline package/report workflows are supported across Windows, Linux and macOS; live Plug-and-Play inventory remains Windows-only.

The Rust/Pytyliki native diagnostics consumer is `PARTIAL`: it is an opt-in integration component, not a full Rust/Slint migration. Driver installation, removal, modification or payload execution are not OPlague capabilities. An exact ID match is a candidate, not a compatibility certification; a SHA-256 digest identifies content but is not a publisher signature.

| Area | Status |
|---|---|
| Read-only inventory, bounded package inspection, reports, candidate graph and telemetry snapshots | `DONE` |
| Optional Rust diagnostics ABI consumer | `PARTIAL` |
| Driver installation/remediation and compatibility certification | Out of scope |

`DONE` requires shipped code and relevant verification. `PARTIAL` means only the stated slice is delivered. `STUB` means placeholder behavior, `MISSING` means absent, and `DEPRECATED` means superseded. See the [feature matrix](docs/FEATURES.md) and [security policy](SECURITY.md).

## Evidence before action

- **Device inventory.** Read Windows Plug-and-Play information without changing device configuration.
- **Package inspection.** Examine INF, ZIP and UDRV metadata under explicit limits for entries, paths, sizes and compression.
- **Hardware-ID analysis.** Normalize identifiers and create exact-match candidate links without pretending that a match certifies compatibility.
- **Local evidence reports.** Produce ordered inspection records, versioned JSON snapshots and deterministic report digests.
- **Telemetry with provenance.** Preserve source information for supported GPU telemetry; unavailable measurements remain unknown instead of being invented.
- **Cross-platform offline workflows.** Inspect supported files and reports on Windows, Linux and macOS; live Plug-and-Play inventory is Windows-only.
- **Native extensions.** Use optional integration components only through explicit, trusted library selection.

## A safer way to investigate drivers

OPlague is an inspection workbench—not a driver updater, installer or compatibility oracle. It does not install, remove, enable, unload or modify drivers. It does not execute package payloads, extract imported driver archives or turn a metadata match into a safety certification.

Imported files are untrusted. Parsers enforce resource limits; hashes help identify content changes but are not publisher signatures. Every candidate remains evidence to review, not an instruction to apply.

## Get started

**Requirements:** Python 3.10+ for the current tools. Windows is required for live device inventory; supported offline file and report workflows can run on other platforms.

~~~sh
python -m venv .venv
python oplague_app.py
~~~

Inspect a selected UDRV package:

~~~sh
python tools/udrv_inspector.py path/to/package.udrv --json
~~~

The inspector validates the manifest, declared file inventory, sizes, hashes and path/resource constraints. It does not install, load, extract or execute package contents.

## Explore the workbench

[Feature matrix](docs/FEATURES.md) · [Architecture](docs/ARCHITECTURE.md) · [Information architecture](docs/INFORMATION_ARCHITECTURE.md) · [UDRV format](docs/UDRV_FORMAT_V1.md) · [Device compatibility graph](docs/DEVICE_COMPATIBILITY_GRAPH.md) · [GPU telemetry bridge](docs/GPU_TELEMETRY_BRIDGE_V1.md) · [Documentation index](docs/README.md)

For integration boundaries and release handling, see [federated integration](docs/FEDERATED_INTEGRATION.md), [release distribution](docs/RELEASE.md) and [SECURITY.md](SECURITY.md).

## Verify the offline toolchain

Run the same offline unit and parser suite used by CI:

```sh
python -m unittest discover -s tests -v
```

The authoritative local commands and platform limitations are listed in [CONTRIBUTING.md](CONTRIBUTING.md). The [engineering governance standard](docs/ENGINEERING_GOVERNANCE_V1.md), [ADRs](docs/adr/README.md) and [mathematical evidence index](math/README.md) define ownership and traceability.

## The OPlague principle

Inspect locally. Preserve provenance. Bound every parser. Separate candidates from conclusions. Keep every device-changing action outside the inspection path.

Read [CONTRIBUTING.md](CONTRIBUTING.md) before changing parsers, schemas, matching or telemetry. OPlague is distributed under the [Apache-2.0 License](LICENSE); retain third-party notices and attribution.

