# Native UI migration — OPlague

**Branch:** `native-ui/migration-20261228`  
**Inventory:** 6 HTML, 13 CSS, 12 JavaScript files.

## HTML entry points

- `PROJECT_ATLAS.html`
- `control-center/index.html`
- `docs/resource-allocation-500-uah.html`
- `examples/web/public/index.html`
- `mini-apps/index.html`
- `site/index.html`

## Native destination

- **Rust 2024 + Slint:** the existing `apps/desktop/` is the primary native GUI and already calls `oplague-core`, `oplague-hardware` and `oplague-manager`.
- **Device inventory and driver workflows:** keep all discovery read-only by default. Any state-changing operation stays behind the existing explicit confirmation/elevation policy and post-change verification.
- **OPL web example:** this demonstrates the OPL web application model; it must be ported as a native Rust/Slint example only if its server/API lesson and request/response contract can be preserved. It is not equivalent to a static mock screen.
- **Atlas/site/docs:** move text and structured data to Markdown/JSON; convert static design previews to image/vector assets.

## Acceptance criteria

Rust lint and test gates remain enabled; no unsafe code is introduced into the app layer; platform-unavailable adapters report an explicit status instead of fabricated device data. Do not introduce WebView/HTML rendering into the desktop app.

**Status:** native GUI target verified; web example and publication surfaces remain legacy until behavior-preserving replacements pass CI.
