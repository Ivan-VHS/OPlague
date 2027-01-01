# OPlague — Unified Master Roadmap 2027

**Document ID:** OPLAGUE-MASTER-ROADMAP/2.0.0  
**Role:** Read-only Windows device inventory, driver/package inspection, compatibility evidence, hardware diagnostics and source-attributed review plans.

## 0. Canonical safety decision

This is the sole combined OPlague roadmap. Current product boundary is non-mutating inspection: inventory devices, parse driver/package metadata, validate file/manifest/signature evidence, normalize hardware IDs and architecture targets, compare evidence and create descriptive review plans.

Driver transaction architecture v1 and managed device lifecycle v2 are explicitly retired proposals. ADR-0003 and issue #523 reaffirmed the plan-only boundary. OPlague does not stage, install, update, remove, enable, disable, restart, unload or roll back drivers/devices. No PnPUtil executor, elevated broker, privileged Windows service or mutation command is supported. Old README text mentioning management actions is superseded by this decision and must be reconciled during documentation cleanup.

Inspection is not a compatibility verdict, signature certification, driver installation or proof that a device works. Hardware ID matching is one signal; signature/hash metadata, OS/architecture decorations, package provenance, kernel ABI and runtime behavior are separate evidence.

## 1. Evidence and authority model

| Evidence domain | OPlague responsibility | Not established by this evidence |
|---|---|---|
| Device inventory | PnP identity/status/vendor/model/instance IDs and source metadata | Device health certification or permission to change state |
| Package structure | Bounded INF/ZIP/UDRV parsing, archive inventory and path validation | Payload execution or installation |
| Integrity/signature | File hashes, declared size, selected Authenticode/catalog metadata | Publisher identity from hash alone or full signature trust without validation |
| Architecture | Normalize x86/amd64/arm/arm64/ia64 host and INF target decorations | Full OS-version, device-ID and runtime compatibility |
| Compatibility graph | Candidate relation with explicit unknown/nonmatch/match signal and provenance | Universal driver compatibility verdict |
| Review plan | Explain evidence, missing facts and questions | An instruction or capability to mutate Windows |

Unknown evidence stays unknown. Explicit match means the INF declares a normalized host architecture; explicit nonmatch means recognized decorated targets exclude the supplied host; unknown means relevant evidence is absent or unrecognized. Generic/undecorated sections may still exist, so a nonmatch is not automatically a final rejection.

## 2. Delivery roadmap P0–P7

**P0 Inventory and project contract:** unify current source registry, device snapshot identity, platform matrix and evidence schemas. Gate: stable project/contract IDs and reproducible inventory fixtures.

**P1 Bounded package parsing:** INF, ZIP, UDRV and PE parsing with input-size, entry-count, nesting, expanded-size, path, duplicate, symlink, special-file and decompression bounds. Gate: malformed and archive-bomb corpus.

**P2 Identity/provenance:** hardware IDs, package metadata, publisher/signature information, hashes, version/date, architecture, OS decoration and capture source. Gate: no guessed values; unknown fields remain explicit.

**P3 Compatibility graph:** normalized host/target architecture, OS versions, device IDs, package claims and source evidence. Gate: candidate relation is explanatory; uncertainty/conflicts remain visible.

**P4 OPL inspection language and tooling:** bounded declarative language for local metadata, typed values, diagnostics, source maps, formatter and deterministic analysis. Gate: language/parser/IR parity and no host-code execution.

**P5 Security and integrity:** read-only default, local evidence privacy, secret redaction, signed-artifact metadata checks, source pinning, dependency review and audit trails. Gate: security regression and least-privilege review.

**P6 Workbench experience:** inventory views, package inspector, compatibility matrix, review plan and structured report export; empty/error/unknown states and accessibility. Gate: native UI smoke and provider failure tests.

**P7 Release and target qualification:** Rust workspace formatting/tests/clippy/build, Windows desktop smoke, supported OS/device matrix, reproducible package manifest and provenance. Gate: exact-head CI and named host evidence.

## 3. O7–O14 second-wave closure

| Wave | Direction | Acceptance |
|---|---|---|
| O7 | Evidence quality | Source attribution, immutable snapshots, stable errors and explicit evidence classes |
| O8 | Package parser hardening | Archive bounds, traversal prevention, duplicate/symlink/special paths, expansion and INF limits |
| O9 | Compatibility graph | Hardware IDs, OS build, architecture and package claims remain separate facts |
| O10 | Security policy integration | Stable BAV/Beelzebul rule IDs, severity, deterministic decisions and false-positive review; policy is not antivirus certification |
| O11 | Approval/recovery lifecycle | Preview/review-only flow and immutable audit receipts; driver transaction is not supported |
| O12 | App-guard coverage | Bounded static inspection and explicit findings; no claim of complete malware detection |
| O13 | Release integrity | Hash/signature metadata, package provenance, version compatibility and artifact review |
| O14 | Target qualification | Inspection only; any future device mutation requires a separate reviewed owner/architecture decision, not roadmap inheritance |

