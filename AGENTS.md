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


## Every user message is a repository implementation task (mandatory)

Treat every incoming user message that expresses a requirement, correction, defect, feature, product decision, UX direction, or engineering feedback as work to be reflected in the relevant authoritative repository during the same task. Do not stop at acknowledgement, analysis, architecture commentary, a roadmap, or a proposed patch in chat.

- Convert feature requests into executable source and regression tests.
- Convert bug reports into reproduction, a regression test, a root-cause fix, and verification.
- Convert architecture and product decisions into enforceable contracts, implementation, and tests.
- Convert explanation/status requests into repository-side diagnostics, queries, validation or reporting code where a useful executable result is warranted.
- Keep documentation/configuration/CI tasks grounded in working scripts, schemas, tests or workflows. Never add decorative stubs merely to force a code change.
- Select the repository and module from the request and this repository's ownership boundaries. Preserve public APIs, ABI, formats, licenses, compatibility and product safety.
- Inspect before editing. Make focused, reviewable changes. Never overwrite unrelated work.
- Run the relevant checks; state exact changed files, commits/PRs, commands and real results. Never invent verification.
- If permissions, missing source or a genuine blocker prevents a repository change, provide the most useful grounded executable artifact and state the blocker explicitly. A chat-only acknowledgement is not task completion.

## Ivan-VHS portfolio identity (mandatory)

The canonical parent wordmark is exactly **Ivan-VHS**. Use the repository's `assets/ivan-vhs-brand.svg` lockup in authored public-facing portfolio surfaces and preserve the shared near-black `#090A0C`, signal-yellow `#FFD400`, warm-white `#F5F2E9`, and muted-grey `#A6A6A6` palette where the parent signature is shown.

- Keep this product's own name, visual symbol, audience, license, scope and maturity claims primary. Ivan-VHS is the portfolio/publisher endorsement, never a product rename.
- Use the exact spelling `Ivan-VHS` in authored UI, artwork, documentation and metadata intended for people.
- Keep `Ivan-VHS` unchanged in GitHub owner names, repository URLs, clone URLs, source provenance and other machine identifiers that require the account namespace.
- Do not introduce third-party vendor marks, assistant/provider names, or external product branding as this project's identity. Describe genuine protocol compatibility neutrally and retain accurate vendor setup/attribution where technically or legally required.
- Do not alter third-party licenses, notices, attribution, trademarks, SDK ownership, or copied/vendor assets in order to make the portfolio look self-authored.
- New product artwork must match the parent palette and engineering-grid language while retaining a distinct product-specific symbol and descriptor.
