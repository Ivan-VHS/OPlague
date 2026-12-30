# OPlague driver transaction architecture v1 — retired proposal

**Status:** Retired. This document records an earlier managed-driver experiment and is not a description of supported OPlague capabilities.
**Current contract:** [ADR-0003 — Driver manager remains plan-only](adr/0003-driver-manager-plan-only-boundary.md).

The read-only boundary was reaffirmed in issue [#523](https://github.com/Ivan-VHS/OPlague/issues/523). OPlague may collect device and package evidence, inspect signatures, compare identifiers and create descriptive review plans. It does not stage, install, update, remove, enable, disable, restart, unload or roll back devices or drivers.

No PnPUtil command, elevated process, privileged broker, device-management panel or mutation API is part of the supported product. Historical implementation details are retained in Git history; they must not be treated as a capability promise.
