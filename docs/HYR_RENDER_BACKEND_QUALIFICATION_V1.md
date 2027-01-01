# HYR render backend qualification evidence v1

OPlague owns the trust and qualification evidence for GPU device/driver targets. A backend's self-reported capability mask is not proof that the target can execute it correctly.

A qualification record binds the exact HopeYouRise source revision to API/backend, vendor/device IDs, driver version, OS build, shader compiler/version and artifact digest. Feature claims (HDR, compute, async queues, ray tracing, mesh shaders) must be paired with target-specific test receipts. Device-loss behavior is recorded separately because a successful frame does not prove recovery.

Allowed statuses are `unqualified`, `partial`, `qualified` and `failed`. Missing evidence must remain not-run; do not promote a capability based only on device marketing information or a schema declaration.

No GPU adapter was certified or physically tested by creating this contract. The schema makes provenance and test status explicit so future CI and target labs can produce auditable receipts.
