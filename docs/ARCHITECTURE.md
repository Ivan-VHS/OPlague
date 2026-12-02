# Architecture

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

## Rust/Pytyliki diagnostics adapter

The optional `oplague-pytyliki-diagnostics-abi` crate separates the stable C-layout diagnostics record and field-offset assertions (`diagnostics`), the explicitly linked native distance wrapper (`distance`) and read-only Iron Syntax provenance validation (`iron_syntax`). The crate root re-exports the prior public diagnostics and distance symbols. The explicit `PYTYLIKI_LIB_DIR` trust boundary is unchanged. See [Source Decomposition v1](SOURCE_DECOMPOSITION_V1.md).
