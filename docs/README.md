# OPlague documentation


- [Architectural restructuring program v1](ARCHITECTURAL_RESTRUCTURING_PROGRAM_V1.md) — repository-specific module boundaries, dependency direction, migration gates and acceptance criteria.
- [Module-boundary registry](../.architecture/module-boundaries.v1.json) — separated inspection/inventory modules and remaining desktop/tooling hotspots.

## 🧸 Kids’ Corner

**What is this?** This page is a map of OPlague’s guides. It points to pages about features, architecture, file formats and safety.

**How do I use it?** Choose one topic, open its link, and read that page before using a tool. Start with the project README for the big picture.

**Remember:** A candidate match is not proof that a driver is safe or compatible. The pages describe inspection, not installation.

**Little dictionary:** index = a table of contents; evidence = information we can check; limit = what a tool does not do.


**Documentation baseline:** 2026-12-02 · **Project status:** development / Windows-first read-only workbench.

Start with the [root README](../README.md) for platform scope, supported workflows and security boundaries. The [Information Architecture](INFORMATION_ARCHITECTURE.md) page catalogs the maintained documentation library.

- [Source decomposition v1](SOURCE_DECOMPOSITION_V1.md) — Rust diagnostics ABI module split and read-only workbench ownership boundaries.
- [OPL Language v1](OPL_LANGUAGE_V1.md) — grammar, types, typed IR, CLI, artifact fields and execution boundaries.
- [OPL Language roadmap](OPL_LANGUAGE_ROADMAP.md) — staged PE, driver-package, configuration, tooling and native-backend evolution.
- [OPL v1 design](superpowers/specs/2026-12-02-opl-language-design.md) — architecture decisions and acceptance criteria.
- [OPL v1 implementation plan](superpowers/plans/2026-12-02-opl-language-v1.md) — task/file map, interfaces and verification gates.

## Implementation status

The source-backed feature contract currently marks read-only device inventory, bounded INF/ZIP/UDRV inspection, deterministic reports, normalized profile comparison, exact-ID candidate graphs, versioned snapshots and NVIDIA telemetry export as implemented. The optional Rust/Pytyliki diagnostics consumer remains partial. No document in this index turns candidate matching into compatibility certification or inspection into driver installation.

## Core references

- [Early math pack security contract](EARLY_MATH_PACK_SECURITY.md) — read-only limits for declarative activity packs.

- [Feature matrix](FEATURES.md) — implemented inspection and reporting capabilities.
- [Architecture](ARCHITECTURE.md) — bounded evidence flow and trust boundaries.
- [UDRV format v1](UDRV_FORMAT_V1.md) — package manifest and resource constraints.
- [Device compatibility graph](DEVICE_COMPATIBILITY_GRAPH.md) — exact-ID candidate semantics.
- [Authenticode](AUTHENTICODE.md) — selected-file signature metadata boundary.
- [GPU telemetry bridge v1](GPU_TELEMETRY_BRIDGE_V1.md) — read-only snapshot contract.
- [Federated integration](FEDERATED_INTEGRATION.md) — Reaper and Pytyliki interfaces.
- [Release](RELEASE.md) — draft publication workflow and checksum limits.
- [Security](../SECURITY.md) — static repository assurance and disclosure.

- [Reaper + Pytyliki migration inventory](REAPER_PYTYLIKI_MIGRATION.md) — component ownership, source baseline, safety rules and acceptance gates.

## Browse by topic

- [Device, driver and package inspection](clusters/device-driver-inspection.md)
- [Security, safety and evidence](clusters/security-evidence.md)
- [Architecture and system contracts](clusters/architecture-systems.md)
- [Workbench UI and visual system](clusters/ui-workbench.md)
- [Integrations and project federation](clusters/integration-federation.md)
- [Governance, planning and reference material](clusters/governance-planning.md)

## Shared standards

- [Unified documentation standard](UNIFIED_DOCUMENTATION_STANDARD.md)
- [Documentation control](DOCUMENTATION_CONTROL.md)
- [Engineering evolution framework](ENGINEERING_EVOLUTION_FRAMEWORK.md)
- [Repository evolution directives](REPOSITORY_EVOLUTION_DIRECTIVES.md)
- [Contributing](../CONTRIBUTING.md)

## Evidence rule

Read-only inspection is not installation or remediation. Hardware-ID matches are candidates, metadata checks are not certifications, SHA-256 is not a signature, and a static repository scanner is not endpoint protection.

## Repository structure

- [Repository structure profile](REPOSITORY_STRUCTURE_PROFILE.md) — maps the standard to the Python workbench, Rust crates, inspection tools, schemas and evidence tests.
