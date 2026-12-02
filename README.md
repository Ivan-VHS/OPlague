![Ivan-VHS / OPlague](assets/ivan-vhs-brand.svg)

# OPlague

**Inspect the driver. Keep the decision yours.**

OPlague is a local hardware-and-driver inspection workbench. It combines read-only Windows device inventory with bounded INF, ZIP and UDRV package inspection, hardware-ID matching, GPU telemetry snapshots and source-attributed reports.

**For:** system administrators, IT support, repair services and driver QA teams that need evidence before a maintenance decision.

**Core loop:** `Inventory → Inspect → Record`

[Quick start](#quick-start) · [Feature matrix](docs/FEATURES.md) · [UDRV format](docs/UDRV_FORMAT_V1.md) · [OPL language](docs/OPL_LANGUAGE_V1.md) · [Architecture](docs/ARCHITECTURE.md) · [Security](SECURITY.md)

[English](README.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [简体中文](README.zh-CN.md)

---

## What OPlague does

- **Inventory devices.** Read Windows Plug-and-Play identifiers, status and manufacturer metadata without changing device configuration.
- **Inspect packages offline.** Analyze INF, ZIP and UDRV metadata with explicit limits on paths, entries, sizes and compression.
- **Compare hardware IDs.** Build exact-match candidate relationships. A match is a lead for review—not a compatibility certificate.
- **Preserve evidence.** Produce ordered reports, versioned device snapshots and deterministic content fingerprints.
- **Keep telemetry attributable.** Retain source information for supported GPU readings; unavailable values remain unknown.
- **Automate repeatable audits.** OPL, the OPlague Language, expresses typed inspection workflows for INF, UDRV, PE, SYS drivers, DLLs and JSON/INI configurations.
- **Work across platforms.** Offline file and report workflows run on Windows, Linux and macOS. Live Plug-and-Play inventory is Windows-only.

## Implementation status

| Area | Status | Boundary |
|---|---|---|
| Read-only device inventory, bounded package inspection, reports, candidate graph and telemetry snapshots | `DONE` | Inspection and evidence collection only |
| OPL v1 language | `PARTIAL` | Lexer, parser, typed IR, static PE symbol inspection and bounded read-only host runtime; no driver/DLL loading or mutation |
| Optional native diagnostics integration | `PARTIAL` | Opt-in integration component; not a complete application-stack migration |
| Driver installation, removal, modification or payload execution | Out of scope | OPlague does not perform these actions |
| Compatibility certification | Not provided | Exact ID matches are candidates, not approval |

A SHA-256 digest identifies content; it does not prove publisher identity or signature trust. Authenticode status is reported only for selected files and is not a safety verdict. See the [feature matrix](docs/FEATURES.md) and [security policy](SECURITY.md).

## Quick start

Requirements: Python 3.10+. Windows is required for live device inventory; supported offline inspection works on Windows, Linux and macOS.

~~~sh
python -m venv .venv
python oplague_app.py
~~~

Inspect a UDRV package and emit JSON:

~~~sh
python tools/udrv_inspector.py path/to/package.udrv --json
~~~

The inspector checks the manifest, declared file inventory, sizes, hashes and path/resource constraints. It does not install, load, extract or execute package contents.

Validate and run the OPL configuration example:

~~~sh
python -m oplague.lang check examples/config-audit.opl
python -m oplague.lang run examples/config-audit.opl
~~~

OPL also statically inspects PE/DLL imports and exports. It never loads or executes the inspected binary. See the [OPL v1 language reference](docs/OPL_LANGUAGE_V1.md).

## Safety model

OPlague is an inspection workbench—not a driver updater, installer or compatibility oracle.

- Imported files are untrusted and are processed under parser/resource limits.
- OPL programs are declarative; their only built-in capabilities are bounded local inspection, typed requirements and report generation.
- Package payloads are not installed, loaded, extracted or executed.
- Device inventory is read-only; OPlague does not enable, disable, remove or reconfigure devices.
- Candidate matches and telemetry are evidence to review, not instructions to apply.
- Hashes identify bytes; publisher signatures require their own verification and trust policy.

## FAQ

**Can OPlague install or repair a driver?** No. It inspects metadata and records evidence; device-changing actions stay outside the tool.

**Does a hardware-ID match prove that a driver is compatible?** No. It creates an exact-match candidate relationship, not a compatibility or safety certification.

**Which platforms are supported?** Live Windows Plug-and-Play inventory is Windows-only. Offline package and report workflows are supported on Windows, Linux and macOS.

## Explore and contribute

Start with the [feature matrix](docs/FEATURES.md), [UDRV format](docs/UDRV_FORMAT_V1.md), [device compatibility graph](docs/DEVICE_COMPATIBILITY_GRAPH.md), [GPU telemetry bridge](docs/GPU_TELEMETRY_BRIDGE_V1.md) and [documentation index](docs/README.md).

Read [CONTRIBUTING.md](CONTRIBUTING.md) before changing parsers, schemas, matching or telemetry. Report vulnerabilities through [SECURITY.md](SECURITY.md). OPlague is distributed under the [Apache-2.0 License](LICENSE).

**Operating principle:** inspect locally, preserve provenance, bound every parser, separate candidates from conclusions.
