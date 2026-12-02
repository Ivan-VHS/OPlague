# Anatidae Desktop Design System — OPlague

**Status:** implemented Tk theme baseline and responsive Metric Lab inputs; full evidence-inspector orchestration, locale completion and physical 8K regression remain future acceptance work. This specification is the authoritative white-blue-red UI contract for OPlague.

## 1. Design intent

OPlague is a Windows-first, read-only hardware and driver-package workbench. Its UI must make evidence and limits more prominent than recommendations. A candidate match is not a compatibility verdict, a hash is not vendor authenticity, and package inspection is not driver installation. Device inventory, Package Inspector, Metric Lab and Compatibility/Dry-run remain separate workflows.

## 2. White-blue-red tokens

| Semantic token | Light theme | Dark theme |
|---|---|---|
| Workspace | \`#F4F8FD\` | \`#071A2D\` |
| Surface / editor | \`#FFFFFF\` | \`#0F2A45\` |
| Elevated surface | \`#EAF1FA\` | \`#173A5E\` |
| Primary text | \`#122C45\` | \`#E8EDF2\` |
| Secondary text | \`#314B66\` | \`#D0DCE8\` |
| Muted text | \`#4D6177\` | \`#B3C4D6\` |
| Primary blue | \`#004E98\` | \`#70A5FF\` |
| Blue hover | \`#1A5FDB\` | \`#8AB6FF\` |
| Action / danger red | \`#B5122D\` | \`#FF7B86\` |
| Red hover | \`#9C1026\` | \`#FF9AA2\` |
| Border | \`#CAD8E8\` | \`#31516F\` |
| Focus | \`#1A5FDB\` | \`#8AB6FF\` |
| Selection | \`#D9E8FF\` | \`#244F82\` |

No unrelated green, yellow, violet or teal accent is introduced. State is conveyed with an icon/word and supporting color, never hue alone. Body text targets 7:1 contrast; action labels target at least 4.5:1. Imported vendor strings, PnP identifiers, JSON keys, hashes and machine-readable codes remain unchanged.

## 3. Controls and typography

- Primary inspect/compare actions use blue fill; secondary actions remain white/surface with blue text; any irreversible-danger presentation uses red. The product itself still exposes no driver installation/removal controls.
- Ttk buttons use generous padding and clear focus styling. Prefer 44px interactive height; table rows use a larger touch-friendly row height and remain independently scrollable.
- Segoe UI is used for UI text. Consolas is reserved for machine-readable evidence and diagnostic JSON.
- Use an 8pt spacing rhythm. On narrow windows, Metric Lab input groups stack into two or one columns rather than becoming tiny side-by-side editors.
- Theme switching repaints ttk widgets, ScrolledText/Text content, Listbox and menus together.

## 4. Adaptive layout and HiDPI

The app requests Per-Monitor V2 DPI awareness before constructing Tk. Inventory, reports and compatibility outputs use expanding table/text areas; Metric Lab recalculates its 3/2/1-column input layout from the available width. Keep hardware IDs and hashes selectable and horizontally scrollable rather than clipping or truncating evidence.

The 8K target is logical-size preservation, not physical-pixel density inflation. At 7680×4320, use Windows scaling and additional inspector space; never shrink text to fill a wide panel. Real hardware at multiple scale factors still needs visual regression before 8K certification.

## 5. Materials, motion and accessibility

Tk uses the \`clam\` theme for stable semantic colors and spacing; the Windows title frame remains native. Surfaces are opaque, layered and readable. Mica/Acrylic and animated glass effects are not claimed. The interface is motion-light by default and has no perpetual or auto-playing animation.

Keyboard traversal, visible focus, meaningful tab labels, table selection, selectable report text and explicit validation messages are required. Safety notices remain visible: metadata-only inspection, bounded archive reads, exact-ID matching and pseudonymized-but-linkable snapshots.

## 6. Platform implementation ledger

| Area | Current implementation |
|---|---|
| Theme | \`tools/ui_theme.py\`: shared white-blue-red light/dark token maps, ttk styling and Text/Listbox/Menu repaint |
| Persistence | Versioned theme preference under the user's application config directory |
| Theme control | Header Light/Dark toggle |
| Responsive layout | Metric Lab inputs reflow between 3, 2 and 1 columns |
| DPI | Per-monitor DPI awareness requested before Tk initialization |
| Domain invariants | Read-only device inventory and package inspection behavior remains unchanged |
| Not claimed | Driver deployment, Mica/Acrylic, CSS container queries, full locale parity or certified 8K screenshots |

## 7. Visual review capture plan

Capture both themes while the app is running; Device Inventory with selected rows; Package Inspector summary and detailed evidence; Metric Lab at three-column and stacked widths; Compatibility/Dry-run candidate details; visible focus; and 8K/HiDPI layout at OS scaling. Illustrations and SVG mockups must not be presented as live application screenshots.

## 8. Release checklist

- [ ] Existing System/Light/Dark theme behavior remains compatible.
- [ ] Theme choice survives restart and the environment override works.
- [ ] Semantic palette and WCAG contrast tests pass.
- [ ] Metric Lab reflows without clipped or undersized editors.
- [ ] Tables preserve full hardware IDs and report content.
- [ ] Focus and keyboard navigation remain visible.
- [ ] No driver installation, removal, enable/disable, signing or firmware action is added.
- [ ] Real-device 8K and multi-monitor screenshots are captured before certification.


## 9. Anatidae identity grammar — lexical and visual expansion

### 9.1 Design intent

The supplied Anatidae word family is a design vocabulary for approachability, recognition, movement and coherent surfaces. It is **not** an instruction to turn technical software into a children's product. Do not scatter duck illustrations, quack jokes or diminutive words through command names, diagnostics, settings, reports or safety notices. Product copy stays precise and professional.

### 9.2 Consolidated lexical matrix

Repeated forms are normalized; spelling variants are retained here as creative source terms rather than duplicated interface labels.

| Design role | Source vocabulary | Product interpretation |
|---|---|---|
| First contact and guidance | Утёнок, Утёныш, Утеныш, Уточёнок, Утёночек, Утеночек, Утёнушка, Утюша, Утя, Утюня, Утюняш, Утюняшка, Утяшка, Кряквёнок, Крякушонок, Крякалыш, Птенчик, Птенец, Птеныш, Пухляш, Пушистик, Пернатик, Крылыш, Водоплавчик | Welcoming first-run flow, plain-language empty states, clear defaults, progressive disclosure and compact help |
| Product identity and recognition | Утка, Уточка, Крякуша, Кряква, Кряквашка, Птица, Пташка, Пернатая, Крылатая | A recognizable abstract brand mark and consistent navigation language; never a mascot-heavy UI |
| Shape, surface and motion | Пуховичок, Пёрышко, Лапчатая, Прудовая, Озерная, Водоплавающая, Водяная птица | Softly layered surfaces, fine feather-like separators, stable touch targets, subtle waterline/ripple cues and responsive flow |
| Experimental vocabulary only | Крякозябра, Крякальщица | Internal creative references only; do not expose them as production feature names or status labels |

### 9.3 Shared visual grammar

- **Water:** use calm, continuous page-to-panel hierarchy and subtle progress/wave cues. Water is a compositional metaphor, not a translucent effect.
- **Plumage:** use restrained fine-line dividers, compact grouped metadata and consistent icon strokes. Never add noisy feather textures behind text or data.
- **Wing:** use directional alignment, clear action grouping and predictable focus travel. Do not use decorative flight animations.
- **Webbed-foot tactility:** preserve generous hit targets, stable controls and visible pressed/focused states.
- **Young-bird vocabulary:** translate it into a first-run/quick-start experience, progressive disclosure and helpful empty states—not infantilized copy.
- **Pond and lake:** retain the established semantic white/blue/red palette and opaque light/dark surfaces. No teal, amber, green or violet accent palette is introduced by this metaphor.
- Keep the shared 8pt spacing rhythm, 44 logical px preferred action targets, readable text measure, keyboard operation and reduced-motion behavior.

### 9.4 Cross-product expression

The shared identity is deliberately quiet; each product expresses it through its own work:

- **Pytyliki:** contained instrument panels, stable measurement surfaces and clearly separated processor, source-review and DSP workbenches.
- **Reaper Studio:** a source-first flow surface, directional command grouping and inspectable output/debug panes that never displace the editor.
- **OPlague:** layered evidence from concise summary to exact identifiers and package details; provenance and read-only boundaries remain more visible than decorative status.
- **VentuSample:** rhythmic grid and phrase-oriented grouping, with waveform/sample-chop cues and deterministic progress. Do not imply live playback, real-time rendering or hardware monitoring that the application does not provide.

### 9.5 Acceptance

- The brand is recognizable without a cartoon duck or a background illustration.
- The lexical source remains a design metaphor; all production labels stay technically meaningful.
- Existing light/dark tokens, accessibility, safety limits, data contracts and keyboard behavior remain authoritative.
- Motion is state-led, nonessential and disabled or minimized under reduced-motion settings.
- A visual refresh cannot promote a planned capability to implemented status.


### OPlague application profile
Express the metaphor as layered evidence, not as a driver recommendation engine: summary first, exact hardware IDs and package provenance next, expanded INF/archive detail on demand. Keep inventory, package inspection, Metric Lab and compatibility dry-run as separate workbenches. The read-only boundary must remain explicit at every point where a user could mistake a candidate for a verdict or installation action.