These O-wave stages are an evidence-based adaptation of recoverable requirements, not a verbatim reconstruction of undocumented historical titles. The current read-only ADR overrides retired transaction proposals.

## 4. OPL language and inspection pipeline

The OPL roadmap is a bounded, source-only inspection language direction, not a driver/runtime extension language:

- v1.1 PE evidence: parse fixed headers/sections/imports and emit typed evidence records; depend on v1 typed artifact model and independent parser fixtures.
- v1.2 PE import/identity: normalized machine/type/import records and dependency evidence; do not load or execute inspected DLLs.
- v1.3 configuration contracts: JSON and INI first; TOML/XML and offline registry exports only after safe parser review. Configuration changes are typed read-only plans, not live registry writes.
- v1.4 source-only modules: workspace-confined imports, deterministic resolution, cycle/depth limits and capability audit. No native or host-code module.
- v1.5 developer tooling: stable diagnostics, source maps, formatter, completion and language-server protocol; require parse/format idempotence.
- v2.0 Rust/Pytyliki backend: only after frozen IR, versioned diagnostics and differential conformance; it implements inspection semantics, not driver mutation.

Supported OPL v1.0 input types are JSON and INI with bounded reads, duplicate-key rejection and interpolation disabled for INI. The inspection language must not write live Windows configuration or execute inspected files.

## 5. Automation roadmap — 20 workstreams

The local automation register remains the project checklist: plan governance; organize triggers; systematize sync; prioritize change flow; refresh config; optimize toolchain; branch sync; integrate projects; modernize quality; automate diagnostics; structure test updates; scale validation; implement verification; coordinate desktop distribution; consolidate test matrix; safe CI recovery; test controls; observability; documentation; release publication.

Existing active/extend/planned states from AUTOMATION_ROADMAP.md are retained as snapshot data only. Continue existing verified CI, branch-sync and recovery controls without weakening checks. Desktop artifact distribution is not hosted-service deployment. Any automatic correction is a reviewable proposal and never a silent source rewrite.

## 6. Security and non-goals

- Never execute inspected source, driver payload, DLL or archive content.
- Never install or stage drivers, edit registry, firmware, services, live device state or kernel configuration.
- Never launch elevated PnPUtil/PowerShell or privileged broker from OPlague.
- Bound parser input, archive expansion, recursion, memory, time and output.
- Preserve original evidence and use atomic writes only for clearly scoped report destinations.
- Hash identifies bytes; it does not prove publisher identity. Signature metadata is not full trust unless the actual verification path runs and records its result.
- BAV/Beelzebul rules and app-guard catalogues require coverage tests and false-positive review; no complete antivirus/protection claim from policy files.

## 7. Cross-repository boundaries

- Reaper owns high-level inspection policy, app workflow and typed plans; it does not gain system write authority.
- Pytyliki owns processor topology/benchmark evidence; OPlague owns Windows device and package evidence.
- DAK owns kernel capability grants and any future privileged device lifecycle; OPlague exports read-only evidence only.
- VentuSample owns all audio/DSP; OPlague does not adopt old audio-related concepts as product code.
- Builder-UPT owns builds and artifact receipts; SAM owns GitHub issue/PR/auto-merge request and reconciliation.

## 8. Source register

- docs/DRIVER_TARGET_ARCHITECTURE.md — metadata-only architecture classifier and verdict semantics.
- docs/DRIVER_TRANSACTION_ARCHITECTURE_V1.md — retired proposal, not supported capability.
- docs/DRIVER_TRANSACTION_ARCHITECTURE_V2.md — retired proposal superseded by read-only boundary.
- docs/TESTING_STRATEGY.md — unit/provider/integration/hardware/security/UI/regression test pyramid.
- docs/OPL_FULLSTACK_ROADMAP.md — project full-stack direction and source lineage.
- docs/OPL_LANGUAGE_ROADMAP.md — OPL versions, language/backend staging and non-execution rules.
- docs/AUTOMATION_ROADMAP.md — 20 CI/automation workstreams.
- docs/PORTFOLIO_ROADMAP_2027.md — previous summary, now compatibility index.
- docs/DEVICE_COMPATIBILITY_GRAPH.md, docs/UDRV_FORMAT_V1.md, docs/RED_SPARROW_GUARD.md, docs/SECURITY.md and README.md — package/evidence/product contracts.

## 9. Verification

    cargo fmt --all -- --check
    cargo test --workspace
    cargo clippy --workspace --all-targets -- -D warnings
    cargo build -p oplague-desktop

Additional Windows smoke tests must exercise inventory, resize/HiDPI, hotplug, display sleep/resume, device removal during scan and graceful provider failure. Hardware tests not run are not_run, not passed. Record OS build, architecture, device/driver version, adapter, logs and exact revision.

## 10. Maintenance

Every finding records source, parser/provider version, target, capture time, file hash and uncertainty. Keep read-only inspection separate from any future proposed external system action. Retired transaction documents remain in source history for audit but must never be linked as active instructions.