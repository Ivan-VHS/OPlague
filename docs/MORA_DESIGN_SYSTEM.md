# Mora Revival · OPlague

OPlague is a read-only hardware and driver inspection workbench. Its native Tk/ttk shell uses the shared DAK/Mora graphite-and-gold identity: near-black workspace, graphite panels, white and silver content, gold primary action/focus, and semantic coral for critical states. Device state, package provenance, signature status and compatibility evidence remain labelled as text and are never encoded by brand colour alone.

## Semantic palette

| Token | Value | Role |
|---|---|---|
| Workspace | `#050505` | Main canvas |
| Surface | `#101010` | Reports and editors |
| Elevated | `#181818` | Secondary panels |
| Main text | `#FFFFFF` | Primary content |
| Supporting text | `#E5E5E5` | Secondary copy |
| Muted | `#A6A6A6` | Metadata |
| Brand | `#FFD700` | Primary actions |
| Hover / focus | `#FFE45C` | Interaction feedback |
| On brand | `#080808` | Text on gold |
| Critical | `#C43A45` | Dangerous / destructive states |
| Border | `#3A3A3A` | Panel boundaries |
| Selection | `#3A3100` | Selected content |

## Composition

- Keep device inventory, package inspection, metrics, compatibility dry-run and reports clearly separated.
- Use a compact but comfortable header and a broad resizable workspace; report panes stay opaque and scrollable.
- Use the 4/8/12/16/24/32/48 px spacing scale, a 44 px interaction baseline and visible keyboard focus.
- Use system sans-serif for controls and monospace for hashes, hardware IDs, JSON and diagnostic output.
- Gold denotes primary actions and selection only; keep status/error semantics independent.

## Product boundaries

Inventory and package inspection remain read-only. Package checks inspect bounded metadata and hashes; they do not execute archive content. Compatibility output remains a candidate plan, not a safety verdict. No driver installation, firmware flashing or hidden device mutation is introduced. Existing DPI, keyboard, Reduce Motion and Eco behavior remains authoritative.


## Retro-Future Luxury UI v1

OPlague adopts [Retro-Future Luxury UI Standard v1](RETRO_FUTURE_LUXURY_UI_STANDARD_V1.md) as a presentation extension. Graphite, brushed metal and smoked-glass accents frame the read-only evidence workspace. The existing single `dak` palette and semantic status colors remain unchanged; `MATERIAL_TOKENS` adds frame, edge and opaque/glass material values without redefining brand actions.

The canonical Slint desktop source is `apps/desktop/ui/app.slint`; its build entry is `apps/desktop/build.rs`. The Tk/ttk tooling continues to use `ui_theme.py`. The styling must not alter hardware permissions or imply installation, loading, writing or a completed scan.
