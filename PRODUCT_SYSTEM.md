# OPlague — Complete Product System

## Product boundary

**OPlague** is a device inventory, driver intelligence and controlled hardware-lifecycle workbench. Its primary application is **OPlague Workbench**. The product plans and verifies device changes under explicit authorization; it does not silently install packages or become a generic antivirus.

## Canonical application stack

```text
OPlague Workbench — device graph, evidence, plans and recovery review
  ├─ Device Explorer
  ├─ Driver Package Inspector
  ├─ Compatibility Match Desk
  ├─ Change Planner
  └─ Recovery / Receipt Viewer
Application services — inventory, package parsing, matching and plan review
Domain framework — Device Graph, Package Lens, Match Desk and Driver Plan
Privilege boundary — narrow allow-listed broker with authorization checks
Platform adapters — Windows / Linux / macOS inventory and supported operations
Evidence layer — recovery point, change receipt and audit log
Developer utilities — package fixture builder, signature inspector and verifier
```

## Main application and helper tools

- **Workbench** is the single control surface for discovery, inspection, planning, authorization and verification.
- **Device Explorer** presents normalized IDs, parent/child relationships, bus and current state.
- **Package Inspector** performs bounded parsing, hash calculation and signature/publisher reporting.
- **Match Desk** explains hardware-ID matches and compatibility candidates with reasons.
- **Change Planner** creates a reviewable plan for install, update, disable or rollback.
- **Recovery Viewer** shows the pre-change state and available recovery material.
- CLI tools support scripted read-only audits and export; they share the same validation code.

## Safety architecture

Parsing and planning run unprivileged. A valid signature does not prove that a package is compatible or safe. Applying a plan requires explicit user approval, administrator authorization, exact device matching, integrity checks, a viable recovery strategy, bounded operations and a recorded result. The broker accepts typed operations, not arbitrary shell strings or opaque scripts. Every operation has a preview, timeout, cancellation behavior and verification step. Where rollback is not guaranteed, the UI must say so before authorization.

## Visual and interaction system

Use the existing `design-system/` and Ivan-VHS black / white / yellow semantic tokens. The interface separates facts, compatibility conclusions, policy decisions and user authorizations. Use unmistakable state labels for unknown, unsupported, warning, blocked, staged, applied, verified and recovery-required. Do not encode security state by color alone; provide text and icon labels.

## Frameworks and ownership

The Device Graph owns normalized hardware identities. Package Lens owns bounded package parsing and evidence. Match Desk owns explainable matching. Driver Plan owns intended state transitions. The Privilege Broker is the only component allowed to perform approved system changes. Platform adapters never bypass the broker. Receipt storage is append-only for meaningful actions and supports integrity verification.

## Completion gates

A production operation is complete only after tests cover malformed packages, path traversal, mismatched IDs, invalid signatures, insufficient privileges, cancellation, partial application, failed verification and recovery. No untested operation is exposed as an enabled UI action. A repository scan or UI mock is not proof of driver lifecycle support.
