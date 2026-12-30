# OPlague driver transaction architecture v1 — historical target

**Workstream:** RPR-PYT-MIGRATION-2026 · **Track:** drivers  
**Status:** normative target architecture. Inventory and package inspection remain non-mutating; the privileged broker is a separate implementation gate and is not yet enabled in this build.  
**Product:** OPlague · **Policy owner:** Reaper · **Native mechanism owner:** Pytyliki

The v1 design separated device/package evidence, approval, and privileged mutation. That separation remains a valid security boundary, but the earlier product-wide inspection-only ceiling is obsolete. OPlague now has a Windows CLI transaction executor for signed driver install/update and exact PnP device lifecycle operations.

The current implementation is limited to the operations and verification levels documented in v2. It does not claim Windows VM qualification, universal rollback, Linux/macOS driver mutation, firmware flashing, or automatic Driver Store package deletion.

Driver mutation is a separate, explicitly privileged transaction path. The workbench UI and Reaper policy layer must never gain ambient administrator rights or perform device writes directly.

Ownership:

| Layer | Responsibility |
|---|---|
| OPlague | Device/package evidence, candidate comparison, transaction preview, user-visible result and audit navigation |
| Reaper | Typed request, policy decision, approval, dry-run presentation, transaction orchestration and recovery workflow |
| Pytyliki | Native Windows device/package primitives, signature/hash verification, bounded IPC, privileged broker and verified install/rollback mechanisms |
| DAK | Future OS-native device/capability services; no dependency is assumed for the current Windows workbench |

The non-mutating inspection mode remains the default and remains fully usable without the privileged broker. Steward is not product-wide read-only: it includes transaction planning, approval and recovery workflows, while actual system writes remain unavailable until the native broker is qualified.

## 2. P0 — evidence and trust

- Inventory present devices and retain Hardware IDs, Compatible IDs, instance identity, bus, class, provider, driver version and problem state with source provenance.
- Preserve unknown/unavailable values as unknown; never infer missing hardware or firmware information.
- Normalize hardware identifiers deterministically. Exact Hardware ID matches may produce candidate evidence but must not be presented as a compatibility certification or a replacement for the operating system's driver-ranking rules.
- Parse INF and UDRV metadata with entry, path, file-size, aggregate-size, nesting and decompression limits before consuming payload bytes.
- Verify declared package hashes and catalogue membership. Distinguish byte integrity from publisher authenticity.
- Verify Authenticode/catalogue trust through the Pytyliki native boundary. Report signer, chain, timestamp and verification status separately from suitability.
- Record the source and version of the vulnerable-driver block policy used during review. A valid signature does not override a locally applicable block policy.
- Quarantine or flag unsigned, malformed, revoked, blocked or mismatched packages. Missing trust data is not a pass.
- Keep all evidence local by default. Network source discovery is a separate explicit user action with visible source attribution.

## 3. P1 — privileged transaction broker

The mutation path is a separate Pytyliki-owned native service. It is not an extension of the read-only inspector and it is not a privileged GUI process.

### Request contract

A Reaper request carries:

- contract version and structure size;
- transaction ID and request nonce;
- target device instance and expected hardware identifiers;
- package path selected by the user and its expected SHA-256;
- requested operation and bounded scope;
- preflight policy and expiry;
- an explicit user-approval record.

The broker treats every client field as untrusted. It independently re-reads the target and package, recomputes hashes, verifies signatures/catalogues, checks OS/device compatibility and the applicable vulnerable-driver policy, then rejects stale or mismatched requests.

### Transaction states

The state machine is monotonic and journaled:

1. proposed;
2. preflighted;
3. snapshot-created or snapshot-unavailable-with-reason;
4. dry-run-ready;
5. awaiting-explicit-approval;
6. applying;
7. verifying;
8. awaiting-user-confirmation where loss of display/network access is possible;
9. committed, rolled-back or recovery-required.

Every transition is recorded with a transaction ID, timestamp source, operation, target fingerprint, package digest, result code and recovery reference. Retries are bounded and idempotent where the underlying OS operation permits it.

### Dry run

