#include "oplage_frameworks.h"

#include <string.h>

static int has_terminator(const char *value, size_t capacity) {
    return value != NULL && memchr(value, '\0', capacity) != NULL;
}

static int valid_token(const char *value, size_t capacity, size_t max_length) {
    size_t i;
    size_t length;
    if (!has_terminator(value, capacity)) return 0;
    length = strlen(value);
    if (length == 0u || length > max_length) return 0;
    for (i = 0u; i < length; ++i) {
        const unsigned char ch = (unsigned char)value[i];
        const int alpha_num = (ch >= 'a' && ch <= 'z') ||
                              (ch >= 'A' && ch <= 'Z') ||
                              (ch >= '0' && ch <= '9');
        if (!alpha_num && ch != '.' && ch != '_' && ch != '-') return 0;
    }
    return 1;
}

static int valid_digest(const char *value, size_t capacity) {
    size_t i;
    if (!has_terminator(value, capacity) || strlen(value) != 64u) return 0;
    for (i = 0u; i < 64u; ++i) {
        const char ch = value[i];
        if (!((ch >= '0' && ch <= '9') || (ch >= 'a' && ch <= 'f'))) return 0;
    }
    return 1;
}

static void set_diagnostic(oplage_fw_diagnostic_v1 *diagnostic,
                           int32_t code, const char *message) {
    if (diagnostic == NULL) return;
    diagnostic->code = code;
    {
        size_t i = 0u;
        while (i + 1u < sizeof(diagnostic->message) && message[i] != '\0') {
            diagnostic->message[i] = message[i];
            ++i;
        }
        diagnostic->message[i] = '\0';
    }
}

uint32_t oplage_fw_abi_version(void) {
    return OPLAGE_FW_ABI_VERSION;
}

int32_t oplage_fw_validate_evidence_v1(
    const oplage_fw_evidence_v1 *evidence,
    uint32_t evidence_size,
    oplage_fw_diagnostic_v1 *diagnostic,
    uint32_t diagnostic_size) {
    if (diagnostic == NULL || diagnostic_size < (uint32_t)sizeof(*diagnostic))
        return OPLAGE_FW_BUFFER_TOO_SMALL;

    diagnostic->struct_size = (uint32_t)sizeof(*diagnostic);
    diagnostic->abi_version = OPLAGE_FW_ABI_VERSION;
    diagnostic->reserved = 0u;
    set_diagnostic(diagnostic, OPLAGE_FW_DIAG_OK, "ok");

    if (evidence == NULL) {
        set_diagnostic(diagnostic, OPLAGE_FW_DIAG_INVALID_ARGUMENT, "evidence is null");
        return OPLAGE_FW_INVALID_ARGUMENT;
    }
    if (evidence_size != (uint32_t)sizeof(*evidence) ||
        evidence->struct_size != (uint32_t)sizeof(*evidence) ||
        evidence->abi_version != OPLAGE_FW_ABI_VERSION) {
        set_diagnostic(diagnostic, OPLAGE_FW_DIAG_UNSUPPORTED_ABI, "evidence ABI or size mismatch");
        return OPLAGE_FW_UNSUPPORTED_ABI;
    }
    if (evidence->payload_bytes > OPLAGE_FW_MAX_PAYLOAD_BYTES) {
        set_diagnostic(diagnostic, OPLAGE_FW_DIAG_LIMIT_EXCEEDED, "payload limit exceeded");
        return OPLAGE_FW_LIMIT_EXCEEDED;
    }
    if (evidence->validation_state > 3u ||
        !valid_token(evidence->provider, sizeof(evidence->provider), 128u) ||
        !valid_token(evidence->source_id, sizeof(evidence->source_id), 256u) ||
        !valid_token(evidence->kind, sizeof(evidence->kind), 128u)) {
        set_diagnostic(diagnostic, OPLAGE_FW_DIAG_BAD_PROVENANCE, "invalid evidence provenance");
        return OPLAGE_FW_INVALID_ARGUMENT;
    }
    if (!valid_digest(evidence->sha256, sizeof(evidence->sha256))) {
        set_diagnostic(diagnostic, OPLAGE_FW_DIAG_BAD_DIGEST, "invalid lowercase SHA-256 syntax");
        return OPLAGE_FW_INVALID_ARGUMENT;
    }
    return OPLAGE_FW_OK;
}

int32_t oplage_fw_read_only_action_v1(const char *action, uint32_t action_length) {
    if (action == NULL) return 0;
#define MATCH_ACTION(text) \
    (action_length == (uint32_t)(sizeof(text) - 1u) && \
     memcmp(action, text, sizeof(text) - 1u) == 0)
    if (MATCH_ACTION("inspect") ||
        MATCH_ACTION("compare") ||
        MATCH_ACTION("export-report") ||
        MATCH_ACTION("validate-package") ||
        MATCH_ACTION("verify-evidence")) {
        return 1;
    }
#undef MATCH_ACTION
    return 0;
}
