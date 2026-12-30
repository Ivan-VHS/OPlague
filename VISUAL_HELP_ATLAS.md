# OPlague — Visual Help Atlas

> A quick operator guide for device inventory, driver-package inspection, evidence review, and controlled lifecycle planning.

## At a glance

OPlague is a Windows device and driver workbench. Inventory and package inspection are non-mutating by default. Compatibility findings are evidence for human review, not installation approval or certification. System-changing operations remain a separate, gated lifecycle path.

## Visual reference

![OPlague visual preview](docs/uiux/hero.svg)

The committed visual material is a design reference, not a verified screenshot of the running Workbench. No screenshot file could be confirmed at the previously referenced path. The [concept board](docs/uiux/concept-board.svg) is likewise a design reference, not proof that every illustrated control is implemented.

## Operator workflow

```mermaid
flowchart LR
  A[Device discovery] --> B[Read-only inventory]
  C[Driver package] --> D[Bounded package inspection]
  B --> E[Evidence and compatibility review]
  D --> E
  E --> F[Change plan]
  F --> G[Explicit approval and authorized broker]
  G --> H[Post-change verification]
```

## Quick help

1. Begin with [Getting started](GETTING_STARTED.md).
2. Use [Device Workbench experience](docs/DEVICE_WORKBENCH_EXPERIENCE_V1.md) for the operator flow and [Architecture](ARCHITECTURE.md) for system boundaries.
3. Check [FAQ](FAQ.md) and [Support](SUPPORT.md) before filing a defect.
4. Never treat a candidate hardware match as a safe driver recommendation. Review package integrity and the exact device plan first.

## Useful links

[README](README.md) · [Getting started](GETTING_STARTED.md) · [Architecture](ARCHITECTURE.md) · [FAQ](FAQ.md) · [Support](SUPPORT.md) · [UI/UX documentation](docs/uiux/)