Before approval, show the exact device instances and driver packages affected, version/provider/signing changes, dependent services, expected file-store changes, reboot requirement, backup status and known rollback limitations. A dry run is not allowed to silently mutate the driver store.

### Snapshot and rollback

- Export the current driver package and record the device/driver inventory before mutation.
- Attempt an OS restore point only when the OS reports that it is available and permitted.
- Show when System Protection is disabled, the restore operation is rate-limited, or a snapshot could not be created. A restore point is an additional recovery aid, not the sole backup.
- Retain transaction logs and exported packages outside normal cleanup.
- After installation, verify the expected package binding and device problem state.
- For display and network changes, use a confirmation window with a safe rollback path when the platform supports it. If confirmation is not received, initiate the documented rollback attempt and report whether it succeeded.
- Never promise recovery from every boot failure. Provide a separate safe-mode/recovery-environment procedure for cases where the running service cannot execute.
- Rollback is available only when the previous package and required platform state were successfully retained; report limitations before approval.

## 4. Explicitly prohibited behavior

- No installation, removal, loading, firmware write, device reset or policy weakening from inspection mode. Any supported driver lifecycle operation must pass the separate broker transaction gates; firmware writes remain outside this architecture.
- No shell command strings from manifests or downloaded packages.
- No silent elevation, hidden background service, automatic source download or background telemetry.
- No trust decision based only on a SHA-256 match or a valid signature.
- No claim that a driver is safe or compatible solely because its INF contains a matching ID.
- No automatic deletion of old driver-store packages.
- No firmware update in this driver transaction path.

## 5. Platform sequence

### Windows first

P0 inventory and package inspection remain non-mutating: PnP inventory, INF/UDRV inspection, catalogue/signature evidence, package hashing, deterministic candidate comparison and report export.

P1 adds an opt-in native broker using Windows-supported device/driver interfaces. The broker must verify the target and package again at the point of mutation. The client remains unprivileged.

### Linux later

Linux support is a separate backend and policy profile. Prefer the platform package manager and supported firmware-management facilities. DKMS build/signing and Secure Boot/MOK states must be reported explicitly. Do not generalize Windows package-store or rollback assumptions to Linux.

## 6. Migration from current sources

Current PowerShell-based Authenticode inspection, Python package inspection, Python PnP collection and Python/Rust integration code are compatibility sources. Their behaviors are migrated to Reaper/Pytyliki only after the replacement has:

- matching positive, negative, malformed and resource-boundary fixtures;
- stable error mapping and report vectors;
- signature/hash and device-evidence parity tests;
- read-only tests proving no device or driver mutation;
- transaction fault-injection tests before any write capability is enabled;
- clean-build evidence without the legacy runtime after the retirement gate.

Do not remove existing behavior by changing file extensions. The target source must execute in its actual Reaper/Pytyliki toolchain.

## 7. Acceptance criteria

### P0 read-only workbench

- [ ] Device evidence is source-attributed and preserves unknown fields.
- [ ] INF/ZIP/UDRV parsers reject malformed, oversized and adversarial inputs.
- [ ] Signature, catalogue integrity, package hash, compatibility and block-policy results are distinct fields.
- [ ] Exact-ID matches remain candidate evidence only.
- [ ] Default workflows cannot mutate drivers, devices or firmware.
- [ ] Reports are deterministic, local-first and reproducible.

### P1 transaction service

- [ ] The client runs without administrator rights.
- [ ] The broker validates every request and re-checks target/package evidence independently.
- [ ] Dry run and approval precede any mutation.
- [ ] Snapshot limitations are visible and backups are verified before installation.
- [ ] Installation is followed by device/package verification.
- [ ] Rollback, interrupted-transaction and recovery-required paths are tested in disposable virtual machines.
- [ ] No transaction is marked committed before verification.

## 8. Non-goals

This document does not claim that the current OPlague build installs or rolls back drivers, that every Windows device supports rollback, that System Restore is always available, or that Linux/firmware management is implemented. The product architecture is a controlled lifecycle workbench; actual apply remains disabled until the separate native broker is implemented and qualified.
