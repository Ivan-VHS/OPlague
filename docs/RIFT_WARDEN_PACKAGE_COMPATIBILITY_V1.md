# Rift Warden — package compatibility review v1

**Status:** inspection matrix only. It does not request driver installation or modify device state.

## Runtime requirements to verify

| Component | Expected evidence | Review |
|---|---|---|
| Application | `rift_warden.exe` (Windows) or `rift_warden` (Linux) | file type, architecture and signature/hash record |
| Shared simulation | DAK C11 fusion core linked into the host | dependency inventory and symbol/ABI review |
| UI runtime | Qt 6.4+ Widgets | exact Qt runtime version and all required libraries present |
| Compiler ABI | MSVC-compatible C++17 host and C11 core, or supported GCC/Clang build | compiler/runtime redistributable recorded |
| Graphics | Qt raster painter path; no GPU driver feature is required by the current host | software-render fallback remains usable |
| Input | keyboard Space/Enter and left mouse button | device-independent test; no third-party driver required |
| Audio | optional cue adapter | missing audio provider must not block the game loop |

## Package checks

- Verify archive path traversal, duplicate entries, file sizes and SHA-256 values before extraction.
- Inspect Authenticode metadata for Windows executables when a signing certificate is supplied; do not infer trust from a filename.
- Inventory Qt DLLs and plugins next to the installed desktop package.
- Confirm that the native host and DAK desktop are built for the same architecture and runtime.
- Preserve unsigned/unknown evidence as unknown; do not upgrade it to compatible or trusted.
- Do not run a driver-install, device-reset or firmware operation for this game.

## Qualification target

Only mark a platform compatible after the package has been installed in a clean test directory, the executable starts without developer PATH entries, the Gaming Center launches the exact packaged file, and a recorded smoke test exits cleanly.
