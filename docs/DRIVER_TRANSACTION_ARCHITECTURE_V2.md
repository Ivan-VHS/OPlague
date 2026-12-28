# OPlague managed device and driver lifecycle v2 — retired proposal

**Status:** Retired; not implemented as a supported product capability.
**Current contract:** [ADR-0003 — Driver manager remains plan-only](adr/0003-driver-manager-plan-only-boundary.md).

This document preserves the proposal that followed the earlier driver-transaction experiment. It is superseded by OPlague's read-only product boundary, reaffirmed in issue [#523](https://github.com/Ivan-VHS/OPlague/issues/523).

OPlague supports device inventory, bounded package inspection, signature metadata, compatibility evidence and descriptive review plans. It does not expose CLI or UI commands that stage, install, update, remove, enable, disable, restart or roll back devices/drivers. There is no supported PnPUtil executor or privileged Windows broker.

The prior operation flow is retained in repository history for audit purposes only. It must not be used as current documentation or as an implementation target.
