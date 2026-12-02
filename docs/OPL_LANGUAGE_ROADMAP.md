# OPL Language Evolution Roadmap

**Principle:** grow the language by verified domain capabilities, not by adding general-purpose scripting features.

| Stage | Capability | Exit evidence |
|---|---|---|
| 0 — OPL v1 foundation | Lexer, grammar, AST, diagnostics, typed IR, bounded runtime, CLI and JSON/INI/INF/UDRV/PE/DLL inspection | End-to-end fixtures, type/path/resource tests, CI and versioned language reference |
| 1 — PE structural semantics | DLL dependency graph, delay-load metadata, relocation and resource-directory inspection; v1 already reads static imports/exports | Synthetic PE fixtures, malformed-directory fuzz corpus, deterministic graph tests |
| 2 — Driver package semantics | INF section/model/service metadata, catalog references, architecture/OS decoration analysis, UDRV package graph | Golden INF/UDRV fixtures and explicit evidence provenance |
| 3 — Configuration language | Versioned OPL profile imports, config-schema declarations, typed configuration diffs and migrations as pure plans | Schema conformance tests; no host configuration writes |
| 4 — Analysis modules | Reusable, versioned, capability-limited OPL modules and standard library namespaces | Module resolution is workspace-confined and deterministic; no dynamic host-code loading |
| 5 — Tooling | Formatter, source map, diagnostics JSON, editor support and language-server protocol | Parser/formatter round-trip suite and editor integration tests |
| 6 — Native backend | Rust/Pytyliki implementation of the stable OPL IR and inspection adapters | Cross-backend conformance suite against the reference semantics |

## Explicitly excluded

- Driver/DLL installation, loading, execution, hot-patching or runtime injection.
- Registry, firmware, service or live device mutation.
- Unrestricted filesystem, shell, network or host-library access.
- Automatic malware verdicts or driver compatibility certification.

## Release policy

Each language revision increments the grammar/IR compatibility version when semantics change. Artifact adapters and report schemas are independently versioned. A backend cannot claim conformance until it passes the same parser, type, execution, safety and deterministic-output suite.
