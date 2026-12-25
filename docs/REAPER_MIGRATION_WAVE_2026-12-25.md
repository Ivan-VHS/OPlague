# OPlague Reaper migration wave 1

**Target:** Reaper `.rpr`  
**Wave status:** partial source-parity slice added; legacy retirement remains blocked.

## Migrated source behavior

- `oplague_archive_path_valid` ports the archive path admission rules used by `oplague/inspection.py` into a standalone Reaper module.
- `oplague_archive_operation_allowed` makes the read-only operation boundary explicit.
- `archive_path_policy_tests.rpr` covers relative paths, separator normalization, traversal, absolute paths, duplicate segments, size bounds and forbidden extraction/execution operations.

The Reaper module is deliberately pure: it validates names and operation intent only. It does not extract files, execute INF content, load drivers, change devices or write firmware.

## Remaining migration work

The Python INF/ZIP inspection pipeline, SHA-256 streaming, INF decoding, architecture matching, signature evidence, Rust/C adapters, UI and test harness still require module-level Reaper ports and differential evidence. Existing implementations remain as compatibility references until the Reaper runtime and native boundaries demonstrate parity.
