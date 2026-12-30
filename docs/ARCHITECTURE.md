# Architecture

## Engineering entry points

- [Engineering governance](ENGINEERING_GOVERNANCE_V1.md)
- [Architecture Decision Records](adr/README.md)
- [Mathematical evidence contracts](../math/README.md)
- [Architectural restructuring program](ARCHITECTURAL_RESTRUCTURING_PROGRAM_V1.md)
- [Device and driver transaction architecture](DRIVER_TRANSACTION_ARCHITECTURE_V1.md)

| Stage | Responsibility |
|---|---|
| Inventory | Windows Plug and Play identity, state and current binding |
| Inspect | bounded INF/ZIP/UDRV metadata parsing |
| Validate | path, size, architecture, hash and catalog signature |
| Match | exact Hardware / Compatible ID candidate evidence |
| Plan | expiring device/driver transaction with baseline and affected-object preview |
| Authorize | typed user confirmation, explicit elevation and native C11 request allowlist |
| Apply | fixed Windows PnPUtil argument vectors for supported lifecycle actions |
| Verify | refresh PnP and Driver Store state after the operation |
| Recover | export previous package, constrained rollback and manual recovery evidence |
| Analyze | user-supplied normalized metrics |
| Language | OPL source → tokens → AST → typed IR |
| Inspect | bounded INF/UDRV/PE/SYS/DLL and JSON/INI adapters |
| Validate | paths, size, architecture, hashes, imports and exports |
| Report | evidence, unknowns, manual-review flag |
| Export | explicit confirmation; versioned JSON |
| Plan | typed device/driver lifecycle change request with exact target and preconditions | reviewable plan; no implicit action |
| Authorize | operator approval, administrator authorization, integrity and recovery checks | separate from parsing and planning |
| Apply | narrow allow-listed platform broker | disabled until a platform adapter is qualified |
| Verify | inspect post-change device/driver state | report observed result, never assume success |
| Record | append change receipt and recovery evidence | local audit record; a hash chain is not a digital signature |

Inspection flow: OPL source → lexer/parser → typed IR → workspace-confined inspector adapters → evidence report. OPL expressions are evaluated by a closed interpreter; arbitrary host code is never evaluated. Package payloads are never extracted or executed; DLL imports and exports are read from static PE tables, and the DLL itself is never loaded. Linux/macOS can inspect saved data; live PnP collection is Windows-only.

The application is not assigned a global read-only mode. Local evidence and report workflows can write app-owned records. Hardware lifecycle changes use a separate typed plan → approval → platform broker → verification → receipt path. This is the product-level architecture; the current packaged build does not yet expose a qualified driver/device mutation adapter.

- **Inspection path:** OPL source → lexer/parser → typed IR → workspace-confined inspector adapters → evidence report. OPL expressions use a closed interpreter; arbitrary host code is not evaluated. Imported driver payloads are not launched.
- **Management path:** desktop intent → expiring transaction plan → user review and typed confirmation → already-elevated Windows session → native request allowlist → PnPUtil → re-query and audit. The management UI does not let .opl programs invoke arbitrary device writes.

The Python workbench is oplage_app.py, with the correctly named oplague_app.py compatibility entry point. The device-management package owns transaction planning and Windows operations; a dedicated desktop panel provides the controls; the native C11 file validates the bounded mutation vocabulary.

## Package inspection boundary

The bounded INF/ZIP inspector is owned by `oplague/inspection.py`, separately
from the Tkinter workbench. The module contains the package-size, archive-entry,
expanded-size, compression-ratio and INF-size limits; it never extracts or
executes driver content. The GUI consumes this API, while the correctly named
`oplague_app.py` compatibility entry point imports inspection functions from
the package directly. Existing package-inspection regression tests remain the
acceptance suite for the unchanged parsing and archive-safety behavior.


## Driver & Shell Manager

The platform-independent manager policy crate is documented in
[DRIVER_SHELL_MANAGER_V1.md](DRIVER_SHELL_MANAGER_V1.md). It sits after the
existing read-only inventory and package-inspection adapters and before the
unprivileged desktop. It ranks metadata candidates, evaluates preflight
conditions, models a bounded transaction state machine, plans offline-cache
retention and decides notification visibility.

This layer is plan-only. It has no privileged executor, cloud transport,
artifact downloader, persistent transaction store or installed OS shell
extension. The desktop reports those missing providers rather than claiming
that they are active. See [ADR-0003](adr/0003-driver-manager-plan-only-boundary.md)
for the security boundary.
