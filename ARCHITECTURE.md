# OPlague — Steward Device Lifecycle Architecture

## Product identity

**OPlague is a device inventory, driver intelligence and controlled hardware-lifecycle workbench.** Its role extends beyond passive inspection: it can prepare and execute carefully authorized driver and device changes, while preserving a verifiable recovery path.

The new organizing model is **Steward**:

`Discover → Identify → Inspect → Plan → Authorize → Stage → Apply → Verify → Recover`

Read-only inspection becomes a safe operating mode, not the product's architectural ceiling.

## Domain vocabulary

| Canonical name | Responsibility |
|---|---|
| **Device Graph** | Normalized device identities, parent/child relations, buses and platform state. |
| **Package Lens** | Bounded parsing, hashes, metadata and signature evidence for driver packages. |
| **Match Desk** | Exact hardware-ID matching and ranked compatibility candidates with reasons. |
| **Driver Plan** | Reviewable, versioned plan describing the intended install, update, disable or rollback. |
| **Privilege Broker** | Small privileged component that executes only approved operations. |
| **Recovery Point** | Recorded pre-change state and available restoration material. |
| **Change Receipt** | Ordered evidence of authorization, actions, results and verification. |
| **Workbench** | CLI and desktop views over the same inspection and lifecycle services. |

## Safe control model

The planner and parser run unprivileged. They never install a driver merely because a package parsed successfully or a signature is valid. Applying a plan requires an explicit user action, a policy check, administrator authorization, package integrity checks, a compatible device match and a viable recovery strategy.

The privileged broker exposes a narrow allow-listed command set. It does not accept arbitrary shell strings, paths outside approved workspaces, or opaque scripts. Every operation has a preview, bounded scope, timeout, cancellation behavior and recorded result. Where the operating system cannot guarantee rollback, the UI must say so before authorization. Recovery is a best-effort operation with evidence, not a promise of atomic hardware restoration.

Signature validity, publisher identity, package integrity and device compatibility are separate facts. None alone proves that a driver is safe or correct. The product must not present an antivirus verdict or certify driver health.

## Ownership boundaries

- **OPlague owns** device/driver inventory, package inspection, compatibility reasoning, approved lifecycle plans and change receipts.
- **Pytyliki owns** benchmark evidence and general processor characterization. OPlague may consume a validated hardware profile, but its own device graph remains authoritative for PnP/device relationships.
- **Duck owns** kernel driver ABI and OS-level device policy. OPlague manages supported host-side changes; it must not bypass the operating system's driver framework.
- **Reaper owns** general language/compiler behavior. OPlague's OPL inspection plans remain a narrow domain format, not a second general-purpose language.
- **VentuSample** owns audio hardware workloads and production tooling.

## First vertical slice

1. Keep current inspection flows working as a no-side-effect mode.
2. Define versioned `driver-plan.v1`, `recovery-point.v1` and `change-receipt.v1` contracts.
3. Implement a dry-run planner for one supported Windows driver operation.
4. Add a minimal privilege broker with strict input validation and audit records.
5. Add a reversible operation path, a failure-injection test and a clear recovery report.
6. Enable additional operation classes only after each has independent policy, tests and platform documentation.

## Invariants

- Inspection never mutates the host.
- No device change occurs without explicit authorization.
- Package parsing never grants execution authority.
- Privileged operations are allow-listed, bounded and auditable.
- Failed or ambiguous checks fail closed; recovery limitations are visible before action.

This architecture deliberately removes the old product-wide read-only ceiling without replacing it with unrestricted system mutation.


## Ivan-VHS portfolio architecture

This repository follows the [Ivan-VHS System Architecture v1](https://github.com/Ivan-VHS/Reaper/blob/main/docs/IVAN_VHS_SYSTEM_ARCHITECTURE_V1.md). Its local layer and ownership map is recorded in [docs/IVAN_VHS_SYSTEM_ARCHITECTURE_V1.md](docs/IVAN_VHS_SYSTEM_ARCHITECTURE_V1.md), with the machine-readable profile at [.vhs/repository-architecture.v1.json](.vhs/repository-architecture.v1.json). These are architecture and path maps, not claims that every planned capability is already implemented.
