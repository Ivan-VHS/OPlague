# OPlague Native Control Center

The Control Center is an application-owned module catalogue, not a browser
dashboard. Its source of truth is `catalog.json`; validation resolves every
catalogue entry against the repository and checks the native entry points.

## Application entry points

- Packaged Windows workbench: `oplague_app.py` → `oplage_app.py`.
- Compiled Rust/Slint desktop: `apps/desktop/src/main.rs` with
  `apps/desktop/ui/app.slint`.
- CLI: `tools/oplague_cli.py`.

## Validate the catalogue

```sh
python control-center/validate.py
```

The catalogue is read-only documentation/navigation data. It does not execute
system commands, modify drivers, or bypass the existing host authorization
boundary. No HTTP server, browser launch, HTML/CSS/JavaScript UI or WebView is
used.
