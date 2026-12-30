# NEXT-10 — OPlague visual profile 2026

## Outcome
Bring the compiled Slint read-only inspection workbench into MORA's dark industrial instrument language while keeping inspection-only safety and evidence semantics.

## Ten stages
1. **Confirm UI build owner** — inspect apps/desktop/build.rs and ui/app.slint; gate: only authoritative source is changed.
2. **Palette mapping** — map old porcelain/cobalt values to existing graphite/gold/semantic tokens; gate: validator-compatible values.
3. **Read-only header** — expose mode and unavailable bridges; gate: no false capability.
4. **Inventory hierarchy** — navigation, scan context, device list and warnings; gate: current selection is obvious.
5. **Inspector pattern** — device IDs, hashes, provenance and status; gate: source identity remains visible.
6. **Action states** — safe, unavailable, busy and error; gate: no driver mutation action is introduced.
7. **Density/resizing** — desktop and constrained-width layouts; gate: content does not clip.
8. **Keyboard and focus** — stable list traversal and visible focus; gate: accessible route to all read-only actions.
9. **Tests/Slint build** — run theme tests, validator and Cargo checks; gate: exact outcomes recorded.
10. **Capture/PR** — real application capture and reviewable branch; gate: no simulated screen claimed as real.

## Known / Inferred / Unknown
- Known: Slint UI is compiled from ui/app.slint; OPlague is read-only by contract.
- Inferred: source file has an outdated light palette relative to its current MORA documents.
- Unknown: runtime screenshot and the host device provider's coverage.

## Boundaries
Never install/load/mutate drivers, firmware or host configuration. Candidate compatibility is not a safety verdict.
