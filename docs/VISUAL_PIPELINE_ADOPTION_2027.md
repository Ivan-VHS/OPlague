# Visual Pipeline Adoption — OPlague

**Role:** safe graphics-driver and device compatibility evidence.

## Adopted work

- Extend read-only device inventory to report adapter identity, driver package/version, supported graphics APIs and declared features when the OS provider exposes them.
- Compare a requested rendering profile against observed capabilities: baseline 2D, advanced 2D composition, programmable shader backend, compute, ray tracing and VR/AR.
- Preserve the distinction between vendor-declared support, OS-reported support and application-tested support.
- Add driver package provenance, signature and version evidence to compatibility reports.
- Warn about unsupported or risky combinations; never auto-install, downgrade, patch or alter a graphics driver as part of visual-pipeline adoption.

## Acceptance gates

1. A compatibility result is explainable from exact device and package evidence.
2. Unknown APIs/features are never marked supported.
3. Driver changes remain an explicit, separately reviewed operation.
4. Test fixtures cover missing, stale, unsigned and mismatched driver metadata.
5. Reports can be consumed by Pytyliki and Builder-UPT as advisory evidence only.
