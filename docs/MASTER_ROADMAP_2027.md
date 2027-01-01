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

## 11. Complete legacy planning-source inventory

The following source paths were present in this repository tree when this master was rebuilt. Their requirements, decisions, lists, acceptance constraints and historical context are integrated in the master sections above. The files remain available as subordinate technical sources and provenance; their original status words are not implementation evidence. When a source changes, reconcile both the affected master requirement and this inventory.

- docs/AETHER_PULSE_DEVICE_EVIDENCE_BOUNDARY_V1.md
- docs/ANATIDAE_SOURCE_IMPLEMENTATION_MAP.md
- docs/APPROVAL_BUDGET_LANGUAGE_POLICY_V1.md
- docs/ARCHITECTURE.md
- docs/ARCHITECTURE_2.md
- docs/AUTOMATION_ROADMAP.md
- docs/AUTONOMOUS_REPOSITORY_TO_RELEASE_ADOPTION.md
- docs/CONCATENATION_ARCHITECTURE.md
- docs/DAKDRIVER_CORE_SPEC.md
- docs/DAK_DESIGN_CANON.md
- docs/DAK_SOVEREIGN_CANON.md
- docs/DEVICE_CATALOG_AND_DRY_RUN.md
- docs/DEVICE_COMPATIBILITY_GRAPH.md
- docs/DEVICE_EVIDENCE_WORKBENCH_V1.md
- docs/DEVICE_REVIEW_PIPELINE.md
- docs/DEVICE_WORKBENCH_EXPERIENCE_V1.md
- docs/DISCRETE_GIFT_PLANNER.md
- docs/DRIVER_MANAGEMENT.md
- docs/DRIVER_SHELL_MANAGER_V1.md
- docs/DRIVER_TARGET_ARCHITECTURE.md
- docs/DRIVER_TRANSACTION_ARCHITECTURE_V1.md
- docs/DRIVER_TRANSACTION_ARCHITECTURE_V2.md
- docs/DUCKDRIVER_CORE_SPEC.md
- docs/ENGINEERING_GOVERNANCE_V1.md
- docs/EVOLUTION_ATLAS_2026-12-13.md
- docs/GAMING_PERFORMANCE_WORKBENCH.md
- docs/GRAPHIC_RUNTIME_GAP_IMPLEMENTATION.md
- docs/HC_CRG_DEVICE_EVIDENCE_V1.md
- docs/HUMAN_FIRST_GOVERNANCE.md
- docs/HYR_GRAPHICS_DEVICE_EVIDENCE_BOUNDARY_V1.md
- docs/INFORMATION_ARCHITECTURE.md
- docs/INSPECTION_LANGUAGE_AND_WORKBENCH.md
- docs/IVAN_VHS_SYSTEM_ARCHITECTURE_V1.md
- docs/IVHS_RELEASE_CONTRACT_V1.md
- docs/LANGUAGE_FEDERATION_V1.md
- docs/LANGUAGE_QUALITY.md
- docs/LOW_LEVEL_LANGUAGES.ru.md
- docs/MATHEMATICAL_FORMALIZATION_ATLAS.md
- docs/MICROBUDGET_PLANNER.md
- docs/MODULAR_DRIVER_FABRIC_V1.md
- docs/NATIVE_LANGUAGE_SUPPORT_V1.md
- docs/NATIVE_UI_CONTRACT.md
- docs/NEURAL_SYSTEM_CONTRACT.md
- docs/NEXUS_DEVICE_PROFILE_V1.md
- docs/OPLAG_CLOUD_LANGUAGE_V2.md
- docs/OPLAG_LANGUAGE_V1.md
- docs/OPL_FULLSTACK_ROADMAP.md
- docs/OPL_INTERNET_FULLSTACK_LANGUAGE_V1.md
- docs/OPL_LANGUAGE_EVOLUTION_V2_PROPOSAL.md
- docs/OPL_LANGUAGE_ROADMAP.md
- docs/OPL_LANGUAGE_V1.md
- docs/POLYGLOT_FABRIC.md
- docs/PRODUCT_RELEASE_TARGET.md
- docs/PROJECT_ATLAS.md
- docs/PROJECT_HIERARCHY_AND_REFERENCE_MODEL.md
- docs/PROJECT_LADDER.md
- docs/PROJECT_QUALITY_V1.md
- docs/PROJECT_STEWARDSHIP_STANDARD.md
- docs/QUALITY_AND_CLARITY_ASSURANCE.md
- docs/QUALITY_COMMERCIAL_STANDARD.md
- docs/QUALITY_REMEDIATION_STANDARD.md
- docs/QUALITY_REPEATABILITY_NATIVE.md
- docs/REAPER_FIRST_ARCHITECTURE_V1.md
- docs/REAPER_LANGUAGE_INTEGRATION.md
- docs/REAPER_NEURAL_DEVICE_EVIDENCE_V1.md
- docs/RECIPROCAL_REPOSITORY_LANGUAGE_EVOLUTION_V1.md
- docs/RELEASE.md
- docs/RELEASE_ROADMAP_AI.md
- docs/RELEASE_TRUST.md
- docs/REORG_PLAN.md
- docs/REPOSITORY_REORGANIZATION_PLAN.md
- docs/REPOSITORY_TREE_IMPLEMENTATION_GUIDE_RU.md
- docs/ROADMAP.md
- docs/ROADMAP_GOVERNANCE_CI_SCALE.md
- docs/SYSTEM_CAPABILITY_PROFILE.md
- docs/TESTING_STRATEGY.md
- docs/UI_UX_ATLAS_2026.md
- docs/UNIFIED_PROJECT_CONTRACT.md
- docs/VENTUSAMPLE_AI_CAPACITY_PLAN_V1.md
- docs/VENTU_CREATIVE_ASSIST_PLAN.md
- docs/VENTU_RENDER_EVIDENCE_PLAN_V1.md
- docs/VISUAL_HELP_ATLAS.md
- docs/adr/0001-device-evidence-pipeline.md
- docs/adr/0003-driver-manager-plan-only-boundary.md
- docs/architecture/CORE_FUNCTION_ARCHITECTURE.md
- docs/architecture/DAKDRIVER_CORE_SPEC.md
- docs/architecture/DUCKDRIVER_CORE_SPEC.md
- docs/clusters/architecture-systems.md
- docs/clusters/device-driver-inspection.md
- docs/clusters/governance-planning.md
- docs/clusters/ui-workbench.md
- docs/design-system/VISUAL_QUALITY_STANDARD_V2.md
- docs/design-system/east-coast-workbench.v1.json
- docs/design-system/ivan-vhs-project-profile.v1.json
- docs/engineering/CHANGE_PLAN_IMPLEMENTATION_V1.md
- docs/engineering/next10/assembly-fabric-v1.md
- docs/engineering/next10/native-language-support-v1.md
- docs/engineering/next10/oplag-cloud-language-v2.md
- docs/engineering/next10/oplague-device-driver-management-v1.md
- docs/engineering/next10/oplague-workbench-command-deck-v1.md
- docs/engineering/next10/veloradesk-file-workbench-v1.md
- docs/engineering/next10/vhs-language-stack-v1.md
- docs/engineering/next10/workbench-view-v1.md
- docs/handbook/ARCHITECTURE_MAP.md
- docs/handbook/QUALITY_AND_COMPLETION.md
- docs/markdown-implementation-index-2026-12-30.json
- docs/nextgen-rollout-2026-12-19/nextgen/CROSS_REPOSITORY_CONTRACTS.md
- docs/nextgen-rollout-2026-12-19/nextgen/ROADMAP.md
- docs/nextgen-rollout-2026-12-19/tests/test_ecosystem_contracts.rpr
- docs/nextgen-rollout-2026-12-19/tools/verify_ecosystem_contracts.rpr
- docs/project-atlas/atlas.json
- docs/superpowers/plans/2026-12-02-opl-language-v1.md
- docs/superpowers/specs/2026-12-02-opl-language-design.md
- docs/visual-atlas/IDENTITY.md
