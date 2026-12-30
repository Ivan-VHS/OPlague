# OPlague Framework Stack v1

**Status:** implementation slice on feature/oplag-framework-stack-v1.  
**Contract:** oplague.frameworks.v1.  
**Safety profile:** local-first, bounded, read-only device/package evidence.

The labels below are retained exactly as supplied. They are project identifiers, not claimed industry-standard acronyms. Their responsibilities are the OPlague project definitions established here.

| Framework | Implemented responsibility | Primary owner |
|---|---|---|
| Height GG | Build a bounded hardware inventory summary from already-collected observations | C# |
| Retriver | Retrieve evidence from a caller-supplied in-memory collection; no implicit disk/network search | C# |
| SOBA | Validate observation provenance, schema, source and payload bounds | C# / Pytyliki |
| Pen7 | Enforce the read-only action allowlist and reject unsafe/unknown actions | Reaper / C# |
| Utilai Viop | Validate identifiers, digest syntax, limits and scalar measurements | C# / Pytyliki |
| HGP | Construct exact normalized hardware-ID candidate edges | C# / C++ |
| GFAR | Build and verify a deterministic SHA-256-linked evidence audit chain | C# / SQL |
| Ne Te Ne Tam | Normalize source-attributed telemetry while retaining unknown values | C# |
| Junior Podsystems | Register subsystem capabilities and aggregate readiness without activating them | C# |

## Language ownership

- **Reaper (.rpr):** canonical OPlague policy/workflow language; it owns typed admission semantics and the Pen7 policy entry point.
- **C# / .NET 8:** managed adapter/reference composition for .NET callers and cross-language conformance tests. It does not replace the Reaper runtime or make C# the canonical workflow language.
- **Pytyliki (C11 ABI surface):** small, fixed-width native validation primitives. Callers choose the library explicitly and verify ABI/version/struct size before use.
- **C++20:** native exact-ID graph and bounded evidence helpers. No OS/device calls are performed by the framework library.
- **PHP 8.2+:** offline JSON evidence import, validation and summary rendering. No network access, file writes or driver actions.
- **PostgreSQL 15+:** optional local evidence ledger with append-only entry enforcement. SQL is not required to run the desktop workbench.

## Pipeline

caller-supplied snapshot -> SOBA -> Utilai Viop -> Pen7 -> Height GG / HGP / Ne Te Ne Tam -> GFAR -> explicit report export

Retriver operates only over a supplied finite evidence set. Junior Podsystems reports declared capability/readiness metadata; it does not load plugins or start services.

## Non-negotiable invariants

1. No framework installs, removes, enables, disables or loads drivers; writes firmware/registers; edits the registry; executes package payloads; or extracts-and-runs archives.
2. A hardware-ID edge means exact identifier equality after documented normalization. It is a candidate, never a compatibility or safety verdict.
3. SHA-256 establishes byte identity/integrity only. It is not a publisher signature, trusted timestamp or proof of safety.
4. GFAR v1 hashes the UTF-8 canonical JSON observation (object keys sorted by ordinal text order, no insignificant whitespace, arrays kept in input order) as sequence + LF + previous lowercase digest + LF + payload. `capturedAt` uses the round-trip timestamp form with seven fractional digits; observation text is restricted to the common printable-ASCII profile so C#, PHP and SQL serialize the exact same bytes.
5. Missing fields remain unknown; no synthetic default may be presented as a measured value.
6. Native libraries are not discovered through PATH, the current directory or implicit plugin folders.
7. Every public boundary has fixed size/count limits and stable error categories.
8. PHP import and SQL persistence are opt-in; the core evidence path remains local and usable without them.

## Build and verify

- .NET: dotnet build frameworks/dotnet/OPlague.Frameworks.csproj
- C++: cmake -S frameworks/cpp -B build/oplage-frameworks && cmake --build build/oplage-frameworks && ctest --test-dir build/oplage-frameworks
- Pytyliki C11: cmake -S frameworks/pytyliki -B build/oplage-pytyliki && cmake --build build/oplage-pytyliki && ctest --test-dir build/oplage-pytyliki
- PHP: php frameworks/php/tests/smoke.php
- SQL: apply frameworks/sql/001_frameworks.sql to a disposable PostgreSQL 15+ database and exercise the append-only trigger.
- Reaper: validate and run integrations/reaper/oplage_framework_policy.rpr using the repository's pinned Reaper toolchain.

Canonical observation schema: ../schemas/oplague.frameworks.v1.schema.json. Run the dotnet smoke project with dotnet run --project frameworks/dotnet.tests/OPlague.Frameworks.Smoke.csproj. SQL verifies the hash over the caller-supplied canonical UTF-8 text and its JSONB equivalence; it does not independently canonicalize JSON. Grant INSERT only to the trusted evidence adapter role, and keep UPDATE/DELETE/TRUNCATE unavailable to application roles.

This slice adds source and smoke fixtures. The C# pipeline is a managed reference adapter, not yet connected to the existing desktop shell. Reaper syntax and host-policy conformance still require the pinned Reaper toolchain; do not treat the .rpr fixture as executed until that check passes.
