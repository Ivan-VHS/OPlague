# OPlague documentation

> **Psychoporter 666 documentation profile v1.0** · Reviewed 2026-11-25 (UTC)

[Project overview](../README.md) · [Source](https://github.com/Ivan-VHS/OPlague) · [Issues](https://github.com/Ivan-VHS/OPlague/issues) · [Contributing](../CONTRIBUTING.md) · [Security](../SECURITY.md)

- [Features and limits](FEATURES.md)
- [Architecture](ARCHITECTURE.md)
- [Authenticode inspection](AUTHENTICODE.md)
- [Gaming performance workbench](GAMING_PERFORMANCE_WORKBENCH.md)
- [Read-only GPU telemetry bridge v1](GPU_TELEMETRY_BRIDGE_V1.md)
- [Reaper runtime integration](REAPER_RUNTIME_INTEGRATION.md) — optional scalar ABI and policy-only source integration.
- [Driver target architecture](DRIVER_TARGET_ARCHITECTURE.md)
- [UDRV package format](UDRV_FORMAT_V1.md)

The Reaper policy example [reaper_device_evidence_policy.rpr](../examples/reaper_device_evidence_policy.rpr) validates snapshot provenance, freshness, bounded payload metadata and read-only review actions. It does not install or execute drivers.

## Browse by topic

- [Features and limits](FEATURES.md) — inspection-only capabilities and non-goals.
- [Architecture](ARCHITECTURE.md) — data flow and evidence ownership.
- [Authenticode inspection](AUTHENTICODE.md) — signature metadata without installation verdicts.
- [UDRV package format](UDRV_FORMAT_V1.md) — bounded manifest and payload validation.
- [GPU telemetry bridge v1](GPU_TELEMETRY_BRIDGE_V1.md) — read-only source-attributed export.
- [NEXUS device profile](NEXUS_DEVICE_PROFILE_V1.md) — provenance and integration boundaries.

## Key references

- [device driver inspection](clusters/device-driver-inspection.md)
- [security evidence](clusters/security-evidence.md)
- [architecture systems](clusters/architecture-systems.md)
- [ui workbench](clusters/ui-workbench.md)
- [integration federation](clusters/integration-federation.md)
- [governance planning](clusters/governance-planning.md)

## Shared engineering rules

- [Unified documentation standard](UNIFIED_DOCUMENTATION_STANDARD.md)
- [Engineering evolution framework](ENGINEERING_EVOLUTION_FRAMEWORK.md)
- [Repository evolution directives](REPOSITORY_EVOLUTION_DIRECTIVES.md)

## Evidence and maturity

Describe behavior from source, build configuration, schemas, tests and CI evidence. Mark proposals and roadmap items as planned. Do not invent benchmarks, security certifications, platform support, API surfaces or release status.

**The index is navigation, not proof of implementation.**
