# OPlague — driver provenance and evidence-based trust states

> Version: 1.0.0  
> Date: 2026-12-02  
> Status: security architecture proposal  
> Product boundary: inspect and record; never install, load or modify drivers

## 1. Target

Turn current device/package inspection into a provenance graph that explains exactly which bytes, metadata, signatures and hardware identifiers support each compatibility candidate.

OPlague remains an inspection workbench. It is not a driver updater, installer, compatibility oracle or antivirus enforcement engine.

## 2. Evidence graph

Model these objects separately:

- **DeviceObservation:** source, platform, device instance, normalized hardware IDs and observed properties;
- **PackageArtifact:** path, size, content digest and bounded parser result;
- **DriverManifest:** declared provider, version, target architecture, decorated INF sections and referenced files;
- **SignatureEvidence:** signature mechanism, verification result, signer identity, certificate chain and timestamp evidence when available;
- **CompatibilityCandidate:** exact matching rule, matched IDs, target platform and unresolved requirements;
- **InspectionReport:** input digests, tool/schema versions, evidence links and conclusions with confidence limits.

No edge may imply more than the evidence supports. An exact hardware-ID match is a candidate, not proof that a driver is safe or suitable.

## 3. Identity is not trust

Keep these concepts separate:

| Signal | What it establishes | What it does not establish |
|---|---|---|
| SHA-256 digest | byte-level content identity | publisher identity or safety |
| Authenticode result | signature/chain facts for the selected file and verification context | universal package compatibility |
| INF provider/version | self-declared package metadata | trusted origin |
| exact hardware ID | a matching identifier | device compatibility certification |
| timestamp | a reported time with a source | proof that the package is current or safe |

The report distinguishes valid, invalid, absent, unsupported and indeterminate signature outcomes. Never convert absent or indeterminate evidence into valid.

## 4. Bounded package analysis

Preserve the current no-extraction/no-execution contract:

- parse ZIP central-directory metadata without writing member payloads to disk;
- cap entry count, compressed and uncompressed sizes, aggregate bytes, path length and compression ratio;
- reject absolute paths, traversal, duplicate normalized paths and unsupported special entries;
- cap INF line length, continuation depth, section count and total input size;
- validate manifest declarations against actual member names, sizes and digests;
- treat parser failures as evidence, not as a reason to run imported tools.

## 5. Canonical report envelope

A report binds schema version, OPlague build/version, observation source, input digest, selected parser profile, signature evidence, candidate graph, skipped/unsupported evidence and output digest.

The report digest is computed over a documented canonical serialization. If the report is signed later, the signature envelope is distinct from its digest. Do not imply that a checksum makes an artifact trusted.

## 6. Cross-repository contracts

Keep Reaper integration read-only and versioned. Reaper may consume normalized evidence and policy summaries; it may not request driver installation or device-state mutation through this interface.

Pytyliki metric cross-checks identify the trusted library and ABI version, preserve unknown measurements and report source/method differences. Never merge two measurements merely because their field names match.

## 7. Acceptance criteria

The improvement is implemented only when fixtures cover malformed archives, duplicate/traversal paths, invalid signatures, absent certificates, mismatched manifests, ambiguous hardware IDs and unknown telemetry. Reports must be deterministic for identical declared inputs and must never claim package trust or compatibility beyond the selected evidence.
