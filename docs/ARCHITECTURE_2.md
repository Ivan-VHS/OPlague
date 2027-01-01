# OPlague — System Core

**OPlague** is a device-inventory, driver-intelligence and controlled hardware-lifecycle workbench. Its single lifecycle is **Steward**:

**OPlague is a device inventory, driver intelligence and controlled hardware-lifecycle workbench.** Its architecture supports a progression from read-only inspection to carefully authorized device changes, with explicit recovery and evidence boundaries.

## Maturity boundary

The repository's delivered inspection path is read-only: device/package inspection, metadata extraction, candidate matching, and local evidence records. The lifecycle sequence below defines the target architecture; it must not be represented as shipped capability until each operation class has a working implementation, independent tests, authorization controls, and documented recovery behavior.

- **Implemented:** read-only discovery, bounded inspection, matching evidence, and local reports.
- **Planned / gated:** privileged staging and application of device or driver changes, recovery-point creation, and post-change verification.
- **Unsupported:** arbitrary package execution, unrestricted shell commands, antivirus verdicts, universal compatibility certification, or guaranteed atomic hardware rollback.

Read-only inspection is a safe operating mode; it is not a license for unreviewed host mutation.

## Compact domain model

Read-only inspection is the safe baseline and remains available independently of any future mutation feature.

## Domain vocabulary

| Canonical name | Responsibility |
|---|---|
| **Device Graph** | Normalized device identities, parent/child relations, buses and platform state. |
| **Package Lens** | Bounded parsing, hashes, metadata and signature evidence for driver packages. |
| **Match Desk** | Exact hardware-ID matching and ranked compatibility candidates with reasons. |
| **Driver Plan** | Reviewable, versioned plan describing an intended install, update, disable or rollback. |
| **Privilege Broker** | Small privileged component that executes only approved operations. |
| **Recovery Point** | Recorded pre-change state and available restoration material. |
| **Change Receipt** | Ordered evidence of authorization, actions, results and verification. |
| **Workbench** | CLI and desktop views over the same inspection and lifecycle services. |

These names describe ownership boundaries, not separate applications or independent runtimes.

## Safe control model

Discovery, parsing, matching, and planning run unprivileged. A package parse or valid signature never grants execution authority. If a lifecycle operation is implemented, applying a plan requires an explicit user action, a policy check, administrator authorization, package-integrity checks, an unambiguous compatible device match, and a viable recovery strategy.

The privileged broker exposes a narrow allow-listed command set. It does not accept arbitrary shell strings, paths outside approved workspaces, or opaque scripts. Every operation has a preview, bounded scope, timeout, cancellation behavior, and recorded result. Where the operating system cannot guarantee rollback, the UI must say so before authorization. Recovery is best-effort and evidence-backed, not a promise of atomic hardware restoration.

Signature validity, publisher identity, package integrity, and device compatibility are separate facts. None alone proves that a driver is safe or correct. The product must not present an antivirus verdict or certify driver health.

The operator surface combines device graph, package inspection, compatibility, change planning and recovery review. **OPlague owns** inventory, package inspection, compatibility reasoning and approved device/driver lifecycle plans. Pytyliki owns benchmark evidence; DAK owns kernel driver ABI and OS device policy; Reaper owns general language/compiler semantics; VentuSample owns audio workloads. Integrate through versioned, validated artifacts rather than importing another repository's private implementation.

- **OPlague owns** device/driver inventory, package inspection, compatibility reasoning, approved lifecycle plans, and change receipts.
- **Pytyliki owns** benchmark evidence and general processor characterization. OPlague may consume a versioned hardware profile, but its device graph remains authoritative for PnP/device relationships.
- **DAK owns** the operating-system kernel, native driver ABI, and OS-level device policy. OPlague must use supported host/OS interfaces and never bypass the driver framework.
- **Reaper owns** general language and compiler semantics. OPL remains a narrow OPlague-owned inspection-plan format and must not become a competing general-purpose language.
- **VentuSample owns** audio workloads and production tooling; OPlague may provide device evidence but does not own audio processing.

Cross-repository exchange must use explicit, versioned contracts. No peer may treat another project's internal file layout or private implementation as a public API.

Test malformed packages, path traversal, mismatched hardware IDs, signature failures, insufficient privilege, cancellation, partial application, failed verification and recovery. Keep inspection side-effect-free.

