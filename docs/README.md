# OPlague documentation

The root [README](../README.md) is the product entry point for setup, live device inventory, package inspection, input limits and safety boundaries. This index routes contributors to the underlying contracts.

## Key pages
- [NEXUS system-service boundaries](NEXUS_SYSTEM_SERVICE_BOUNDARIES_V1.md) — service ownership and integration limits.

- [Device, driver and package inspection](clusters/device-driver-inspection.md) — Read-only Windows device discovery, driver metadata, compatibility and package inspection contracts.
- [Security, safety and evidence](clusters/security-evidence.md) — Trust boundaries, provenance, validation, evidence handling and quality gates.
- [Red Sparrow Guard](RED_SPARROW_GUARD.md) — local read-only content triage for sensitive WMD, military-platform and air-defence topics.
- [Architecture and system contracts](clusters/architecture-systems.md) — System structure, persistence, runtime boundaries and reusable engineering contracts.
- [Workbench UI and visual system](clusters/ui-workbench.md) — Desktop workbench interaction, motion, accessibility and visual documentation.
- [Integrations and project federation](clusters/integration-federation.md) — Runtime integration points, plugins, external tools and cross-project interfaces.
- [Governance, planning and reference material](clusters/governance-planning.md) — Stewardship, roadmap, catalog and supporting project references.

---

# Documentation

## Related OS product

[DuckOS — Mora application suite](https://github.com/Ivan-VHS/DuckOS/blob/main/docs/PREINSTALLED_APPLICATIONS.md) documents the seven applications provided by the OS layer. This is a related product reference only; it does not add app-suite capabilities to OPlague.

## Katyuhen ecosystem

[Integration with Katyuhen](KATYUHEN_INTEGRATION.md) records this project's ownership, registered interfaces, peer boundaries and validation requirements. The canonical federation registry is maintained in [DuckOS](https://github.com/Ivan-VHS/DuckOS/blob/main/ecosystem/katyuhen.v1.json).

## Normative documentation standard

[Unified documentation and semantics standard](UNIFIED_DOCUMENTATION_STANDARD.md) defines the shared terminology, capability maturity, runtime states, verification outcomes, evidence rules, localization requirements and documentation acceptance criteria. It is normative for this repository; project-specific architecture and implementation evidence remain authoritative for the product itself.

| File | Purpose |
|---|---|
| [Device, driver and package inspection](clusters/device-driver-inspection.md) | Windows discovery, INF/ZIP/PE inspection, identifiers and candidate compatibility |
| [Security, safety and evidence](clusters/security-evidence.md) | Trust boundaries, provenance, validation and evidence handling |
| [Architecture and system contracts](clusters/architecture-systems.md) | Runtime structure, persistence, schemas and bounded processing |
| [Workbench UI and visual system](clusters/ui-workbench.md) | Desktop interaction, accessibility, motion and visual assets |
| [Integrations and federation](clusters/integration-federation.md) | Reaper bridge, DuckOS/Mora references and external interfaces |
| [Governance and planning](clusters/governance-planning.md) | Stewardship, maturity, roadmap and reference material |

## Core references

- [Architecture](ARCHITECTURE.md) — implemented inspection and report flow.
- [Features](FEATURES.md) — supported tools and their limits.
- [Device compatibility graph](DEVICE_COMPATIBILITY_GRAPH.md) — exact-ID candidate relationships, not certification.
- [UDRV format v1](UDRV_FORMAT_V1.md) — manifest, hashing and size bounds.
- [Visual documentation](VISUAL_DOCUMENTATION.md) — screenshots, diagrams, theme handling and Markdown.
- [Contributing](../CONTRIBUTING.md) — safe fixtures, tests and review requirements.

## Safety rule

Describe observations separately from conclusions. An exact hardware-ID match, a file hash, a PE header or a metadata signature field does not by itself prove a package safe, trusted or suitable for a machine. Package inspection must remain bounded and must not extract or execute submitted driver payloads.
