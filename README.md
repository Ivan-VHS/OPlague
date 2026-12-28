# OPlague

<p align="center"><strong>WINDOWS DEVICE INTELLIGENCE / DRIVER EVIDENCE</strong></p>
<p align="center">[English (US)](README.md) · [Українська](README.uk.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)</p>
<p align="center"><sub>SOVEREIGN EDITION 2027 · OPLAGUE</sub></p>

## 1. 🜏 ONTOLOGICAL CONTRACT

OPlague is a controlled Windows device operations surface: it turns machine state and driver-package evidence into reviewable decisions before supported system changes are considered.

## 2. ⚔️ SOVEREIGNTY DECLARATION

The documented workflow is local to Windows and its installed system interfaces. Read-only inventory does not require a cloud account. Elevated privileges, Windows APIs, drivers, and package provenance remain host dependencies; sovereignty means explicit control, not a zero-dependency claim.

## 3. 🩸 BLOOD PACT SPEC

- Read-only inventory is the default.
- Missing evidence never silently becomes a negative result or approval.
- Every supported mutation names a target and crosses an explicit approval boundary.
- Verify actual state after a change.
- Metadata match is not driver compatibility certification.

## 4. 🔮 STAGE Ω ROADMAP

Current: device/package inventory and evidence review. Next: stronger provenance, bounded change plans, and post-action audit. Ω: a verifiable device lifecycle ledger from discovery through approval, supported operation, and recovery—without bypassing Windows policy or Driver Store.

## 5. ⚙️ BOOTSTRAP CHAIN

The workbench targets Windows and installed system interfaces. `make check` is the documented validation entry point; it does not emulate all device operations on a non-Windows host or install drivers by itself.

~~~sh
make check
~~~

## 6. 🛡️ THREAT MODEL MATRIX

| Threat surface | Control / response | Limit |
|---|---|---|
| Driver package spoofing | Record package identity, catalog/signature evidence, hardware IDs, and Windows build. | No blanket certification for arbitrary packages. |
| Privilege abuse / silent mutation | Read-only default; explicit target and confirmation for supported changes. | Elevated execution remains a Windows security boundary. |
| Stale device state | Re-query and verify post-action state; preserve operation evidence. | Unavailable properties must remain unknown. |

## 7. 📐 CONFORMANCE VECTORS

Conformance uses `make check` plus Windows-host review of inventory, evidence provenance, approval flow, and post-action state. A passing project check does not prove support for every device class.

~~~sh
make check
~~~

The commands below define the reproducibility route. They are not a universal pass-rate promise; use the CI run attached to the exact commit for current status.

## 8. 🗣️ ERROR DIALECT

Keep device ID, package identity, property source, Windows build, operation, and OS error together. No OPL/OPLAG numeric registry is claimed unless the implementation publishes one. Distinguish unavailable metadata, failed verification, policy denial, and execution failure.

Preserve subsystem, operation, input context, native error details, and actionable recovery guidance. Stable numeric codes are used only where the project actually defines them; no code family is invented here.

## 9. 🧬 ABI / TYPE ALGEBRA

Inventory and driver evidence are structured records. The Reaper work-order surface is `reaper-ops/driver_evidence.rpr`. Package identity, hardware IDs, OS build, signature/catalog evidence, and action result remain separate fields—not one compatibility boolean.

## 10. ⏳ TEMPORAL ANCHOR

- **Anchor date:** 2026-12-28
- **Baseline commit:** `80773c27e3ad96618e04041a57f23f4df589ce57`
- **Git tree object:** `3d252ba80c8a6823948266f9335921106c02adb9`
- **Digest semantics:** native Git object ID; not relabelled as SHA-3 or a release signature.

The commit and Git tree IDs below identify the exact baseline snapshot used for this README rewrite. They are native Git object identifiers, not a fabricated SHA-3 digest or a claim of a signed release.

## 11. 🎭 AESTHETIC ARCHETYPE

Dark Architect / Device Console: hard-edged Windows diagnostics, tabular evidence, restrained hazard accents, and unmistakable read-only versus privileged states. No fake green certification badge.

## 12. 🔄 ECOSYSTEM SYMBIOSIS

OPlague passes driver-evidence work orders to Reaper for analysis. It remains responsible for its own supported Windows device operations; Reaper does not silently install or replace drivers.

## 13. 🪦 ANTI-PATTERNS GRAVEYARD

No silent driver install. No blind Driver Store replacement. No automatic privilege escalation. No universal compatibility badge. Missing evidence is not a failed signature. No driver mutation through a read-only audit path.

## 14. 📜 LICENSE AS COVENANT

Apache License 2.0. Preserve LICENSE and third-party notices. Redistribution and patent provisions follow the actual Apache-2.0 terms; this README adds no extra restrictions.

## 15. ✍️ AUTHORIAL SIGNATURE

Repository owner / maintainer handle: `Ivan-VHS`. No personal GPG fingerprint is asserted in this README. Verify commit signatures through GitHub's commit-verification metadata.

**Maintainer seal:** Ivan-VHS · **Repository:** OPlague · **Edition:** Sovereign 2027

---

<p align="center"><sub>Cold clarity. Explicit boundaries. Verifiable claims. No decorative promises.</sub></p>
