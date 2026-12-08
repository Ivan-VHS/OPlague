# OPlague — read-only hardware inventory and driver package inspection

> A local-first Windows device inspector and cross-platform offline driver-package analyzer that preserves evidence without installing, loading or modifying drivers.

[![CI](https://github.com/Ivan-VHS/OPlague/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/OPlague/actions/workflows/ci.yml)
[![Desktop Build](https://github.com/Ivan-VHS/OPlague/actions/workflows/desktop-build.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/OPlague/actions/workflows/desktop-build.yml)
[![CodeQL](https://github.com/Ivan-VHS/OPlague/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/Ivan-VHS/OPlague/actions/workflows/codeql.yml)

OPlague is a read-only hardware and driver-inspection workbench for developers and support engineers. It inventories Windows Plug-and-Play devices, inspects selected INF/ZIP/UDRV package metadata, compares hardware IDs and generates source-attributed evidence reports. Offline package and report analysis is designed to work across Windows, Linux and macOS.

<p align="center"><img src="assets/oplague-workbench-preview.svg" alt="OPlague hardware and driver inspection workbench concept with device, package and evidence panels" width="100%"></p>

<p align="center"><img src="assets/screenshots/oplague-workbench.png" alt="Saved Windows screenshot of OPlague device inventory and driver package inspection workbench" width="100%"></p>

<sub>Saved native Windows capture committed on 2026-11-21. The current screenshot automation has not produced a newer successful capture; the displayed image is a repository snapshot.</sub>

## Kids’ Corner

OPlague reads information about devices and driver packages. It is not a driver updater, repair tool or compatibility oracle. Review imported files carefully and use only packages you selected yourself.

## Evidence before action

- **Device inventory:** read Windows Plug-and-Play identifiers, status and manufacturer metadata.
- **Offline package analysis:** inspect INF, ZIP and UDRV metadata with bounded entry, path, size and compression limits.
- **Hardware-ID comparison:** create exact-match candidates for review; a match is not a compatibility certificate.
- **Evidence cases:** preserve ordered, source-attributed JSON records with a tamper-evident hash chain.
- **Telemetry provenance:** retain the source of supported readings and represent unavailable values as unknown.
- **OPL workflows:** express typed, bounded, read-only inspection and report-generation plans.

## A safer way to investigate drivers

OPlague does not install, remove, enable, disable, unload or modify drivers. It does not flash firmware, execute package payloads, load inspected DLLs or certify compatibility. Imported files remain untrusted and are processed under parser and resource limits. Hashes identify bytes; they are not publisher signatures.

Live Plug-and-Play inventory is Windows-only. Offline file and report workflows can run on other supported desktop platforms.

## Quick Start

**Requirements:** Python 3.10+.

Start the workbench:

~~~sh
python oplague_app.py
~~~

Inspect a selected UDRV package:

~~~sh
python tools/udrv_inspector.py path/to/package.udrv --json
~~~

OPL plans can be validated and run with python -m oplague.lang check examples/config-audit.opl and python -m oplague.lang run examples/config-audit.opl. Run the offline unit suite with python -m unittest discover -s tests -v.

Create and verify an evidence rollback comparison:

~~~sh
python -m tools.rollback_evidence --snapshot path/to/before-change.snapshot.json --package archive/previous-driver.udrv
~~~

## Explore the workbench

- [Feature matrix](docs/FEATURES.md) · [Architecture](docs/ARCHITECTURE.md)
- [UDRV package format](docs/UDRV_FORMAT_V1.md) · [OPL language](docs/OPL_LANGUAGE_V1.md)
- [Evidence Case v1](docs/OPLAGUE_EVIDENCE_CASE_V1.md) · [Device compatibility graph](docs/DEVICE_COMPATIBILITY_GRAPH.md)
- [GPU telemetry bridge](docs/GPU_TELEMETRY_BRIDGE_V1.md) · [Security policy](SECURITY.md)

The CI, Windows desktop build and CodeQL statuses are live badges. At the latest checked mainline run on 2026-12-08, CI and the desktop build were failing while CodeQL passed. The current screenshot refresh workflow also failed; inspect its [run history](https://github.com/Ivan-VHS/OPlague/actions/workflows/readme-screenshots.yml) before treating a new capture as available.

## The OPlague principle

Inspect locally. Preserve provenance. Bound every parser. Separate candidates from conclusions. Keep device-changing actions outside the inspection path.

Read [CONTRIBUTING.md](CONTRIBUTING.md) before changing parsers, schemas, matching or telemetry. OPlague is distributed under [Apache-2.0](LICENSE).