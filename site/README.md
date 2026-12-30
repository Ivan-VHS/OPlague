# OPlague — Device and Driver Workbench

OPlague is a native Windows device and driver inspection workbench. It
collects Plug and Play identity, inspects bounded INF/ZIP/UDRV packages,
records evidence, compares exact hardware identifiers and prepares
operator-reviewed change plans.

## Native application

The packaged workbench is launched with `python oplague_app.py`. It uses
Python/Tk for native desktop controls and loads the inspection, evidence,
report, theme, motion and budget modules in-process. The separately compiled
Rust/Slint desktop is built with `cargo build -p oplague-desktop`.

## Safety boundaries

Inspection is non-mutating by default. Device and Driver Store changes require
an explicit target, an expiring plan, typed confirmation, an already elevated
Windows session, signature/integrity checks and post-change verification.
The application does not execute imported package payloads, load inspected
DLLs or perform firmware writes.

## Source of truth

See [README](../README.md), [Architecture](../docs/ARCHITECTURE.md),
[Native UI Contract](../docs/NATIVE_UI_CONTRACT.md) and
[Control Center](../control-center/README.md).

This file is a product and search reference, not an HTML site. OPlague ships
native desktop applications and documentation; no browser application or
WebView is required.
