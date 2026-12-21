# Feature matrix

| Module | Output | Boundary |
|---|---|---|
| Inventory | PnP IDs, status, manufacturer | read-only |
| INF/ZIP | metadata, paths, SHA-256 and archive-risk triage | no extraction/execution; risk indicators are not malware verdicts |
| Authenticode | Windows signature status, signer and timestamp metadata | selected files only; no install/load or safety verdict |
| Architecture | x86/amd64/arm/arm64/ia64 mapping | target evidence |
| Compatibility | exact normalized hardware-ID edges | candidate only |
| UDRV v1 | manifest, file sizes, SHA-256 | no install/load |
| OPL v1 | typed inspection programs for INF/UDRV/PE/SYS/DLL and JSON/INI; static PE imports/exports | workspace-confined and bounded; inspection operations are non-mutating; no binary loading |
| Batch reports | ordered summaries and fingerprint | local only |
| Evidence Case v1 | bounded local JSON case file, per-entry SHA-256 and append-only hash chain | CLI/library; hash chain is not a signature; desktop integration pending |
| Change Planner | typed, reviewable install/remove/enable/disable/update requests with preconditions and recovery steps | plan generation is separate from execution; each apply requires a qualified OS broker and explicit approval |
| Lifecycle Broker | narrow allow-listed platform operations, post-change verification and receipts | not shipped as an enabled driver/device mutation adapter in the current build |
| DRIVE-LENS | HMAC pseudonyms and provenance | no verdict |
| Snapshots | versioned device JSON | offline compare |
| Metrics | weighted distance, cosine, variance | supplied values |
| Clinical Systems | 120 principles, 36 executable checks | advisory only |
| Reaper | manifest/snapshot exchange | versioned JSON |
| Pytyliki | native metric cross-check | explicit trusted library |

No inspection feature changes device state. The Workbench is not globally read-only: it supports local evidence/report writes and defines a controlled lifecycle path. Driver/device mutation remains unavailable until its platform broker and recovery/verification tests are qualified. No feature certifies a driver.
