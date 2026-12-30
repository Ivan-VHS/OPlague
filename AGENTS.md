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

## Mandatory continuity doctrine

The repository must follow [`docs/CONTINUITY_DOCTRINE_V1.md`](docs/CONTINUITY_DOCTRINE_V1.md). Controls `C001–C100` are mandatory engineering requirements; status claims must be supported by the evidence ledger and executable verification.

## VHS three-workstream routing (mandatory)

Use the [VHS Language Work Router v1.1](https://github.com/Ivan-VHS/Reaper/blob/main/docs/LANGUAGE_WORK_ROUTER_V1.md), central registry and this repository's `.vhs/workstream-map.v1.json` before every non-trivial task. Validate the local map with `.vhs/workstream-map.v1.schema.json`.

- The three workstreams are Language Engineering, Hardware & Native Engineering, and Domain & Integration Engineering. Every task has exactly one primary workstream, repository and language track.
- **Oplag (.oplag)** is the cloud-oriented language track. Its currently delivered v1 surface is a deterministic static platform-manifest compiler; cloud providers, live control planes, network access and deployment backends are not shipped.
- **OPL (.opl)** is a separate read-only inspection DSL for device, driver-package, PE/DLL and configuration evidence. Never merge OPL and Oplag because their names are similar.
- A broad “улучшить железо” implementation request routes to Pytyliki. OPlague joins only for read-only device/package inventory, OPL inspection or evidence reports. Cloud-resource declarations and service-topology language work route to Oplag.
- For Oplag work, distinguish syntax/compiler engineering from cloud-domain modelling. Build typed, provider-neutral resource and policy contracts before any external execution adapter; never infer live cloud capability from a static manifest.
- Reaper owns cross-project policy and workflow semantics; Pytyliki owns bounded generic native mechanisms; Ventu owns the syntax-oriented VENTU track and audio-domain profile; Ynifed owns decision-context history.
- Never install, remove, enable, unload, mutate or execute drivers, devices or package payloads. Do not turn a metadata match into compatibility certification.
- Treat path anchors as discovery hints. Preserve parser bounds, provenance, read-only guarantees, versioned formats and actual maturity labels.
## VHS Language Fabric v1

The authoritative ecosystem language contract is [VHS Language Fabric](https://github.com/Ivan-VHS/Reaper/blob/main/docs/LANGUAGE_FABRIC_V1.md); this repository's exact ownership and compatibility inventory is `.vhs/language-profile.v1.json`.

- Reaper is the canonical language for new general product logic, domain policy, applications, workflow orchestration and canonical tests.
- Pytyliki is the canonical language for bounded native mechanisms, target-specific operations, native host supervision and low-level execution services.
- OPlague owns device/driver evidence and its guarded Windows PnP/Driver Store transaction surface. Reaper owns cross-project admission policy and orchestration; Pytyliki owns bounded generic native mechanisms. OPL/OPLAG programs remain declarative inspection/manifest surfaces and cannot invoke arbitrary driver writes.
- Existing bootstrap and compatibility sources may remain only under the repository's declared migration boundary. Do not add new third-language product logic or retire existing implementations without parity evidence.
- Imported or newly registered foreign-language code may be launched as a separate process through an explicitly selected, installed matching toolchain when a qualified supervisor enforces isolation and resource limits. A versioned adapter, semantic bridge, source maps/diagnostics and conformance evidence are required for semantic import, lowering or in-process execution; their absence must not be described as a blanket ban on external execution.
- A language catalogue entry, syntax parser or metadata validation does not establish OPlague-native or integrated execution support. Report external-process execution and language-adapter integration as distinct capabilities, backed by actual runtime and test evidence.
- Preserve public interfaces, ABI, file formats, numeric semantics, resource bounds, provenance and existing evidence. Any migration must be incremental and independently verifiable.

## Ivan-VHS Engineering Operating Profile (2026-12-04)

This section translates the owner's durable engineering preferences into repository behavior. It supplements—not replaces—this repository's architecture, safety policy, language profile, contribution guide, and release gates. Local contracts take precedence whenever a general ecosystem ambition conflicts with verified repository reality.

### Design intent

- Think in systems and interfaces: optimize the whole ecosystem while keeping each repository a bounded, independently testable component.
- Favor depth, precision, craftsmanship, useful originality and durable capability over superficial feature count, code volume, branding changes or inflated claims.
- Treat ambitious goals as a sequence of small, complete vertical slices. Every slice must have a concrete user/developer outcome, an owner, explicit inputs/outputs, a contract and an executable acceptance check.
- Preserve context without bloating it: maintain concise architecture maps, decision records, current-state/evidence ledgers and next-action notes. Read the smallest authoritative sources needed for the task; do not reconstruct architecture from stale chat or assumptions.
- Prefer automation, reproducible tooling, strong diagnostics, tests and documentation that reduce future cognitive load and make progress inspectable.

### Execution and prioritization

1. Inspect the real repository, working state, ownership map, dependency graph, contracts, tests and CI before editing.
2. Rank work by user value, risk reduction, dependency leverage, maintainability and evidence—not by novelty or apparent size.
3. Make the smallest semantically complete change that advances the larger roadmap. Avoid unrelated refactors, speculative frameworks and parallel edits to shared contracts.
4. Complete a vertical slice end-to-end where feasible: implementation, negative/boundary tests, integration, docs and automated verification.
5. When a broader capability is not yet supportable, implement and verify the strongest bounded slice; document the precise gap and next dependency rather than simulating completion.
6. Use parallel contributors only for genuinely independent work with frozen interfaces, separate file ownership and an integration test. The coordinator owns contract reconciliation and final verification.
7. Repair failures by root cause. After repeated attempts reveal an external or architectural blocker, stop looping, preserve logs and report the reproducible blocker and recovery path.

### Quality and completion invariants

- Every change must preserve or improve architectural clarity, reliability, security, reproducibility, modularity or developer efficiency; explain the trade-off when it cannot.
- Keep public API/ABI, syscall, file-format, numerical, timing and hardware contracts versioned and regression-tested.
- Distinguish implemented, tested, experimental, simulated, host-dependent and planned capabilities. Never infer production readiness from a manifest, mock, UI preview or successful metadata check.
- No fake tests, empty handlers, unverified success claims, silent error swallowing, needless mass renames or generated-file edits without updating their source of truth.
- Keep user data and existing repository changes safe; review the full diff and verify the resulting branch/PR/CI state before reporting.
- A task is complete only when its stated acceptance criteria pass or the remaining blocker is precisely documented with evidence, impact and a concrete next step.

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
