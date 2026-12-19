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
- OPlague is primary for OPL/OPLAG language work and the device/driver workbench: inventory, package evidence, compatibility, transaction plans, recovery review and operator receipts. Keep OPL `.opl` and OPLAG `.oplag` distinct until a versioned migration says otherwise.
- A broad “улучшить железо” native-mechanism request routes first to Pytyliki. OPlague owns the device/driver domain workflow and joins when inventory, package metadata, compatibility, change plans or recovery evidence are part of the task.
- Reaper owns cross-project policy and workflow semantics; Pytyliki owns bounded generic native mechanisms; VentuSample owns offline audio/DSP; Ynifed records decisions and provenance.
- Never mutate a device or driver directly from the GUI, OPL interpreter or general workflow host. System-changing lifecycle operations are allowed only through the separately implemented Pytyliki privilege broker after independent target/package verification, a verified recovery point, approval bound to the exact plan hash, allow-listed OS APIs, a transaction journal, post-operation verification and a recovery path. Never execute package payloads, write firmware or turn metadata matches into compatibility certification.
- Use registry paths as discovery hints, not relocation instructions. Preserve parser bounds, provenance, read-only guarantees and current maturity labels.

## VHS Language Fabric v1

The authoritative ecosystem language contract is [VHS Language Fabric](https://github.com/Ivan-VHS/Reaper/blob/main/docs/LANGUAGE_FABRIC_V1.md); this repository's exact ownership and compatibility inventory is `.vhs/language-profile.v1.json`.

- Reaper is the canonical language for new general product logic, domain policy, applications, workflow orchestration and canonical tests.
- Pytyliki is the canonical language for bounded native mechanisms, target-specific operations, native host supervision and low-level execution services.
- OPlague is the Steward device/driver workbench. Reaper owns admission policy, package rules, transaction plans and evidence workflows; Pytyliki owns bounded native mechanisms and the separate privileged broker. Inventory and package inspection remain non-mutating. Driver install/update/remove/restore may be enabled only through the approved broker and transaction gates; never give the GUI or OPL interpreter ambient administrator rights.
- Existing bootstrap and compatibility sources may remain only under the repository's declared migration boundary. Do not add new third-language product logic or retire existing implementations without parity evidence.
- Imported or newly registered foreign-language code is inspect-only until a versioned adapter, compatible runtime, source-map/diagnostic bridge, conformance suite, sandbox and explicit capability policy are verified.
- A language catalogue entry, syntax parser, installed compiler or successful metadata validation does not by itself establish executable support.
- Preserve public interfaces, ABI, file formats, numeric semantics, resource bounds, provenance and existing evidence. Any migration must be incremental and independently verifiable.

## NEXT-10 Development Forecast (mandatory)

For every non-trivial coding, architecture, debugging, migration, research-tooling or release task, follow [NEXT-10 Development Forecast](NEXT10_DEVELOPMENT_FORECAST.md). Before writing, forecast ten evidence-backed, project-specific next stages; execute only ready work; refresh the rolling horizon after discoveries and milestones. Track dependencies, acceptance gates, confidence, risks and Known/Inferred/Unknown. Never present predictions as completed work or fabricate verification. Preserve this repository's existing domain, language, architecture and safety rules.

## NEXT-10 is an execution loop, not a prediction-only plan

For every requested substantial task, immediately execute the first ready forecast stage, verify it, inspect the resulting repository state, regenerate the next ten stages, and execute the newly ready work. Repeat this cycle in the same task until the requested outcome is delivered or a genuine blocker / safety boundary / execution limit is reached. Do not stop after writing a forecast or after one stage merely because the horizon was refreshed. Implement predicted work, run checks, repair failures and reforecast from evidence. Report implementation and verification truthfully. Ordinary reversible repo edits are within the user's requested work; destructive, release, deployment, publishing, credential-sensitive or risky hardware actions still require appropriate approval.

## Quality, clarity and diagnostic integrity

Apply [Quality and Clarity Assurance](docs/QUALITY_AND_CLARITY_ASSURANCE.md) to inspection, package evidence, identity reconciliation and all operator-facing diagnostics. Preserve non-mutating inspection, distinguish fact from inference and report unknown evidence explicitly. Any driver/device mutation must be broker-mediated, explicitly approved, journaled and recoverable; firmware writes remain outside this driver lifecycle.

## AutoForge read-only inspection hardening

Use the [VHS AutoForge Ecosystem Hardening Standard](https://github.com/Ivan-VHS/Reaper/blob/main/docs/AUTOFORGE_ECOSYSTEM_HARDENING_V1.md) as the cross-repository adoption map. Apply the OPlague section only.

- Preserve the non-mutating inspection boundary: parsers, language adapters and quality automation never install, load, unload or mutate drivers, devices, firmware or host configuration. Controlled driver lifecycle is a separate broker transaction, not a parser side effect.
- Treat package and device inputs as hostile. Bound archive expansion, entry count, paths, offsets, recursion, file size and integer arithmetic before parsing or copying.
- Preserve source provenance and deterministic fingerprints. Unknown telemetry remains unknown; hardware-ID matches remain candidates, not certification.
- Distinguish offline cross-platform parsing from Windows-only live inventory and test each boundary independently.


## Continuity Doctrine — mandatory

Before changing code, data, documentation, automation, CI or release behavior, read [Continuity Doctrine v1](docs/CONTINUITY_DOCTRINE_V1.md).

- Treat its ten laws and all 100 controls (C001–C100) as normative repository rules.
- Each control must have a stack-native executable tool, validator, test, CI gate, runtime guard or equivalent verifiable mechanism, with owner and evidence. No empty controls, waivers or inapplicable status.
- Preserve existing repository-specific architecture, ownership, security, product and AutoForge rules. The doctrine supplements them; it does not authorize cross-repository ownership changes or generic rewrites.
- Do not use names, characters, factions, places, slogans, symbols, distinctive iconography or copied text from another fictional setting. Keep all terminology original and neutral.
- Do not claim implementation or production readiness from a policy, roadmap, mock, manifest, catalog or unrun check. Report exact evidence and remaining gaps.
- For every change, preserve contracts, use bounded resources, test failure paths, keep rollback possible and update the evidence ledger.
