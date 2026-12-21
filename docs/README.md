# OPlague documentation

The root [README](../README.md) is the product entry point for purpose, capability maturity, safety boundaries and the supported workflow. The [OPlague workbench screenshot](../assets/screenshots/oplague-workbench.png) shows the repository's captured UI; the interface preview SVG is supplemental artwork.

## Start here

- [Feature matrix](FEATURES.md) — delivered inspection, evidence and reporting behavior.
- [Architecture](ARCHITECTURE.md) — read-only evidence flow, module ownership and trust boundaries.
- [OPL Language v1](OPL_LANGUAGE_V1.md) — declarative inspection syntax, typed IR and execution limits.
- [UDRV format v1](UDRV_FORMAT_V1.md) — package manifest, path rules and resource bounds.
- [Development status](FEATURES.md) — use the feature matrix as the current source for implementation maturity.

## Evidence and trust

- [Device compatibility graph](DEVICE_COMPATIBILITY_GRAPH.md) — exact hardware-ID candidates, not a compatibility certificate.
- [Authenticode](AUTHENTICODE.md) — selected-file signature metadata and trust boundary.
- [Rollback evidence](ROLLBACK_EVIDENCE_V1.md) — compare archived driver bytes with a baseline without changing the system.
- [GPU telemetry bridge](GPU_TELEMETRY_BRIDGE_V1.md) — read-only snapshot contract.
- [Mathematical and evidence contracts](../math/README.md) — matching, provenance and derived-observation limits.
- [Security policy](../SECURITY.md) — repository assurance and disclosure process.

## Architecture and integrations

- [Architectural restructuring](ARCHITECTURAL_RESTRUCTURING_PROGRAM_V1.md) — module boundaries, dependency direction and migration gates.
- [Repository OS adapter](REPOSITORY_OS_ADAPTER_V1.md) — mapping of UDRV/INF/ZIP/PE evidence into a bounded evidence envelope.
- [Reaper runtime integration](REAPER_RUNTIME_INTEGRATION.md) — policy and snapshot boundary.
- [Reaper Backend Binding](REAPER_BACKEND_BINDING_V1.md) — local diagnostics adapter and explicit transaction boundary.
- [Architecture Decision Records](adr/README.md) — durable design decisions.
- [Repository structure profile](REPOSITORY_STRUCTURE_PROFILE.md) — maps the current Python workbench, Rust crates, schemas and tests.

## Browse by topic

- [Device, driver and package inspection](clusters/device-driver-inspection.md)
- [Security, safety and evidence](clusters/security-evidence.md)
- [Architecture and system contracts](clusters/architecture-systems.md)
- [UI and workbench visuals](clusters/ui-workbench.md)
- [Integration and federation](clusters/integration-federation.md)
- [Governance and planning](clusters/governance-planning.md)

## Documentation rule

An exact hardware-ID match is a candidate, not a compatibility or safety verdict. A digest establishes byte identity, not publisher authenticity. Read-only inspection is not installation or remediation. Unknown telemetry remains unknown. OPQ remains proposed until an implementation and conformance suite are delivered.
