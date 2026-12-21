# OPlague — Getting Started

A beginner's guide to safe device inventory and driver-package inspection.

## 1. What OPlague does

OPlague collects local hardware metadata, inspects selected driver-package files, compares normalized hardware identifiers, and produces source-attributed evidence. Its inspection path is **read-only**. It does not install, remove, enable, disable, or load drivers; execute package payloads; flash firmware; or certify that a driver is safe or compatible.

Live Plug-and-Play inventory is Windows-specific. Offline package and saved-report workflows are available on supported hosts.

## 2. Requirements

- Python 3.10+ for the Python Workbench and tools.
- Rust 1.85+ and Cargo for the Rust workspace.
- Windows for live Plug-and-Play device collection.

## 3. Start the Python Workbench

From the repository root:

```sh
python oplague_app.py
```

Use it to inspect the supported local device and package metadata. Treat imported packages as untrusted input; the parser applies input and resource limits.

## 4. Inspect a package

For a UDRV package, run:

```sh
python tools/udrv_inspector.py path/to/package.udrv --json
```

Review the input path, parser warnings, signature metadata, hashes, and unknown fields. A matching hardware ID is a candidate for manual review—not a complete compatibility decision. A hash identifies bytes but is not a publisher signature.

## 5. Try the OPL example

Check an inspection plan before running it:

```sh
python -m oplague.lang check examples/config-audit.opl
python -m oplague.lang run examples/config-audit.opl
```

OPL plans are typed, bounded, and workspace-confined. They are not general-purpose host-code execution.

## 6. Run tests and build the Rust workspace

Python tests:

```sh
python -m unittest discover -s tests -v
```

Rust workspace:

```sh
cargo build --workspace
cargo test --workspace
cargo run -p oplague-desktop
```

The Slint desktop is a separate Rust application surface; do not assume that every Python inspection path is already exposed there.

## 7. Read next

Start with [Documentation index](docs/README.md), [Architecture](docs/ARCHITECTURE.md), [Feature matrix](docs/FEATURES.md), [UDRV v1 format](docs/UDRV_FORMAT_V1.md), and [OPL language](docs/OPL_LANGUAGE_V1.md).

## First contribution checklist

Keep package parsing bounded, preserve provenance in reports, add tests for malformed inputs, and never turn an inspection workflow into an implicit driver installation or execution path.
