# OPlague — Product Completion Profile (2027)


> **Portfolio baseline:** [Free Toolchain and Product Quality Standard — 2027](https://github.com/Ivan-VHS/Reaper/blob/docs/free-toolchain-standard-2027/docs/FREE_TOOLCHAIN_AND_PRODUCT_QUALITY_2027.md). The shared contract owns default free toolchains, release evidence and common security gates; this profile defines the product-specific implementation.
**Product boundary:** Windows device, driver and package inspection workbench. Keep the default path read-only. Inspection output is evidence for an operator, not an automatic driver recommendation, certification or installation action.

## Primary toolchain
- Native components: existing C/C++ standards; GCC/Clang for portable code and MSVC/clang-cl for Windows-specific integration.
- Build: CMake 4.5.2 + Ninja; CTest for host-independent logic.
- Tooling: clang-format, clang-tidy, Cppcheck, ASan/UBSan, WinDbg and Windows SDK/WDK for applicable Windows-only work.
- Python 3.15.3 may support test orchestration; Rust 1.101.0 is an optional isolated parser/provider implementation only where an existing contract calls for it.

## Release gates
1. Build the portable core on Linux and Windows; build Windows adapters on a supported Windows runner.
2. Parse INF metadata, ZIP containers and UDRV manifests with hard limits on bytes, paths, entry counts and decompression.
3. Fuzz package and manifest parsers; retain every discovered malformed-input case as a regression fixture.
4. Verify SHA-256 inventories and deterministic report fingerprints from fixed fixtures.
5. Test device-query failures and permission limitations without escalating privileges.
6. Prove default commands do not mutate PnP state, Driver Store, device configuration or installed drivers.
7. Package the inspector separately from privileged/optional operations; document any action requiring explicit consent and elevated authority.

## Acceptance evidence
Publish OS/build-matrix results, parser/fuzz evidence, package hashes and a clear list of supported Windows versions. Never convert candidate compatibility matches into an unattended installation path.
