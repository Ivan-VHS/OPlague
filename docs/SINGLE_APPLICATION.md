# One Program Contract — OPlague

**Target product:** OPlague Workbench  
**Canonical owner:** the Rust device-intelligence application services  
**Primary desktop composition:** `apps/desktop` over the workspace crates  
**Application boundary:** device inventory, driver evidence and approved device operations.

## Composition

One Workbench owns the entire device lifecycle:

1. Device Graph — normalized devices and observed host state.
2. Package Lens — bounded metadata, hashes and signature evidence.
3. Match Desk — explainable hardware/package matching.
4. Driver Plan — versioned proposals and impact summaries.
5. Policy Gate — authorization, scope and safety invariants.
6. Privilege Broker — the only narrow path for privileged operations.
7. Recovery and Receipt — pre-change state, action evidence and verification.
8. CLI/Desktop — presentation adapters over the same services.

## Single-program rules

- Read-only inspection is the default.
- The Rust workspace crates own canonical domain behavior; frontends must not reimplement it.
- Python tooling may validate, test or import evidence but must not become a second production engine.
- Every mutation requires explicit approval, bounded scope, timeout and post-action verification.
- Unknown or stale evidence fails closed. A package signature is not proof of device compatibility.
- Tests, fixtures, packaging and documentation are supporting parts of this product.

## Migration gate

Route desktop and CLI operations through one application facade and shared contracts. Keep privileged host access behind the broker. Remove duplicate logic only after parity and safety tests pass.

**Completion means:** one OPlague product and one device-operation model, with multiple thin access modes.
