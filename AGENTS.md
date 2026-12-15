# Repository-wide coding agreement

Write code that reads like careful, idiomatic work maintained by a person.

- Choose names that explain a value's role and a function's responsibility.
- Prefer direct control flow and small, cohesive functions over clever compression.
- Add an abstraction only when it removes real duplication or gives a concept a clear home.
- Keep comments for intent, constraints, trade-offs, and non-obvious decisions; do not narrate each line.
- Keep error handling explicit and close to the operation that can fail.
- Follow the conventions of the surrounding module instead of imposing a broad rewrite.
- Preserve observable behavior, public APIs, ABI, serialized formats, ordering, timing, numeric precision, threading, and UI behavior unless a task explicitly requires a change.
- Inspect callers and tests before changing a function or data shape.
- Do not mass-rename symbols, split files, or introduce generic frameworks merely to make code look different.
- Do not hand-edit generated, vendored, or fixture files unless their source of truth is also updated.
- Make focused changes, review the complete diff, and run the narrowest relevant tests plus the project test suite when practical.
- Format changed files with the repository's formatter; apply repository-wide formatting only in reviewed batches with a clean baseline and test coverage.

See `docs/HUMAN_CODE_STYLE.md` for the repository's full style and safety rules.

## Reaper + Pytyliki-only target

Apply [Infernal Style naming standard](docs/INFERNAL_NAMING_STANDARD.md) to code and repository structure. For every candidate rename, record the A/B/C alternatives, selected name, rationale, compatibility impact and verification. Preserve established language conventions, public contracts and repository-specific boundaries; do not rename for decoration.

## VHS three-workstream routing (mandatory)

