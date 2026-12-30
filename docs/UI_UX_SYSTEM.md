# OPlague UI/UX

| Surface | Interaction |
|---|---|
| Inventory | read-only refresh; visible status |
| Package inspector | metadata, hashes, limits; no extraction |
| Metric Lab | JSON profiles; rejects invalid dimensions |
| Compatibility dry-run | exact ID candidates; manual review |
| Reports | scrollable, copyable, explicit export |
| Settings | versioned local theme preference |

Theme: exactly two user-facing appearance modes, MORA Light and MORA Dark. The native startup mode is inherited from `MORA_THEME_MODE`; explicit user selection is retained. Old theme names are normalized internally to one of these modes and are not exposed as selectable choices. Keep tables resizable, data surfaces opaque, keyboard focus visible and status text explicit. Live PnP is Windows-only; saved-file analysis is portable.

## Product profile — Stage 0.5

The normative six-cycle / 666-rule contract is maintained in [UI/UX Codex 40026](UI_UX_PROFILE_STAGE_0_5.md). Light/Dark themes expose brand-compliant Success/Warning/Error/Info text roles and validate all semantic text pairs against 4.5:1 WCAG AA. Inventory and inspection remain read-only by default; no status style implies that a driver has been changed. Keyboard-only and 200% scaling remain release-level manual checks.

## UI/UX 2026 convergence

See [UI_UX_2026_CONVERGENCE.md](UI_UX_2026_CONVERGENCE.md) for shared tokens, accessibility targets, responsive behavior and motion budgets. The read-only product boundary remains authoritative.

## Anatidae desktop visual refinement

The workbench uses the shared 5 px white-blue-red identity band and theme-aware data surfaces. Device inventory rows may use subtle alternating surfaces for scanability, but selected rows and status text must remain readable. The visual layer must not imply installation, modification or certification: inspection stays read-only.

## Technical Atlas adapter

The shared [Ivan-VHS Technical Atlas Visual System](https://github.com/Ivan-VHS/DAK/blob/main/docs/TECHNICAL_ATLAS_VISUAL_SYSTEM_V1.md) supplies the grid, semantic state colors, opaque surfaces, monospace metadata and accessible focus rules. OPlague intentionally keeps one fixed high-contrast dark palette; historical light/dark/amber preference names normalize to that same palette for backward compatibility. The Slint desktop surface and Tk workbench share the same visual hierarchy. No presentation state may imply installation, modification or compatibility certification.
