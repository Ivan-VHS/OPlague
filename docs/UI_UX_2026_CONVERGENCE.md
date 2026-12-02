# UI/UX 2026 — OPlague convergence

**Product:** OPlague · **Shell:** Native Tk/ttk · **Visual system:** Mora Revival

OPlague is an evidence-led hardware and driver inspection workbench, not an installer. Mora provides the modern graphite shell, restrained gold action/focus language, high-contrast type and consistent panel geometry. Device state, signature results, compatibility evidence and destructive risk remain explicit semantic data.

## Semantic palette

| Token | Value | Role |
|---|---|---|
| bg | #050505 | Workspace |
| surface | #101010 | Panels / editors |
| elevated | #181818 | Secondary surfaces |
| fg | #FFFFFF | Primary text |
| secondary | #E5E5E5 | Supporting copy |
| muted | #A6A6A6 | Metadata |
| brand | #FFD700 | Primary action |
| focus | #FFE45C | Keyboard focus |
| on_brand | #080808 | Text on gold |
| red | #C43A45 | Critical / destructive state |
| border | #3A3A3A | Panel boundary |

## Hierarchy and density

- Separate device inventory, package inspection, metric comparison, compatibility dry-run and reports.
- Keep visible column headings, explicit metadata and sortable/resizable device tables.
- Use 4/8/12/16/24/32/48 px spacing, 44 px interaction targets and 2 px focus indication.
- Use monospace text for hashes, hardware IDs, JSON and diagnostic output.
- Reflow metric input panels instead of shrinking text or hiding controls.

## Accessibility and motion

Target 4.5:1 normal-text contrast, 3:1 focus contrast and 7:1 primary copy where practical. Status and compatibility are never communicated by colour alone. Preserve keyboard traversal, DPI awareness and text zoom. Reduced Motion overrides Expressive Motion; Eco suppresses nonessential visual work. Motion remains separate from inventory and file analysis.

## Safety boundaries

Inventory and package analysis stay read-only; archive contents are not executed. Compatibility comparisons use exact hardware IDs and are not represented as a safety verdict. Do not add driver installation, firmware flashing or hidden device mutation as visual affordances. Manual monitor and assistive-technology review remains a release acceptance item.
