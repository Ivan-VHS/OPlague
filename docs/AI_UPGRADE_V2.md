# OPlague Security Intelligence Upgrade v2

**Role:** local, evidence-based device and driver risk triage.

## Current baseline

OPlague's security model already requires least privilege, read-only-by-default behavior, package signature/hash checks, snapshots before writes, exact user approval and privacy-preserving reports. Its Reaper neural device policy evaluates local evidence and explicitly does not install drivers, write firmware or transfer data.

## AI capabilities to add

- Local anomaly ranking for device/driver inventory and version drift.
- Explainable compatibility triage using vendor/device IDs, OS build, architecture, signatures, package metadata and known-good evidence.
- Risk grouping for unsigned, stale, malformed or unexpectedly privileged driver packages.
- Natural-language explanation of deterministic scanner findings, always linked to source evidence and rule IDs.
- Duplicate/similar incident clustering with local embeddings only when the user enables the feature.
- False-positive feedback capture with explicit review and rollback of learned thresholds.

## Trust boundary

The model is advisory and must not become the privileged service. Keep the deterministic scanner, signature verification, hash validation, archive limits and privileged-operation gate authoritative. Model confidence never substitutes for a valid signature or compatibility test.

No model may install, remove, update, unload or disable a driver; alter Secure Boot/HVCI; write firmware; change registry/system settings; or invoke arbitrary commands. A recommendation must produce a separate immutable change plan, exact package hashes and approval token for the existing privileged workflow.

## Privacy and operation

Default to local CPU inference. Hardware IDs, serials, user paths, crash dumps and diagnostic payloads remain local. Remote analysis requires a per-report preview, redaction, explicit consent and a documented retention policy. Model artifacts are signed/hash-pinned and loaded from a restricted directory.

## Evaluation

Build a labelled corpus of known-good, incompatible, unsigned, malformed and anomalous package cases. Measure precision/recall, false-positive rate, calibration, explanation evidence coverage, runtime/memory and robustness to adversarial INF/archive/device strings. Fuzz every parser and ensure prompt injection inside metadata cannot alter tool policy.

A successful AI triage result is a sourced recommendation, never an authorization.