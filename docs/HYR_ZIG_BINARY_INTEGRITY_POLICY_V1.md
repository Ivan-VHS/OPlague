# Zig toolchain binary integrity policy

**Task:** `2027-01-01-hyr-zig-native-profile`  
**Owner role:** OPlague — device, driver and package trust evidence.

## Admission requirements

A Zig compiler or Zig-built executable entering a trusted build/release path must have:

- a pinned version and target architecture;
- an official release record and authenticated archive signature;
- a SHA-256 digest recorded with the build receipt;
- a source revision and reproducible command line;
- an explicit distinction between compiler provenance and executable behavior.

The HopeYouRise build pins Zig 0.17.1. CI obtains the compiler through a setup action that verifies the downloaded archive; release artifacts must additionally record their own digest. Do not infer GPU/driver capability from compiler presence.

## Safety boundary

Compiler installation and compilation occur in the ordinary CI job context. No installer or generated binary receives device-administration privileges, driver mutation rights or kernel execution authority. A valid signature proves artifact provenance, not that the toolchain or produced program is free of defects.

## Acceptance

Reject an unpinned compiler, unsigned/unverifiable archive, mismatched digest, unknown target or release receipt missing the source commit.

## Runtime expansion and hardware evidence

The newer HYR C17 modules add input normalization, fighting-game geometry, utility AI, particles, camera framing and deterministic system ordering. These are CPU/runtime capabilities, not graphics-driver evidence. A particle draw list or camera projection does not prove Vulkan, Direct3D, OpenGL or WebGPU capability.

Any later GPU backend must be admitted only after a target-specific provider creates a device/resource set, submits a bounded frame, handles device/surface loss and passes its own conformance suite. Keep compiler/archive provenance separate from device-driver qualification.
