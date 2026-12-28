# OPlague

<p align="center"><strong>A Windows device, driver, and package inspection workbench.</strong></p>
<p align="center">[English (US)](README.md) · [Українська](README.uk.md) · [简体中文](README.zh-CN.md) · [Русский](README.ru.md)</p>

<p align="center"><img src="docs/uiux/oplague-ecosystem-workbench-preview.svg" alt="OPlague Workbench concept preview" width="100%"></p>

[Project Atlas](https://cdn.jsdelivr.net/gh/Ivan-VHS/OPlague@main/PROJECT_ATLAS.html) · [Machine-readable manifest](project-atlas/atlas.json) · [Atlas builder](tools/project_atlas.py)

## Overview

OPlague is an evidence-oriented Windows workbench for inspecting devices, driver packages, and related system metadata. It brings inventory, package evidence, compatibility review, and bounded change planning into one workflow. Read-only discovery is the default; a supported system mutation always has an explicit target and an approval boundary.

## Capabilities

- Inspect Windows device and driver-package metadata.
- Review supplied package signature, catalog, hardware-ID, and operating-system-build evidence.
- Prepare bounded change plans for supported device operations.
- Keep OPL and OPLAG language/tooling surfaces distinct.
- Integrate with Reaper through a driver-evidence work order without changing drivers.

## Review workflow

A careful review records the device identifier, Windows build, package identity, signature and catalog evidence, and the exact question being evaluated. Distinguish absent evidence from a negative result: an unavailable catalog or property is not the same as a failed signature check. Keep the inspection report, proposed action, user approval, and post-change observation as separate records so an operator can reconstruct the operation.

1. Collect read-only inventory and record the target identity.
2. Inspect package, catalog, signature, hardware-ID, and operating-system evidence.
3. Review compatibility as a bounded assessment, not an unrestricted guarantee.
4. Show the proposed action and request explicit approval before any supported mutation.
5. Verify the resulting state and preserve an auditable record.

## Architecture and trust boundaries

The workbench separates device discovery, package evidence, compatibility assessment, and execution. Evidence is presented with source and scope; a metadata match is not a certification that a driver is safe or compatible. The Reaper integration consumes supplied evidence and returns an analysis result. It does not take ownership of the Windows Driver Store or silently replace OPlague's native safety checks.

A trustworthy device workflow should be explainable before it changes the host. Inventory first, inspect the evidence, show the selected target and intended operation, request confirmation, execute only the supported action, then verify the resulting state. The operator should be able to stop after inspection without changing the machine. Missing properties, inaccessible packages, and unsupported device classes must remain visible as gaps rather than being filled with assumptions.

## Check the project

~~~sh
make check
~~~

Run the check from a supported development environment. The `make` target is a project validation entry point; it is not a promise that every Windows device operation can be exercised on a non-Windows host.

## Safety and operating limits

Inventory is read-only by default. Supported device or Driver Store changes require an elevated Windows session, a selected target, explicit confirmation, and post-change verification. This project does not guarantee that arbitrary packages are compatible with every Windows build or device revision. Run system-changing workflows only after reviewing the plan and preserving a recovery path.

A successful metadata lookup is only one piece of evidence. It does not establish that a package is appropriate for every device revision, Windows build, firmware state, or security policy. Preserve the original source of evidence and record when and how it was collected.

## Verification principles

- Separate unavailable evidence from a failed check.
- Record the Windows build, device identifiers, package version, and tool version.
- Use an elevated session only for a documented operation that requires it.
- Keep inspection, approval, execution, and post-change verification distinguishable.

## Contributing

Keep pull requests narrow and include the exact Windows version, device class, reproducible input, and test result when relevant. Add regression coverage for parsing and policy decisions. Never attach private driver packages, hardware serial numbers, access tokens, or unredacted diagnostic bundles to a public issue. Do not describe a successful metadata match as a signed compatibility certification.

## Explore

[Documentation](docs/) · [Architecture](docs/ARCHITECTURE.md) · [Security](SECURITY.md) · [Reaper driver-evidence integration](reaper-ops/driver_evidence.rpr) · [Integration contract](reaper-ops/README.md) · [Releases](https://github.com/Ivan-VHS/OPlague/releases) · [License](LICENSE) · [Licensing & collaboration](LICENSING_AND_COLLABORATION.md)

---

<p align="center"><sub>OPlague · Windows device and driver inspection · Four-language documentation</sub></p>
