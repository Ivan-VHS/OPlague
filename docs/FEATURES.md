# Feature matrix

| Module | Output | Boundary |
|---|---|---|
| Device inventory | Windows PnP identity, IDs, status, parent, class and active driver metadata | Read-only; no device lifecycle changes |
| Driver package evidence | INF metadata, signatures, hashes and package provenance | No staging, install, update, removal or rollback |
| Recovery evidence | Preserve inspection reports and re-check plan freshness | No system rollback; OPlague does not change host state |
| INF/ZIP | metadata, paths, SHA-256 and archive-risk triage | no payload execution; risk indicators are not malware verdicts |
| Authenticode | Windows signature status, signer and timestamp metadata | selected files only; no safety verdict |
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
| Driver candidate policy | exact Hardware ID, OS build, architecture, signature/provenance, pin and beta checks | ranked review aid; not compatibility certification |
| Driver operation plans | preflight guards, network fallback requirement and transaction state graph | plan-only; no service or system mutation |
| Offline catalog | monotonic metadata deltas and revocation handling | local cache contract; no production cloud provider |
| Artifact cache | LRU eviction proposal with pinned and rollback protection | plan only; no files deleted |
| Telemetry outbox | explicit-consent aggregate stability counters | local bounded queue; no sender |
| Shell policy | quiet defaults, activity-aware deferral and hot-plug grouping | no installed tray/context-menu/notification provider |
| Reaper | bounded UDRV admission policy | deterministic budget check only |
| Pytyliki | native metric cross-check | explicit trusted library; read-only |
| MEMENTO | local-first record model | optional future adapter; not wired into runtime |

No inspection feature changes device state. The Workbench is not globally read-only: it supports local evidence/report writes and defines a controlled lifecycle path. Driver/device mutation remains unavailable until its platform broker and recovery/verification tests are qualified. No feature certifies a driver.
