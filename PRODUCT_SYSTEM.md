# OPlague — Complete Product System

## Product identity and main application

**OPlague** is a device-inventory, driver-intelligence and controlled hardware-lifecycle workbench. **OPlague Workbench** is the primary operator surface for device graphs, package inspection, compatibility analysis, change planning, approval and recovery review.

## Complete stack

```text
OPlague Workbench — device graph, evidence, plans and recovery
  ├─ Device Explorer
  ├─ Driver Package Inspector
  ├─ Compatibility Match Desk
  ├─ Change Planner
  └─ Recovery / Receipt Viewer
Application services — inventory, parsing, matching and plan review
Domain frameworks — Device Graph, Package Lens, Match Desk, Driver Plan
Privilege boundary — narrow allow-listed broker and authorization checks
Platform adapters — supported OS inventory and lifecycle operations
Evidence layer — recovery point, change receipt, audit log
Helper tools — fixture builder, signature inspector and verifier
```

## Safety and visual system

Parsing and planning run unprivileged. Applying a plan requires explicit approval, administrator authorization, exact device match, integrity checks, recovery strategy and recorded verification. The broker accepts typed operations, not arbitrary shell strings. Ivan-VHS UI tokens are black / white / yellow; facts, compatibility conclusions, policy decisions and user authorization are separate and labelled in text.

## Completion gates

Test malformed packages, path traversal, mismatched IDs, invalid signatures, insufficient privileges, cancellation, partial application, failed verification and recovery. No untested system-changing operation may be exposed as enabled.
