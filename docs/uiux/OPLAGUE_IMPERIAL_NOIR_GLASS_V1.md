# OPlague — Imperial Noir / IVHS 2027

**Status:** current product visual contract  
**Scope:** OPlague native Tk Workbench, compiled Slint desktop, catalogues, evidence tables, inspectors, profiles, package surfaces, settings, reports and real dialogs.  
**Visual authority:** shared Obsidian / Carbon / Graphite / Chalk / Signal Yellow tokens.  
**Behavioral authority:** OPlague's existing inspection, evidence and approved-change contracts remain unchanged.

## 1. Shared visual tokens

| Role | Token | Value |
|---|---|---|
| Canvas | Obsidian | `#050505` |
| Main surface | Carbon | `#101010` |
| Raised surface | Graphite | `#181818` |
| Active surface | Graphite Active | `#242424` |
| Primary text | Chalk | `#F7F7F5` |
| Secondary text | Ash | `#D7D7D2` |
| Muted text | Smoke | `#A2A29C` |
| Divider | Iron | `#343434` |
| Primary action / focus | Signal Yellow | `#FFE600` |
| Hover / focus halo | Soft Signal | `#FFF29A` |

The product remains a precise evidence-inspection station. Its visual identity now shares the Ivan-VHS workbench frame. It does not use blur or decorative materials behind dense device, package or evidence data.

## 2. Semantic state colors

Shared brand colors do not replace domain states. Preserve the app's existing success, warning, error and information roles, with text labels and icon/shape cues in addition to color. Never recolor device identity, hardware facts, compatibility results, evidence provenance or measured values to match the brand accent.

All text-bearing pairs must meet WCAG AA 4.5:1; focus boundaries must meet 3:1 on the actual surface. Signal Yellow is used for active navigation, selected controls, primary inspection actions and focus—not as a generic meaning for "healthy".

## 3. Surface hierarchy

| Level | Surface | Treatment |
|---|---|---|
| 0 | Canvas | Solid Obsidian; no texture behind precision data |
| 1 | Shell / navigation | Carbon with thin Iron separators and a clear active row |
| 2 | Work areas / data | Opaque Graphite panels, legible text, aligned headers and scannable rows |
| 3 | Dialogs / transient overlays | Same tokens, restrained elevation and explicit focus boundary |

Cards use a consistent 12px radius; controls use a 9–10px radius; separators are graphite rather than bright white. Preserve the existing minimum 44px interactive target and visible keyboard focus.

## 4. Complete working-surface map

- **Tk Workbench:** overview, device inventory, driver inspection, evidence, reports, diagnostics, profile and package workflows, settings, native menus, dialogs, inspectors and local activity records.
- **Slint desktop:** persistent app header, nine navigation sections, overview and health summary, topology, packages, latency, snapshots/recovery, warnings, activity journal, right inspector and footer status.
- **Public product surface:** same global identity tokens and accessible focus, with its own editorial composition.
- **Catalogues:** search and filter controls remain distinct from item state; status, category, source and action remain separate information fields.
- **Settings:** appearance and accessibility options inherit the same component dimensions, surfaces and selected states; dangerous actions remain visually separate.

## 5. Behavior and motion boundaries

Inspection remains non-mutating. Driver install/remove/enable/disable operations remain a separate, explicitly approved lifecycle path with exact target checks and verification. Styling must never make an inventory row look like an install command or make a pending/unavailable adapter appear healthy.

Reuse bounded motion and reduced-motion preferences already present in OPlague. Animate only presentation properties. Never couple motion to inventory collection, parsing, hashing, evidence ordering, hardware access or device lifecycle.

## 6. Qualification

The Python theme tests, contrast checks and existing smoke tests must pass after token changes. The Rust/Slint build must compile the real `apps/desktop/ui/app.slint`. Manual Windows Mica, multi-monitor DPI, screen-reader, keyboard-only and 200% scaling review remains a platform qualification task until recorded on the target build.
