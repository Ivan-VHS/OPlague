# OPlague Native Application Catalog

The former browser Field Kit and static Workbench preview have been retired.
The catalog is now documentation for modules embedded in the native
applications; it does not start an HTTP server.

## Packaged Windows workbench

Launch:

```sh
python oplague_app.py
```

The package entry point delegates to `oplage_app.py`. The main Tk/ttk window
loads the native inventory, package inspection, evidence, report, transaction
planning, budget, theme and motion modules directly in the process.

## Compiled Rust/Slint desktop

Build from the repository root:

```sh
cargo build -p oplague-desktop
cargo test --workspace
```

The UI is compiled from `apps/desktop/ui/app.slint` and loaded through
`apps/desktop/src/main.rs`. It is a native desktop surface, not a WebView.

## Domain and CLI modules

| Module | Native source | Responsibility |
|---|---|---|
| Device inventory | `src/inventory/`, `tools/pnp_inventory.py` | Read-only device facts |
| Driver package inspector | `tools/udrv_inspector.py`, `oplage_app.py` | Bounded INF/ZIP inspection |
| Evidence Case | `tools/evidence_case.py` | Local evidence records |
| OPL | `oplague/lang/` | Bounded inspection plans |
| Budget planner | `budget_planner.py` | Native Tk allocation window |
| Control Center | `control-center/catalog.json` | Validated module catalogue |

No browser launch, local HTTP server, HTML, CSS, JavaScript or WebView is
required for any application workflow.
