# OPlague Zig scan-window verifier

This small Zig native component checks file-scan extents before a scanner or
parser reads a byte range. It only validates offsets and lengths; it does not
perform malware classification, inspect file contents, or replace the Rust
security policy and application logic.

Compiler: Zig 0.17.1 (stable). Run `zig fmt --check build.zig src/root.zig`,
`zig build test` and `zig build`. The C ABI is declared in
`include/ivhs_oplague_zig.h`; the caller retains all file handles and buffers.
