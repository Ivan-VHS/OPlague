# OPlague

<p align="center"><strong>WINDOWS DEVICE INTELLIGENCE / DRIVER EVIDENCE</strong></p>
<p align="center">[English (US)](README.md) · [Українська](README.uk.md) · [Русский](README.ru.md) · [简体中文](README.zh-CN.md)</p>
<p align="center"><sub>SOVEREIGN EDITION 2027</sub></p>

## 1. 🜏 ONTOLOGICAL CONTRACT

OPlague is a controlled Windows device-operations surface: it turns machine state and package evidence into reviewable decisions before supported system changes are considered.

## 2. ⚔️ SOVEREIGNTY DECLARATION

The documented path runs locally on Windows. Read-only inventory needs no cloud account. Windows APIs, drivers, elevated permissions and package provenance remain host dependencies. Sovereignty means explicit authority, not a false zero-dependency claim.

## 3. 🩸 BLOOD PACT SPEC

- Read-only inventory is the default.
- Missing evidence never silently becomes a negative result or approval.
- Every supported mutation names a target and requires explicit confirmation.
- Verify state after a change.
- Metadata match is not driver compatibility certification.

## 4. 🔮 STAGE Ω ROADMAP

Now: device and package inventory with evidence review. Next: stronger provenance, bounded change plans and post-action audit. Ω: a verifiable device lifecycle ledger from discovery through approval, supported operation and recovery—without bypassing Windows policy or Driver Store.

## 5. ⚙️ BOOTSTRAP CHAIN

Windows host plus installed system interfaces. `make check` validates the project; it does not emulate every device operation or install drivers.

~~~sh
make check
~~~

## 6. 🛡️ THREAT MODEL MATRIX

| Driver package spoofing | Record package identity, catalog/signature evidence, hardware IDs and Windows build. | No blanket certification for arbitrary packages. |
| Privilege abuse / silent mutation | Read-only default; explicit target and confirmation for supported changes. | Elevated execution remains a Windows security boundary. |
| Stale device state | Re-query and verify post-action state; preserve operation evidence. | Unavailable properties remain unknown. |

## 7. 📐 CONFORMANCE VECTORS

Conformance uses `make check` and Windows-host review of inventory, evidence provenance, approval and post-action state. A project check does not prove support for every device class.

~~~sh
make check
~~~

The listed commands define a verification route, not a universal pass-rate promise. Check CI for the exact commit.

## 8. 🗣️ ERROR DIALECT

Keep device ID, package identity, property source, Windows build, operation and OS error together. No OPL/OPLAG numeric registry is claimed unless implemented and published. Distinguish unavailable metadata, failed verification, policy denial and execution failure.

Preserve subsystem, operation, input context, native error details, and actionable recovery guidance. Stable codes appear only where defined; no registry is invented.

## 9. 🧬 ABI / TYPE ALGEBRA

Device inventory and driver evidence are structured records. The Reaper work-order surface is `reaper-ops/driver_evidence.rpr`. Package identity, hardware IDs, OS build, signature/catalog evidence and action result are separate fields—not one compatibility boolean.

## 10. ⏳ TEMPORAL ANCHOR

- **Anchor date:** 2026-12-28
- **Baseline commit:** `80773c27e3ad96618e04041a57f23f4df589ce57`
- **Git tree object:** `3d252ba80c8a6823948266f9335921106c02adb9`
- **Digest semantics:** native Git object ID, not SHA-3 or a release signature.

The commit and tree IDs identify the exact baseline snapshot for this README revision. They are native Git object IDs, not a fabricated SHA-3 digest or a signed-release claim.

## 11. 🎭 AESTHETIC ARCHETYPE

Dark Architect / Device Console: hard-edged Windows diagnostics, tabular evidence, restrained hazard accents, and unmistakable read-only versus privileged states. No fake green certification badge.

## 12. 🔄 ECOSYSTEM SYMBIOSIS

OPlague sends driver-evidence work orders to Reaper for analysis. OPlague remains responsible for supported Windows device operations; Reaper does not silently install or replace drivers.

## 13. 🪦 ANTI-PATTERNS GRAVEYARD

No silent driver installation. No blind Driver Store replacement. No automatic privilege escalation. No universal compatibility badge. Missing evidence is not a failed signature. No mutation through read-only audit paths.

## 14. 📜 LICENSE AS COVENANT

Apache License 2.0. Preserve LICENSE and third-party notices. Redistribution and patent provisions follow the actual Apache-2.0 terms; this README adds no extra restrictions.

## 15. ✍️ AUTHORIAL SIGNATURE

Repository owner / maintainer handle: `Ivan-VHS`. No personal GPG fingerprint is asserted. Verify commit signatures through GitHub metadata.

**Maintainer seal:** Ivan-VHS · OPlague · Sovereign Edition 2027

---

<p align="center"><sub>Cold clarity. Explicit boundaries. Verifiable claims.</sub></p>
