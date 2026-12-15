# OPlague — System Core

**OPlague** is a device-inventory, driver-intelligence and controlled hardware-lifecycle workbench. Its single lifecycle is **Steward**:

```text
Discover → Identify → Inspect → Plan → Authorize → Stage
         → Apply → Verify → Recover
```

Read-only inspection is a safe operating mode; it is not a license for unreviewed host mutation.

## Compact domain model

| Core part | Responsibility |
|---|---|
| **Device Graph** | Normalized device identities, bus and parent/child relations. |
| **Package Lens** | Bounded package parsing, hashes, metadata and signature evidence. |
| **Match Desk** | Exact hardware-ID matches with ranked candidates and reasons. |
| **Driver Plan** | Reviewable versioned install/update/disable/rollback proposal. |
| **Privilege Broker** | Narrow allow-listed privileged execution boundary. |
| **Recovery Point** | Pre-change state and available restoration material. |
| **Change Receipt** | Authorization, action, outcome and verification evidence. |
| **Workbench / CLI** | Views over the same inventory and lifecycle services. |

## Safety and execution

Parsing, inventory and planning run unprivileged. A valid signature or parsed package never grants execution authority. Applying a plan requires a distinct user action, policy check, administrator authorization, package integrity, exact device match and viable recovery strategy. The broker accepts typed allow-listed operations—not arbitrary shell strings or opaque scripts—and enforces scope, timeout, cancellation and audit receipt. If rollback cannot be guaranteed, that limitation is shown before authorization. Recovery is evidence-backed best effort, not a promise of atomic hardware restoration.

Signature validity, publisher identity, package integrity and device compatibility are separate facts; none alone certifies that a driver is safe or correct. OPlague does not issue antivirus verdicts.

## Product and ownership

The operator surface combines device graph, package inspection, compatibility, change planning and recovery review. **OPlague owns** inventory, package inspection, compatibility reasoning and approved device/driver lifecycle plans. Pytyliki owns benchmark evidence; DAK owns kernel driver ABI and OS device policy; Reaper owns general language/compiler semantics; VentuSample owns audio workloads. Integrate through versioned, validated artifacts rather than importing another repository's private implementation.

## Verification and invariants

Test malformed packages, path traversal, mismatched hardware IDs, signature failures, insufficient privilege, cancellation, partial application, failed verification and recovery. Keep inspection side-effect-free.

- No device change without explicit authorization.
- Package parsing never grants execution authority.
- Privileged operations are typed, bounded and audited.
- Ambiguous checks fail closed.
- Recovery limitations are visible before action.
