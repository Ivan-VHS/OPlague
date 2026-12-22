# Driver and device inspection boundary

OPlague is a read-only Windows device and driver evidence workbench. Inventory, package parsing, signature inspection, compatibility analysis and change-plan generation do not alter the operating system.

## 1. Supported inspection

- Collect present Plug-and-Play identity, hardware/compatible IDs, state and available driver metadata through read-only providers.
- Inspect bounded INF, ZIP and UDRV inputs without executing package payloads or evaluating INF directives.
- Record SHA-256 values, package provenance, archive limits and Authenticode signer/signature metadata.
- Compare normalized hardware identifiers and rank candidate packages for human review.
- Generate a descriptive, immutable review plan with evidence, warnings, blockers and freshness checks.

An exact hardware-ID match is candidate evidence, not compatibility certification. A valid signature is publisher metadata, not a safety verdict.

## 2. Prohibited system effects

OPlague never stages, installs, updates, removes, enables, disables, restarts, unloads or rolls back devices or drivers. It does not invoke PnPUtil, start a privileged broker, elevate itself, request administrator privileges, execute installers, load inspected DLLs, flash firmware or issue arbitrary device IOCTLs.

The UI and CLI expose no command that performs those operations. There is no supported driver/device mutation backend in this product.

## 3. Review-plan semantics

A driver-operation plan is a non-executable review document. Its digest detects accidental or deliberate content changes; it is not an authorization token and does not grant execution capability. Every described step is marked non-mutating. execution_supported is always false.

Freshness checking can report whether the selected package and device evidence still match the plan. A fresh plan remains a report and cannot be applied by OPlague.

## 4. Recovery and operator responsibility

OPlague does not attempt rollback because it does not modify host state. Users who need to change Windows drivers must use the appropriate Windows administration workflow independently of OPlague. OPlague's evidence reports can support that decision but do not perform it.

## 5. Lifecycle states

Discovered → Inspected → EvidenceValidated → CompatibilityReviewed → PlanPrepared → Reviewed.

Failure paths include Rejected, Blocked, StaleEvidence and ManualReviewRequired. There is no Applying, Verifying, Completed or RolledBack execution state in OPlague.

## 6. Explicit non-goals

Firmware/BIOS changes, device enable/disable/restart, Driver Store staging, driver installation/update/removal, privileged services, arbitrary registry edits, raw IOCTLs, package payload execution and automated recovery remain outside the supported product boundary.
