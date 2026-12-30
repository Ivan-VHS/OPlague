# OPlague: Device and Driver Management Workbench

**Inspect locally. Preserve provenance. Bound every parser. Keep inspection separate from device changes.**

OPlague is a local device-and-driver evidence workbench. It collects read-only device information, inspects selected driver packages and configuration files within explicit resource limits, and produces reports whose sources and uncertainty remain visible.

It is an inspection and evidence tool—not a driver installer, repair utility, compatibility oracle or endpoint protection product.

[Feature matrix](docs/FEATURES.md) · [Feature matrix](docs/FEATURES.md) · [UDRV format](docs/UDRV_FORMAT_V1.md) · [OPL language](docs/OPL_LANGUAGE_V1.md) · [Architecture](docs/ARCHITECTURE.md) · [Security policy](SECURITY.md) · [Documentation index](docs/README.md)

[Technical Atlas design standard](https://github.com/Ivan-VHS/DAK/blob/main/docs/TECHNICAL_ATLAS_VISUAL_SYSTEM_V1.md) · [Quick start](#quick-start) · [Feature matrix](docs/FEATURES.md) · [UDRV format](docs/UDRV_FORMAT_V1.md) · [OPL language](docs/OPL_LANGUAGE_V1.md) · [Architecture](docs/ARCHITECTURE.md) · [Security](SECURITY.md)

1. **Select the input.** Use an explicitly chosen local device source, package or file.
2. **Inspect within bounds.** Parsers enforce limits on paths, archive entries, expanded sizes and input lengths.
3. **Normalize and compare.** Hardware identifiers can produce exact-match candidate relationships; a match is a lead for review, not proof of compatibility.
4. **Preserve provenance.** Reports retain source attribution, ordered observations, content fingerprints and explicit unknown values.
5. **Review before acting.** OPlague does not convert an inspection result into an installation or device-configuration operation.

## Capabilities and maturity

| Area | Current status | Scope |
|---|---|---|
| Read-only device inventory, bounded package inspection, reports, candidate graph and telemetry snapshots | **DONE** | Inspection and evidence collection; live Plug-and-Play inventory is Windows-only |
| OPL v1 workflow language | **PARTIAL** | Lexer, parser, typed IR, static PE symbol inspection and bounded read-only host runtime |
| Optional native diagnostics integration | **PARTIAL** | Opt-in integration component; not a complete application-stack migration |
| OPQ declarative inspection-plan language | **PROPOSAL** | Design material only; not an implemented feature |

Offline package and report workflows are designed to run on Windows, Linux and macOS. Platform-specific live device inventory is clearly separated from portable file inspection. The [feature matrix](docs/FEATURES.md) and [implementation status](docs/FEATURES.md) are the source of truth for detailed maturity.

## Workbench visual system

OPlague adopts the shared [Technical Atlas visual standard](https://github.com/Ivan-VHS/DAK/blob/main/docs/TECHNICAL_ATLAS_VISUAL_SYSTEM_V1.md) as a restrained inspection-workbench language: numbered sections, opaque evidence surfaces, resizable tables, annotated relationships and explicit state labels. The palette is fixed for this read-only workbench; it does not imply that a device or driver has been changed or certified.

![OPlague workbench screenshot](assets/screenshots/oplague-workbench.png)

*Existing native workbench capture. The live Windows screenshot workflow remains the capture source; the design standard itself is not presented as a runtime screenshot.*

## Evidence before action

- **No driver execution.** OPlague does not load, install, update or execute driver packages or DLLs.
- **No device mutation.** Inventory and inspection do not change device configuration, firmware or driver state.
- **Bounded parsing.** Archive traversal, paths, file sizes and input counts are limited before expensive processing.
- **Candidates are not verdicts.** Hardware-ID matches are candidate relationships, not compatibility or safety certification.
- **Provenance is explicit.** A digest identifies content; it does not authenticate a publisher. A hash-linked case file is tamper-evident, not a digital signature.
- **Unknown remains unknown.** Unsupported or unavailable telemetry is not fabricated or silently replaced with a guessed value.
- **Local by default.** Optional integrations require explicit configuration; no implicit upload of local inventory is part of the inspection workflow.

## Get started and verify

Use the feature and architecture documents to choose the supported workflow for your platform. For the current offline unit and parser suite:

```sh
python -m unittest discover -s tests -v
~~~

Review [CONTRIBUTING.md](CONTRIBUTING.md) before changing parsers, schemas, matching or telemetry. Report security issues through [SECURITY.md](SECURITY.md).

## OPlague inspection workbench UI

The screenshot shows the current repository workbench interface. The SVG is a supplementary interface preview, not a substitute for the captured application view.

![OPlague workbench UI screenshot](assets/screenshots/oplague-workbench.png)

![OPlague workbench interface preview](assets/oplague-workbench-preview.svg)

## Documentation map

| Topic | Canonical reference |
|---|---|
| Delivered capability and maturity | [Feature matrix](docs/FEATURES.md) · [Development status](docs/FEATURES.md) |
| System boundaries and module ownership | [Architecture](docs/ARCHITECTURE.md) |
| Driver-package interchange | [UDRV format v1](docs/UDRV_FORMAT_V1.md) |
| OPL syntax and semantics | [OPL language v1](docs/OPL_LANGUAGE_V1.md) |
| Inspection and evidence contracts | [Mathematical/evidence index](math/README.md) |
| Durable engineering decisions | [ADRs](docs/adr/README.md) |

OPlague is distributed under the [Apache-2.0 License](LICENSE). Preserve third-party notices and attribution when redistributing dependencies.

**Evidence before action. A candidate is not a conclusion.**
