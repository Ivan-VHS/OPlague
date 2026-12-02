# OPlague UI/UX

| Surface | Interaction |
|---|---|
| Inventory | read-only refresh; visible status |
| Package inspector | metadata, hashes, limits; no extraction |
| Metric Lab | JSON profiles; rejects invalid dimensions |
| Compatibility dry-run | exact ID candidates; manual review |
| Reports | scrollable, copyable, explicit export |
| Settings | versioned local theme preference |

Theme: one fixed DAK palette with legacy preferences normalized on application. Keep tables resizable, data surfaces opaque, keyboard focus visible and status text explicit. Live PnP is Windows-only; saved-file analysis is portable.

## 40026 Codex

The normative six-cycle engineering contract is maintained in [OPlague UI/UX Profile — Stage 0.5](UI_UX_PROFILE_STAGE_0_5.md). The fixed palette exposes distinct Success/Warning/Error/Info text roles and validates all semantic text pairs against 4.5:1 WCAG AA. Inventory and inspection remain read-only by default; no status style implies that a driver has been changed. Keyboard-only and 200% scaling remain release-level manual checks.

## UI/UX 2026 convergence

See [UI_UX_2026_CONVERGENCE.md](UI_UX_2026_CONVERGENCE.md) for shared tokens, accessibility targets, responsive behavior and motion budgets. The read-only product boundary remains authoritative.

## Architecture and decomposition contract

### Layer ownership

- **View:** Tk widgets, tables, forms, dialogs and visible inspection state. It renders a view state and emits user intent.
- **Controller:** coordinates refresh, file selection, batch inspection, compatibility preview and export. It owns command state and prevents duplicate in-flight actions.
- **Domain services:** package parsing, archive validation, hashing, signature inspection, device inventory and compatibility analysis. These return structured results and must not import Tkinter.
- **Persistence / export adapters:** own versioned local settings and explicit report export. No implicit network upload or background system mutation.

The composition root wires controllers to existing service modules. Do not create a second copy of a service that already exists under \`tools/\`.

### Current structural pressure

## Anatidae visual grammar

The product uses the shared lexical/visual system in [ANATIDAE_DESKTOP_DESIGN_SYSTEM.md](ANATIDAE_DESKTOP_DESIGN_SYSTEM.md): calm surfaces, layered evidence, restrained plumage-like separators and fluid responsive layout. The metaphor never changes the read-only product boundary, turns candidate matches into recommendations, or replaces textual evidence with color.

## Related repositories

Move remaining domain-only operations behind the existing tools/service boundary in focused changes. Preserve the public import surface for \`inspect_package\`, \`parse_inf_text\` and \`list_pnp_devices\` while tests and callers migrate; the correctly spelled \`oplague_app.py\` entry point remains a compatibility shim until the import graph proves it can be retired safely.

### State and command flow

Use explicit inspection snapshots rather than allowing widgets to read and mutate service internals. Refresh, inspect, compare, dry-run and export are separate commands with separate progress and failure states. Batch results remain bounded and selectable; cancellation must not publish partial results as a successful full inspection.

### Safety boundary

- Inventory and package analysis remain read-only.
- Driver compatibility output is a candidate plan, never an installation authorization.
- No GUI path installs drivers, modifies firmware, changes the registry or disables system protections.
- Package contents stay local unless the user explicitly exports a report.
- PowerShell, file and archive operations retain fixed commands, size limits, path validation and timeouts.

### Verification

- Pure service tests for malformed INF data, hostile ZIP paths, duplicate entries, size limits and parser boundaries.
- Controller tests for duplicate actions, cancellation and failure presentation.
- Tk interaction tests for keyboard-only use, table sorting, focus and 200% scaling.
- Windows smoke tests for live PnP; portable file-inspection tests remain runnable without Windows.
