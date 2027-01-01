# OPlague — Project Atlas

> Inspect · validate · plan · authorize · verify

**Repository:** [Ivan-VHS/OPlague](https://github.com/Ivan-VHS/OPlague)  
**Type:** Windows device and driver workbench  
**Mission:** OPlague joins device inventory, bounded driver-package inspection and evidence-led transaction planning while keeping read-only inspection separate from explicit, elevated host changes.

## System flow

01. **Inventory** — Collect device identity, current state and driver binding.
02. **Inspect** — Parse bounded INF, ZIP and UDRV metadata without launching payloads.
03. **Validate and match** — Check paths, sizes, architecture, hashes, signatures and device-ID evidence.
04. **Plan** — Prepare an expiring transaction with baseline and affected-object preview.
05. **Authorize** — Require typed confirmation, elevation and a native request allowlist.
06. **Apply and verify** — Use supported Windows actions, re-query state and retain recovery evidence.

## Native application interfaces

| Surface | Source | Responsibility |
|---|---|---|
| **Packaged Python/Tk entry point** | [oplague_app.py](oplague_app.py) | Windows package entry point; delegates to the main Tk workbench. |
| **Main Python/Tk application core** | [oplage_app.py](oplage_app.py) | Native operator workflows, inventory, inspection, evidence and transaction review. |
| **Compiled Rust desktop host** | [apps/desktop/src/main.rs](apps/desktop/src/main.rs) | Native Slint application host and event integration. |
| **Compiled Slint interface** | [apps/desktop/ui/app.slint](apps/desktop/ui/app.slint) | Native declarative desktop UI compiled into the Rust application. |
| **Native UI contract** | [docs/NATIVE_UI_CONTRACT.md](docs/NATIVE_UI_CONTRACT.md) | Ownership, runtime boundaries, safety and verification rules. |

## Product modules

| Module | Source |
|---|---|
| **Device inventory** | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| **Package inspector** | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| **Validation and matching** | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| **Transaction planner** | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| **OPL language path** | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| **Windows Workbench** | [README.md](README.md) |

## Source of truth

| Source | Kind | Purpose | Path |
|---|---|---|---|
| **Product overview** | overview | Purpose, supported behavior and safety posture. | [README.md](README.md) |
| **Architecture map** | architecture | Inspection and management paths, stage ownership and package limits. | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| **Security policy** | policy | Security reporting and project-specific security boundaries. | [SECURITY.md](SECURITY.md) |

## Verification

### Project check

> make check

Runs the repository's documented check target.

## Boundaries

### Read-only by default

Inventory and package inspection do not mutate devices or execute imported driver payloads.

### Explicit management authority

Supported device changes require an elevated Windows session, selected target, typed confirmation and post-change verification.

### No compatibility guarantee from a match

A hardware-ID or metadata match is candidate evidence, not a compatibility certification.

### Platform split

Saved-data inspection is cross-platform; live Plug and Play management is Windows-only.

## Ecosystem links

| Repository | Responsibility |
|---|---|
| [DAK](https://github.com/Ivan-VHS/DAK) | Related OS platform; OPlague retains the supported host device/driver lifecycle boundary. |
| [Reaper](https://github.com/Ivan-VHS/Reaper) | Separate language/toolchain owner; OPlague maintains its own OPL language surface. |

---

Generated from project-atlas/atlas.json by tools/project_atlas.py.
This is a Markdown architecture map. Application interfaces are native Python/Tk and compiled Rust/Slint surfaces.
