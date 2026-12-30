# OPlague Native UI Contract v1

**Status:** implemented native application surfaces; browser presentation retired.

## Application ownership

OPlague owns its operator workflow and native application surfaces. The
supported Windows package is the Python/Tk workbench:

- Package entry: `oplague_app.py`
- Application implementation: `oplage_app.py`
- Appearance and DPI: `ui_theme.py`, `tools/ui_theme.py`
- Motion and reduced-motion behavior: `ui_motion.py`
- Local budget planner: `budget_planner.py`
- Control Center catalogue: `control-center/catalog.json`

The separately compiled Rust/Slint desktop is a native host:

- Cargo package: `apps/desktop/Cargo.toml`
- Build integration: `apps/desktop/build.rs`
- Host/event binding: `apps/desktop/src/main.rs`
- Compiled window: `apps/desktop/ui/app.slint`

Both surfaces are built into or loaded by their native application process.
Neither launches a browser or relies on a WebView.

## Runtime rules

1. Product UI components, state, events, keyboard navigation and accessibility
   belong to the native Tk or Slint component tree.
2. Domain and device/driver operations stay in their existing Python/Rust
   service modules. A UI event is not authorization to perform a host change.
3. Read-only inventory and package inspection remain separate from the
   privileged transaction broker. Typed confirmation and host privilege
   checks remain mandatory.
4. Long-running discovery and package operations must not block the UI event
   loop. Show bounded progress, cancellation where supported and explicit
   errors.
5. Themes use Python semantic palettes, Slint-native values, versioned JSON
   tokens and optional native Qt QSS adapters. CSS is not a product theme
   format.
6. Do not add HTML, CSS, JavaScript, browser DOM, local HTTP UI servers,
   WebView, Node frontend packages or static browser application folders.

## Preserved non-UI protocols

OPL can still demonstrate bounded HTTP and JSON API behavior. Its example is
headless and loopback-only; it serves JSON routes, not browser pages or static
assets. API protocols are not a replacement UI runtime.

OPLAG remains a static manifest/inventory language. It records source
ownership and capabilities; it does not render or execute a UI. Neither OPL
nor OPLAG becomes a general-purpose screen-description language.

## Verification

```sh
python tools/native_surface_gate.py
python control-center/validate.py
python -m compileall -q oplague_app.py oplage_app.py tests
python -m unittest discover -s tests -v
python -m oplague.lang web-check examples/web/hello.opl
cargo fmt --all -- --check
cargo test --workspace
cargo clippy --workspace --all-targets -- -D warnings
cargo build -p oplague-desktop
```

The gate blocks tracked HTML/CSS/JavaScript application files. JavaScript
modules used only for CI/test tooling are not part of the application runtime
and remain subject to their own test gates.
