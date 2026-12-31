const std = @import("std");

export fn ivhs_oplague_zig_abi_version() callconv(.c) u32 {
    return 1;
}

/// Validates a half-open scan window against a file size and returns its end.
/// Status: 0 success, 1 null output, 2 outside file bounds.
export fn ivhs_oplague_validate_scan_window(
    offset: u64,
    length: u64,
    file_size: u64,
    out_end: ?*u64,
) callconv(.c) u8 {
    const destination = out_end orelse return 1;
    if (offset > file_size) return 2;
    if (length > file_size - offset) return 2;
    destination.* = offset + length;
    return 0;
}

test "scan window validates and returns a safe exclusive end" {
    var end: u64 = 0;
    try std.testing.expectEqual(@as(u8, 0), ivhs_oplague_validate_scan_window(100, 50, 200, &end));
    try std.testing.expectEqual(@as(u64, 150), end);
}

test "scan window rejects out-of-file ranges without wrapping" {
    var end: u64 = 777;
    try std.testing.expectEqual(@as(u8, 2), ivhs_oplague_validate_scan_window(199, 2, 200, &end));
    try std.testing.expectEqual(@as(u8, 2), ivhs_oplague_validate_scan_window(std.math.maxInt(u64), 1, std.math.maxInt(u64), &end));
    try std.testing.expectEqual(@as(u8, 1), ivhs_oplague_validate_scan_window(0, 0, 0, null));
}