Use the [VHS Language Work Router v1](https://github.com/Ivan-VHS/Reaper/blob/main/docs/LANGUAGE_WORK_ROUTER_V1.md) and its [machine-readable registry](https://github.com/Ivan-VHS/Reaper/blob/main/.vhs/language-work-router.v1.json) before every non-trivial cross-language or hardware task.
Read this repository's local `.vhs/workstream-map.v1.json` and validate it with the mirrored `.vhs/workstream-map.v1.schema.json`; local scope refines the central route but never overrides canonical language ownership.

- Classify each task into Language Engineering, Hardware & Native Engineering, or Domain & Integration Engineering; name one primary owner.
- OPlague is primary for OPL/OPLAG language work and read-only device, driver-package and hardware-evidence inspection. Keep OPL `.opl` and OPLAG `.oplag` distinct until a versioned migration says otherwise.
- A broad “улучшить железо” implementation request routes first to Pytyliki. OPlague joins only when read-only inventory, package metadata, device-ID candidates or evidence reports are part of the task.
- Reaper owns cross-project policy and workflow semantics; Pytyliki owns bounded generic native mechanisms; VentuSample owns offline audio/DSP; Ynifed records decisions and provenance.
- Never install, remove, enable, unload, mutate or execute drivers, devices or package payloads. Do not turn a metadata match into compatibility certification.
- Use registry paths as discovery hints, not relocation instructions. Preserve parser bounds, provenance, read-only guarantees and current maturity labels.

## VHS Language Fabric v1

The authoritative ecosystem language contract is [VHS Language Fabric](https://github.com/Ivan-VHS/Reaper/blob/main/docs/LANGUAGE_FABRIC_V1.md); this repository's exact ownership and compatibility inventory is `.vhs/language-profile.v1.json`.

- Reaper is the canonical language for new general product logic, domain policy, applications, workflow orchestration and canonical tests.
- Pytyliki is the canonical language for bounded native mechanisms, target-specific operations, native host supervision and low-level execution services.
- OPlague remains a read-only inspection workbench. Reaper owns admission policy, package rules and evidence workflows; Pytyliki owns bounded native parsers and OS-facing read-only mechanisms. Never let a language adapter install, load or mutate a driver.
- Existing bootstrap and compatibility sources may remain only under the repository's declared migration boundary. Do not add new third-language product logic or retire existing implementations without parity evidence.
- Imported or newly registered foreign-language code is inspect-only until a versioned adapter, compatible runtime, source-map/diagnostic bridge, conformance suite, sandbox and explicit capability policy are verified.
- A language catalogue entry, syntax parser, installed compiler or successful metadata validation does not by itself establish executable support.
- Preserve public interfaces, ABI, file formats, numeric semantics, resource bounds, provenance and existing evidence. Any migration must be incremental and independently verifiable.

## NEXT-10 Development Forecast (mandatory)

For every non-trivial coding, architecture, debugging, migration, research-tooling or release task, follow [NEXT-10 Development Forecast](NEXT10_DEVELOPMENT_FORECAST.md). Before writing, forecast ten evidence-backed, project-specific next stages; execute only ready work; refresh the rolling horizon after discoveries and milestones. Track dependencies, acceptance gates, confidence, risks and Known/Inferred/Unknown. Never present predictions as completed work or fabricate verification. Preserve this repository's existing domain, language, architecture and safety rules.

## NEXT-10 is an execution loop, not a prediction-only plan

For every requested substantial task, immediately execute the first ready forecast stage, verify it, inspect the resulting repository state, regenerate the next ten stages, and execute the newly ready work. Repeat this cycle in the same task until the requested outcome is delivered or a genuine blocker / safety boundary / execution limit is reached. Do not stop after writing a forecast or after one stage merely because the horizon was refreshed. Implement predicted work, run checks, repair failures and reforecast from evidence. Report implementation and verification truthfully. Ordinary reversible repo edits are within the user's requested work; destructive, release, deployment, publishing, credential-sensitive or risky hardware actions still require appropriate approval.

## Quality, clarity and diagnostic integrity

Apply [Quality and Clarity Assurance](docs/QUALITY_AND_CLARITY_ASSURANCE.md) to inspection, package evidence, identity reconciliation and all operator-facing diagnostics. Preserve read-only behavior, distinguish fact from inference and report unknown evidence explicitly. A quality fix must never install or mutate drivers, devices, firmware or host configuration.

## AutoForge read-only inspection hardening

Use the [VHS AutoForge Ecosystem Hardening Standard](https://github.com/Ivan-VHS/Reaper/blob/main/docs/AUTOFORGE_ECOSYSTEM_HARDENING_V1.md) as the cross-repository adoption map. Apply the OPlague section only.

- Preserve the read-only product boundary: parsers, language adapters and quality automation must never install, load, unload or mutate drivers, devices, firmware or host configuration.
- Treat package and device inputs as hostile. Bound archive expansion, entry count, paths, offsets, recursion, file size and integer arithmetic before parsing or copying.
- Preserve source provenance and deterministic fingerprints. Unknown telemetry remains unknown; hardware-ID matches remain candidates, not certification.
- Distinguish offline cross-platform parsing from Windows-only live inventory and test each boundary independently.

## ADP domain ownership and boundary enforcement (mandatory)

Treat `docs/REPOSITORY_BOUNDARIES_ADP_V1.md` as this repository's local ownership manifest and the [Adaptive Distillation and Domain Ownership Standard v1](https://github.com/Ivan-VHS/Reaper/blob/adp/domain-boundaries-20261213/docs/ADAPTIVE_DISTILLATION_AND_DOMAIN_OWNERSHIP_V1.md) as the cross-project authority.

- This repository owns only the artifacts listed under **Owns** in its local boundary document.
- Route every non-trivial task to exactly one primary repository. Add a secondary repository only for a named, versioned producer/consumer contract.
- The default relationship between repositories is `none`; no all-to-all dependency graph is implied.
- Do not copy peer source trees, create shadow schemas/runtimes, mutate peer databases or introduce undocumented runtime dependencies.
- Do not create generic mirrored directories or retain duplicate domain modules merely because a neighbor has them.
- When a feature belongs to another owner, route it there; implement only a thin local adapter when the contract explicitly permits it.
- Ownership transfers require the canonical policy/registry, producer-consumer contracts and affected local boundary documents to change together in a reviewed operation.
- Never claim a planned/specification-only edge is implemented. Record source revision, interface version and verification evidence for accepted cross-repository artifacts.
