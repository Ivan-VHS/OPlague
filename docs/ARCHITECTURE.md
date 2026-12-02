# Architecture

## Engineering entry points

- [Engineering governance](ENGINEERING_GOVERNANCE_V1.md)
- [Architecture Decision Records](adr/README.md)
- [Mathematical evidence contracts](../math/README.md)
- [Architectural restructuring program](ARCHITECTURAL_RESTRUCTURING_PROGRAM_V1.md)


| Stage | Responsibility |
|---|---|
| Inventory | read Windows Plug and Play identity/status |
| Inspect | bounded INF/ZIP metadata parsing |
| Validate | paths, size, architecture, hashes |
| Match | exact normalized hardware IDs |
| Analyze | user-supplied normalized metrics |
| Language | OPL source → tokens → AST → typed IR |
| Inspect | bounded INF/UDRV/PE/SYS/DLL and JSON/INI adapters |
| Validate | paths, size, architecture, hashes, imports and exports |
| Report | evidence, unknowns, manual-review flag |
| Export | explicit confirmation; versioned JSON |

Flow: OPL source → lexer/parser → typed IR → workspace-confined inspector adapters → evidence report. OPL expressions are evaluated by a closed interpreter; arbitrary host code is never evaluated. Package payloads are never extracted, executed, installed or loaded. DLL imports and exports are read from static PE tables; the DLL itself is never loaded. Linux/macOS can inspect saved data; live PnP collection is Windows-only.


## Package inspection boundary

The bounded INF/ZIP inspector is owned by `oplague/inspection.py`, separately
from the Tkinter workbench. The module contains the package-size, archive-entry,
expanded-size, compression-ratio and INF-size limits; it never extracts or
executes driver content. The GUI consumes this API, while the correctly named
`oplague_app.py` compatibility entry point imports inspection functions from
the package directly. Existing package-inspection regression tests remain the
acceptance suite for the unchanged parsing and archive-safety behavior.
