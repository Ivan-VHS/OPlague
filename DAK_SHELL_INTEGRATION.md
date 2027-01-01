# DAK Shell integration contract

**Repository:** `Ivan-VHS/OPlague`
**Status:** scoped integration contract added on the DAK Shell cross-platform feature branch; runtime adapter acceptance remains tied to the evidence listed below.

## Contribution

**Role:** device-and-driver-evidence.

**Surface:** Windows-only System Center driver/package review panel.

## Exposed capability scope

- Read-only PnP and driver package inventory evidence
- INF/UDRV compatibility review summaries
- Bounded evidence fingerprints and provenance

**Platform scope:** Windows 10/11; read-only summaries on Linux/macOS.

**Authority model:** read-only on non-Windows hosts; Windows changes only through existing explicit management flow.

## Verification commands

```sh
cargo build --workspace
cargo test --workspace
```

## Explicit non-goals

- No driver install or device mutation from DAK Shell
- No claim that package hash proves publisher identity
- No unsupported Linux/macOS device-management adapter

## Integration rule

DAK Shell consumes only a versioned public contract and a host adapter that has passed its own tests. This document does not claim that an unfinished adapter, platform port, runtime integration or release artifact already exists. Update this contract together with implementation and test evidence when the exposed scope changes.