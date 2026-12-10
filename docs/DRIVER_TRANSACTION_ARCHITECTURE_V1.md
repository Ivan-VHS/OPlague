# OPlague driver transaction architecture v1 — historical target

**Status:** superseded by [managed device and driver lifecycle v2](DRIVER_TRANSACTION_ARCHITECTURE_V2.md).  
**Purpose:** preserve the original design rationale and migration history.  
**Current implementation truth:** see v2; this document is not the live capability matrix.

The v1 design separated device/package evidence, approval, and privileged mutation. That separation remains a valid security boundary, but the earlier product-wide inspection-only ceiling is obsolete. OPlague now has a Windows CLI transaction executor for signed driver install/update and exact PnP device lifecycle operations.

The current implementation is limited to the operations and verification levels documented in v2. It does not claim Windows VM qualification, universal rollback, Linux/macOS driver mutation, firmware flashing, or automatic Driver Store package deletion.

Older P0/P1 planning and acceptance criteria below this point were design goals, not evidence that those capabilities had been implemented. Use v2 as the authoritative current contract.
