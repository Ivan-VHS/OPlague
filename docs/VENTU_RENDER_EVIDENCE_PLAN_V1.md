# Ventu Render Evidence Plan v1

`examples/ventu-render-evidence.oplag` is a versioned OPLAG v2 capacity
description for a future render-receipt and signal-quality evidence archive.

The plan describes bounded analysis capacity, private network topology,
encrypted object retention and a queue for QC receipts. It is intentionally
**static-only**. The checked-in policy denies network access, cloud
provisioning, remote execution, public network exposure and secret export.

Compiling this file produces a deterministic manifest. It does not start a
worker, create storage, connect to a provider, upload audio or enable a remote
AI model. VentuSample remains local-first; this plan is an inspectable
infrastructure contract, not a production deployment.
