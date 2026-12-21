# OPLAG Language v1 — static platform declarations

**Language:** OPLAG  
**Source:** .oplag  
**Compiler package:** oplag  
**Manifest:** oplag.manifest.v1  
**Host application:** OPlague (the existing read-only device and driver inspection workbench)

## 1. Purpose

OPLAG is the cloud-oriented language track of the Ivan-VHS ecosystem. Its v1 delivered subset is a declarative, keyboard-first language for describing platform resources and their relationships: configuration files, driver package files, native shared-library metadata, requirements and safety policy. The v1 compiler is deliberately static. It produces a deterministic JSON manifest and never installs, loads, extracts or executes the resources it describes. This identity does not mean that a cloud-provider API, network control plane, credential manager or deployment backend is implemented.

OPLAG is not the OPlague application, and this bootstrap compiler does not replace OPlague's existing INF/ZIP/UDRV/PE inspectors.

## 2. Source design principles

- One declaration per line; no braces, commas, semicolons or indentation-sensitive blocks.
- ASCII keywords and identifiers; UTF-8 is allowed inside quoted strings.
- Quoted strings use JSON string escaping.
- Comments start with # and continue to end of line.
- Paths are canonical relative POSIX paths using forward slashes only.
- Explicit resource identifiers and explicit requirements.
- Dangerous policies are fixed deny-by-default in v1 and cannot be enabled by source code.
- Every new frontend diagnostic identifies a UTF-8 byte offset and a one-based byte column.

## 3. Grammar

The supported bootstrap grammar is:

```ebnf
program       = header, { declaration } ;
header        = "oplag", integer ;                 (* only version 1 *)
declaration   = project | config | driver | library | require | policy ;

project       = "project", identifier, "version", string,
                "target", string ;

config        = "config", identifier, "path", string,
                "format", ("json" | "toml" | "yaml" | "ini"),
                [ "schema", string ] ;

driver        = "driver", identifier, "path", string,
                "architecture", ("x86" | "x64" | "arm64" | "any"),
                [ "hardware_id", string ] ;

library       = "library", identifier, "path", string,
                "architecture", ("x86" | "x64" | "arm64" | "any"),
                "abi", ("cdecl" | "stdcall" | "win64" | "system"),
                [ "version", integer ] ;

require       = "require", identifier ;
policy        = "policy", identifier, (boolean | integer) ;
```

Identifiers use ASCII letters, digits, underscore, dot and hyphen, beginning with a letter or underscore. A project contains exactly one project declaration. Resource identifiers and resource paths are unique. Requirements must refer to declared resources.

Resource extensions are bounded by kind: configuration formats match their path extension; driver paths end in INF, SYS, CAT or UDRV; shared libraries end in DLL, SO or DYLIB. The v1 ABI checker rejects stdcall outside x86 and win64 outside x64.

## 4. Safety policy

The following values are fixed:

| Policy | Required value |
|---|---:|
| allow_driver_install | false |
| allow_dll_load | false |
| allow_network | false |
| static_inspection_only | true |
| max_file_bytes | 1..536870912 |

A manifest records that no installation, native loading, payload execution or network operation was attempted. Hashing/inspection of file bytes remains the responsibility of a separately invoked OPlague inspector. A valid OPLAG manifest is not a trust certificate, driver compatibility verdict or publisher signature.

## 5. Commands

Run from the repository root:

```sh
python -m oplag check examples/platform.oplag
python -m oplag check examples/platform.oplag --json
python -m oplag build examples/platform.oplag --output build/platform.manifest.json
python -m oplag check examples/platform.oplag --root ./fixture
```

- check parses the source, validates declarations, references and deny-by-default policy.
- check --root additionally verifies that declared resources exist as regular non-symlink files below the selected root. It does not open their contents.
- build emits sorted, deterministic JSON with the source SHA-256 digest, target, resources, requirements and explicit non-execution fields.

## 6. Compiler pipeline and current maturity

| Compiler layer | v1 status | Boundary |
|---|---|---|
| UTF-8 source reader and bounded lexer | Implemented | 1 MiB source cap; ASCII identifiers |
| Line-oriented parser and declaration AST | Implemented | Current grammar only |
| Name/requirement resolution | Implemented | Resource identifiers only |
| Resource/type validation | Partial | Resource categories, extensions, architectures, ABI and policy literals |
| Path/resource validation | Implemented | Canonical path checks; optional root-only file existence checks |
| Typed platform IR | Bootstrap | Deterministic OPLAG manifest, not an executable instruction IR |
| Config semantics | Not implemented | No JSON/TOML/YAML/INI content parser in OPLAG v1 |
| Driver semantics | Not implemented in OPLAG | Existing OPlague inspectors own INF/UDRV/static package analysis |
| PE exports/AuthentiCode/ABI discovery | Not implemented in OPLAG | Existing selected inspectors remain independent |
| Dependency solver/package lock | Not implemented | Requirements currently resolve declared resource identifiers |
| IDE/LSP/debugger | Not implemented | CLI is the initial tool surface |

## 7. Interoperability

OPLAG exports data only through oplag.manifest.v1. A future REAPER adapter may consume this manifest as a declared platform graph, but the registry edge remains bootstrap until a tested consumer exists. PYTYLIKI C ABI calls, VENTU audio graphs and OPlague inspection reports remain distinct contracts; none are silently embedded in the language runtime.

## Related language surface: OPLAG Cloud v2

OPLAG v1 remains the static platform-manifest contract described above. OPLAG Cloud v2 is a separately versioned extension using the `oplag 2` header and the `oplag.manifest.v2` schema. Cloud declarations are rejected in v1 sources; existing `.opl` inspection plans are unaffected. See [OPLAG Cloud Language v2](OPLAG_CLOUD_LANGUAGE_V2.md) for the full English grammar, semantic model, feature registry and execution boundary.

## 8. Conformance and versioning

Tests cover valid declarations, deterministic serialization, duplicate declarations, unknown requirements, malformed syntax, path traversal, unsupported extensions, ABI/architecture mismatch, policy escalation and optional root-file checks. Any grammar or manifest change must update the schema, positive/negative fixtures and this specification together. Existing UDRV v1 and OPlague inspection contracts are not modified by OPLAG.
