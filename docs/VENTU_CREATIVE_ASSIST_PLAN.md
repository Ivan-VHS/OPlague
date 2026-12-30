# Ventu creative-assist private deployment plan

The adjacent OPLAG source describes a provider-neutral private-cloud target for a future local-first creative-assist service.

The plan separates a small advisor API from bounded render-quality workers, uses private network exposure and workload identity, and stores model artifacts and render receipts under encryption and retention limits.

**This is a static plan only.** OPLAG v2 currently compiles declarations into deterministic JSON. It does not provision resources, access a cloud provider, resolve secrets, call a model, upload audio, or execute remote work. The manifest execution envelope must keep every provisioning/network/execution flag false.

The planned service is not required for local VentuSample generation. The immediate Reaper contract accepts local/offline structured model suggestions only and requires owner review.
