# OPlague — Documentation Profile v1

> **Purpose:** make every OPlague inspection, driver, package, security and lifecycle document independently understandable without blurring read-only analysis and approved device mutations.
>
> **Role:** repository-specific editorial profile. The shared normative rules live in [Ivan-VHS Unified Documentation and Semantics Standard v1.3](https://github.com/Ivan-VHS/DAK/blob/docs/standalone-visual-documentation-v1/docs/UNIFIED_DOCUMENTATION_STANDARD.md).

## Reader context

OPlague is a Windows device and driver management workbench. It inspects Plug and Play records, INF metadata, package structure and versioned UDRV manifests; it also provides a controlled lifecycle path for explicitly approved device changes.

## Facts every relevant page must keep explicit

- Identify the operating-system API, host broker, package parser, manifest/schema, inspection report or operator UI being described.
- Separate non-mutating inventory/package inspection from install, remove, enable, disable or update operations.
- State whether payloads are parsed, hashed, listed, validated, staged or executed. Inspection workflows must not imply that package payloads are executed.
- Preserve hardware IDs, INF fields, package path rules, archive-entry and decompression limits, file-size bounds, manifest version, hashes and validation order.
- A compatibility candidate based on exact hardware-ID matches is evidence for operator review, not certification, recommendation or proof of driver suitability.
- For a mutating action, state the permission/admin requirement, user approval, typed request, host response, audit evidence and recovery boundary.
- Distinguish Python/Tk workbench and compiled Slint desktop surfaces from their native host/provider capabilities.

## Recommended visual treatment

| Document subject | Useful visual |
|---|---|
| Inspection pipeline | Device record → package parser → manifest/hash checks → report. |
| Lifecycle operation | Preflight → approval → host broker → OS result → audit receipt. |
| Package format | Archive/manifest/payload relationship with size and path limits. |
| Compatibility | Hardware-ID comparison table with exact-match and unknown states. |
| Security | Trust-boundary diagram showing untrusted package input and non-execution. |

## Self-contained page pattern

1. At a glance: task, OS, document role and read-only/mutating status.
2. Inputs and authority: device identifier, package source, required permission and source API.
3. Contract: accepted fields, bounds, validation, output and failure modes.
4. Workflow: ordered inspection or approved lifecycle steps.
5. Safety and recovery: trust assumptions, stop conditions, audit and rollback limits.
6. Verification: tests, sample manifests and actual host evidence.

## Acceptance

- [ ] A reader can tell whether the procedure changes the machine.
- [ ] Inspection is not conflated with installation or driver recommendation.
- [ ] Package payloads are not implied to execute during validation.
- [ ] Hardware IDs, hashes, size limits, manifest fields and permissions are exact.
- [ ] Security diagrams show untrusted inputs and explicit approval boundaries.