1. Keep every existing inspection flow working as a no-side-effect mode.
2. Specify versioned `driver-plan.v1`, `recovery-point.v1`, and `change-receipt.v1` contracts before implementation.
3. Implement a dry-run planner for one explicitly supported Windows driver operation.
4. Add a minimal privilege broker with strict typed input validation and audit records.
5. Add failure-injection tests, cancellation tests, and a recovery report for that operation.
6. Enable another operation class only after it has independent policy, tests, platform documentation, and recovery evidence.

## Invariants

- Inspection never mutates the host.
- No device change occurs without explicit authorization.
- Package parsing never grants execution authority.
- Privileged operations are allow-listed, bounded, and auditable.
- Unknown, stale, malformed, or ambiguous evidence fails closed.
- Recovery limitations are visible before action and preserved in the resulting receipt.

The target architecture expands OPlague's lifecycle scope without weakening its current read-only inspection baseline.


## Modular-monolith realization contract

OPlague is one device-lifecycle workbench organized around the Steward lifecycle. Inventory, matching, package evidence, authorization, staging and verification are cohesive modules of one product; they are not independent controllers with competing device state.

- Keep one canonical device/package identity model, evidence ledger and lifecycle state machine.
- CLI, desktop surfaces and platform-specific discovery code are adapters over the same domain services; no UI or adapter may create a second source of lifecycle truth.
- Preserve read-only inspection as the default. Any future privileged change remains an explicitly authorized, bounded transaction with a recovery and verification record.
- Keep host mutation, device access and package inspection behind narrow platform adapters. Do not collapse these trust boundaries into a single unrestricted module.
- Use the existing root CMake graph as the composition point; compile each native mechanism once and keep optional adapters from becoming duplicate production paths.
- Consolidate implementations only after evidence parity, malformed-input coverage, authorization tests and recovery-path tests prove equivalence.

A monolithization change is complete only when the same lifecycle state and evidence are observed from every supported frontend, while read-only operation remains independently usable.


## Implementation map and verification evidence

**Document status:** current inspection architecture plus a separately gated lifecycle target. The shipped inspection baseline must remain distinguishable from future privileged device changes.

| Concern | Implementation | Test or validation source |
|---|---|---|
| Driver catalogue and device authorization | [crates/oplague-core/src/driver_catalog.rs](crates/oplague-core/src/driver_catalog.rs), [crates/oplague-core/src/authorization.rs](crates/oplague-core/src/authorization.rs) | Rust crate tests are colocated with the core modules; inspect the module tests before making a coverage claim. |
| Desktop shell integration | [apps/desktop/src/main.rs](apps/desktop/src/main.rs) | [apps/desktop/tests/shell_contract.rs](apps/desktop/tests/shell_contract.rs) |
| Native device inventory slice | [native/device_inventory](native/device_inventory/) | [native/device_inventory/tests/test_inventory.c](native/device_inventory/tests/test_inventory.c) |
| Build composition | [Cargo.toml](Cargo.toml), [CMakeLists.txt](CMakeLists.txt) | Workspace and native test targets defined by those manifests. |

These paths were confirmed in the repository tree on 2026-12-30. This documentation update did not execute Rust or native tests. A test that covers the desktop contract or native inventory does not prove privileged driver installation, rollback or hardware compatibility.

## Inspection state and rejection cases

```mermaid
stateDiagram-v2
    [*] --> Discovered
    Discovered --> Normalized: identity parsed
    Discovered --> Rejected: missing or malformed identity
    Normalized --> Inspected: bounded package/device inspection
    Normalized --> Rejected: unsupported or ambiguous input
    Inspected --> EvidenceReady: provenance and limits recorded
    Inspected --> Rejected: size, path or format limit exceeded
    EvidenceReady --> Reviewed
    Reviewed --> [*]: read-only report
    Reviewed --> ChangeGated: separate authorization required
    ChangeGated --> [*]: remains unavailable until implementation gate passes
```

- **Identity ambiguity:** multiple or incomplete hardware identifiers must remain ambiguous; do not promote a fuzzy match to an exact match.
- **Malformed packages:** reject invalid metadata, unsafe archive paths, unsupported formats and inputs that exceed configured size/entry limits.
- **Stale evidence:** retain the source and observation time; do not reuse an old device snapshot as current state.
- **Authorization failure:** stop before any host mutation. A readable plan or local approval note is not proof that a privileged operation was performed.
- **Recovery uncertainty:** never promise atomic rollback. Any future change operation must publish its recovery prerequisites and failure state before execution.
- **Unsupported actions:** arbitrary package execution, unrestricted shell commands and antivirus verdicts remain outside the inspection contract.

The repository status is therefore not one lifecycle-wide implemented label: read-only inspection, package parsing, authorization, mutation and post-change verification must each be assessed at their own implementation layer.
