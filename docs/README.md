# OPlague documentation


## 🧸 Kids’ Corner

**What is this?** This page is a map of OPlague’s guides. It points to pages about features, architecture, file formats and safety.

**How do I use it?** Choose one topic, open its link, and read that page before using a tool. Start with the project README for the big picture.

**Remember:** A candidate match is not proof that a driver is safe or compatible. The pages describe inspection, not installation.

**Little dictionary:** index = a table of contents; evidence = information we can check; limit = what a tool does not do.


**Documentation baseline:** 2026-11-26 · **Project status:** development / Windows-first read-only workbench.

[English README](../README.md) · [Українська](../README.uk.md) · [Русский](../README.ru.md) · [简体中文](../README.zh-CN.md)

OPlague has two separate operator workflows: read-only device/driver/package evidence and a user-confirmed, reversible Windows gaming-session power-plan transition. This index links implementation boundaries, evidence handling, integration contracts and operator guidance.

- [Feature matrix](FEATURES.md) — implemented inspection and reporting capabilities.
- [Architecture](ARCHITECTURE.md) — bounded evidence flow and trust boundaries.
- [UDRV format v1](UDRV_FORMAT_V1.md) — package manifest and resource constraints.
- [Device compatibility graph](DEVICE_COMPATIBILITY_GRAPH.md) — exact-ID candidate semantics.
- [Authenticode](AUTHENTICODE.md) — selected-file signature metadata boundary.
- [GPU telemetry bridge v1](GPU_TELEMETRY_BRIDGE_V1.md) — read-only snapshot contract.
- [Federated integration](FEDERATED_INTEGRATION.md) — Reaper and Pytyliki interfaces.
- [Pytyliki Iron Core evidence](PYTYLIKI_IRON_CORE_EVIDENCE.md) — bounded, read-only AST intake and trust boundary.
- [Release](RELEASE.md) — draft publication workflow and checksum limits.
- [Security](../SECURITY.md) — static repository assurance and disclosure.

- [Root README](../README.md) — project scope, safety boundaries, quick start and current limitations.
- [Architecture](ARCHITECTURE.md) — inventory, bounded inspection, evidence and reporting flow.
- [Feature matrix](FEATURES.md) — implemented modules and explicit exclusions.
- [Information architecture](INFORMATION_ARCHITECTURE.md) — document catalogue.
- [Documentation control](DOCUMENTATION_CONTROL.md) — evidence and publication acceptance.
- [Unified documentation standard](UNIFIED_DOCUMENTATION_STANDARD.md) — shared maturity and evidence terminology.

> **Psychoporter 666 documentation profile v1.0** · Reviewed 2026-11-25 (UTC)

- [Device, driver and package inspection](clusters/device-driver-inspection.md)
- [Security, safety and evidence](clusters/security-evidence.md)
- [Architecture and system contracts](clusters/architecture-systems.md)
- [UI and workbench visuals](clusters/ui-workbench.md)
- [Integration and federation](clusters/integration-federation.md)
- [Governance and planning](clusters/governance-planning.md)

## Operational references

- [UDRV format v1](UDRV_FORMAT_V1.md) — bounded manifest and payload-integrity inspection.
- [Device compatibility graph](DEVICE_COMPATIBILITY_GRAPH.md) — exact-ID candidate relationships, not certification.
- [Reaper runtime integration](REAPER_RUNTIME_INTEGRATION.md) — versioned snapshot and telemetry policy boundaries.
- [Drive Lens evidence ledger](DRIVE_LENS_EVIDENCE_LEDGER.md)
- [Hardware ID lint](HARDWARE_ID_LINT.md)
- [Quality remediation standard](QUALITY_REMEDIATION_STANDARD.md) · [Quality repeatability native](QUALITY_REPEATABILITY_NATIVE.md)

## Contribution and security

Read-only inspection is not installation or remediation. Hardware-ID matches are candidates, metadata checks are not certifications, SHA-256 is not a signature, and a static repository scanner is not endpoint protection.

## Related mathematical research

- [Vyunenko Theory K3 v0.4.0 — external research reference](VYUNENKO_K3_RESEARCH_REFERENCE.md) — CRT completion and infinite base-1000 expansions; documentation-only, no runtime dependency.
