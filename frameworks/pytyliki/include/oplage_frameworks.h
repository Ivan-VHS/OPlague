#ifndef OPLAGE_FRAMEWORKS_H
#define OPLAGE_FRAMEWORKS_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#define OPLAGE_FW_ABI_VERSION 1u
#define OPLAGE_FW_SCHEMA "oplague.frameworks.v1"
#define OPLAGE_FW_MAX_PAYLOAD_BYTES 1048576u

enum {
    OPLAGE_FW_OK = 0,
    OPLAGE_FW_INVALID_ARGUMENT = -1,
    OPLAGE_FW_UNSUPPORTED_ABI = -2,
    OPLAGE_FW_BUFFER_TOO_SMALL = -3,
    OPLAGE_FW_LIMIT_EXCEEDED = -5
};

enum {
    OPLAGE_FW_DIAG_OK = 0,
    OPLAGE_FW_DIAG_INVALID_ARGUMENT = 2001,
    OPLAGE_FW_DIAG_UNSUPPORTED_ABI = 2002,
    OPLAGE_FW_DIAG_LIMIT_EXCEEDED = 2003,
    OPLAGE_FW_DIAG_BAD_PROVENANCE = 2004,
    OPLAGE_FW_DIAG_BAD_DIGEST = 2005
};

typedef struct oplage_fw_evidence_v1 {
    uint32_t struct_size;
    uint32_t abi_version;
    uint32_t payload_bytes;
    uint32_t validation_state;
    char provider[129];
    char source_id[257];
    char kind[129];
    char sha256[65];
} oplage_fw_evidence_v1;

typedef struct oplage_fw_diagnostic_v1 {
    uint32_t struct_size;
    uint32_t abi_version;
    int32_t code;
    uint32_t reserved;
    char message[96];
} oplage_fw_diagnostic_v1;

uint32_t oplage_fw_abi_version(void);
int32_t oplage_fw_validate_evidence_v1(
    const oplage_fw_evidence_v1 *evidence,
    uint32_t evidence_size,
    oplage_fw_diagnostic_v1 *diagnostic,
    uint32_t diagnostic_size);
int32_t oplage_fw_read_only_action_v1(const char *action, uint32_t action_length);

#ifdef __cplusplus
}
#endif

#endif
