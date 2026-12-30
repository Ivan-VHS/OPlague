# OPlague Native Design System

**One visual language, implemented inside the native application cores.**

The repository keeps semantic design data and native theme adapters. Browser
stylesheets are not part of the product.

## Native sources

- `ivhs-color-system-v1.json`: semantic palette and status roles.
- `native-application-2026.tokens.json`: spacing, surfaces, motion,
  typography fallbacks, icon geometry, accessibility and rendering guidance.
- `typography-v1.json`: font register.
- `typography-v1.qss`: optional Qt Widgets typography adapter.
- `sovereign/sovereign.qss`: optional native Qt Widgets theme.
- `ui_theme.py`: native Tk/ttk palette and widget theming for the packaged
  Python workbench.
- `apps/desktop/ui/app.slint`: compiled Slint appearance for the Rust desktop.

## Product interaction rules

1. Use semantic surfaces, text, borders, accents, selection and focus roles.
2. Keep hardware states distinct: healthy, warning, unavailable and error must
   not rely on color alone.
3. Preserve visible keyboard focus, accessible names and reduced-motion
   behavior.
4. Do not recolor hardware evidence, signatures, measurements or imported
   user-authored data for decorative consistency.
5. Build controls in the owning Tk or Slint component tree; do not add HTML,
   CSS, JavaScript, WebView or browser runtime dependencies.
6. Treat design documents as contracts, not evidence that a feature is
   implemented. A feature is complete only when it is connected to its native
   model and covered by tests.

## Validation

Run the repository's UI, palette and accessibility checks before changing
shared tokens. When Qt is available, validate its optional QSS adapter in the
native desktop host. Tk uses the Python palette directly.
