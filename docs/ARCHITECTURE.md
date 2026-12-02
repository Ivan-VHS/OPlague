# Architecture

## Engineering entry points

- [Engineering governance v1](ENGINEERING_GOVERNANCE_V1.md) — source-of-truth, tests and security/release controls.
- [Architecture Decision Records](adr/README.md) — read-only evidence pipeline and launcher boundaries.
- [Mathematical evidence contracts](../math/README.md) — selected matching and metric relations.
- [Architectural restructuring program](ARCHITECTURAL_RESTRUCTURING_PROGRAM_V1.md) — target component ownership and migration gates.

| Stage | Responsibility |
|---|---|
| Inventory | read Windows Plug and Play identity/status |
| Inspect | bounded INF/ZIP metadata parsing |
| Validate | paths, size, architecture, hashes |
| Match | exact normalized hardware IDs |
| Analyze | user-supplied normalized metrics |
| Report | evidence, unknowns, manual-review flag |
| Export | explicit confirmation; versioned JSON |

Flow: local input → bounded parser → evidence record → dry-run report. Package payloads are never extracted, executed, installed or loaded. Linux/macOS can inspect saved data; live PnP collection is Windows-only.


## Package inspection boundary

The bounded INF/ZIP inspector is owned by `oplague/inspection.py`, separately
from the Tkinter workbench. The module contains the package-size, archive-entry,
expanded-size, compression-ratio and INF-size limits; it never extracts or
executes driver content. The GUI consumes this API, while the correctly named
`oplague_app.py` compatibility entry point imports inspection functions from
the package directly. Existing package-inspection regression tests remain the
acceptance suite for the unchanged parsing and archive-safety behavior.
