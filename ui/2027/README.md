# OPlague Native Workbench UI

The standalone browser preview has been retired. The supported application
interfaces are compiled or interpreted by native desktop runtimes.

## Packaged workbench

- Entry point: `oplague_app.py`
- Main window and workflow integration: `oplage_app.py`
- Theme: `ui_theme.py` and `tools/ui_theme.py`
- Motion/accessibility helpers: `ui_motion.py`
- Budget planner: `budget_planner.py`

The Tk/ttk component tree owns navigation, device inventory, package inspection,
evidence, transaction review and local utility windows. No browser or WebView
is involved.

## Compiled desktop

- Cargo package: `apps/desktop/Cargo.toml`
- Host/event integration: `apps/desktop/src/main.rs`
- Compiled UI: `apps/desktop/ui/app.slint`

The Slint UI is compiled into the Rust desktop application; it is not loaded
from a web document.

## Native UI rules

- Keep device/driver operations behind the existing typed transaction
  boundary. Presentation code never grants privilege or bypasses approval.
- Keep hardware and package semantics in the domain modules.
- Maintain accessible labels, keyboard focus, resizable layouts and explicit
  unavailable/error states.
- Preserve read-only inspection as the default. Do not invent adapter data to
  fill a native panel.
- Do not add HTML, CSS, JavaScript, WebView or browser presentation layers.

## Build and verification

```sh
python -m compileall -q oplague_app.py oplage_app.py tests
python -m unittest discover -s tests -v
cargo fmt --all -- --check
cargo test --workspace
cargo clippy --workspace --all-targets -- -D warnings
cargo build -p oplague-desktop
```
