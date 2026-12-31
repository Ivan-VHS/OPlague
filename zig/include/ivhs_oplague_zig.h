#ifndef IVHS_OPLAGUE_ZIG_H
#define IVHS_OPLAGUE_ZIG_H
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
/* ABI v1: 0 success, 1 null output, 2 scan window outside file bounds. */
uint32_t ivhs_oplague_zig_abi_version(void);
uint8_t ivhs_oplague_validate_scan_window(uint64_t offset, uint64_t length, uint64_t file_size, uint64_t *out_end);
#ifdef __cplusplus
}
#endif
#endif
