# OPlague × DIND Motion Studio — driver readiness hand-off

**Status:** specified contract only; no live DIND export adapter is active.

OPlague remains the owner of device and driver-package inspection. DIND may consume a read-only readiness snapshot when diagnosing whether a local Blender render backend has a known driver binding.

## Contract

[driver-readiness.v1.json](driver-readiness.v1.json) allows only evidence fields: device/hardware IDs, provider/version, signature and device status, and a reported render API binding.

The readiness values are `ready`, `unsupported`, `blocked` or `unknown`. A metadata match does not certify compatibility, and a healthy driver status does not prove Blender stability or successful rendering.

## Safety

The hand-off cannot request elevation, update the Driver Store, install or remove drivers, reset devices or mutate hardware state. OPlague's read-only inspection and explicit operator approval boundaries remain authoritative.

## Activation status

This PR adds only the versioned contract and documentation. OPlague does not yet emit this DIND-specific report, and DIND does not automatically consume it.
