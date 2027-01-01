#include "oplage_reaper_provider.h"
#include "oplage_frameworks.h"

#include <stddef.h>
#include <stdint.h>
#include <string.h>

uint32_t oplage_reaper_provider_abi_compatible_v1(uint32_t requested_abi) {
    return requested_abi == OPLAGE_REAPER_PROVIDER_ABI_VERSION &&
        oplage_fw_abi_version() == OPLAGE_FW_ABI_VERSION ? UINT32_C(1) : UINT32_C(0);
}

static int copy_token(char *destination, size_t capacity, const char *source) {
    size_t length;
    if (destination == NULL || source == NULL) return 0;
    length = strlen(source);
    if (length == 0U || length >= capacity) return 0;
    memcpy(destination, source, length + 1U);
    return 1;
}

int32_t oplage_reaper_validate_evidence_v1(
    const char *provider,
    const char *source_id,
    const char *kind,
    const char *sha256,
    uint32_t payload_bytes,
    uint32_t validation_state
) {
    oplage_fw_evidence_v1 evidence = {0};
    oplage_fw_diagnostic_v1 diagnostic = {0};
    evidence.struct_size = (uint32_t)sizeof(evidence);
    evidence.abi_version = OPLAGE_FW_ABI_VERSION;
    evidence.payload_bytes = payload_bytes;
    evidence.validation_state = validation_state;

    if (!copy_token(evidence.provider, sizeof(evidence.provider), provider) ||
        !copy_token(evidence.source_id, sizeof(evidence.source_id), source_id) ||
        !copy_token(evidence.kind, sizeof(evidence.kind), kind) ||
        !copy_token(evidence.sha256, sizeof(evidence.sha256), sha256)) {
        return OPLAGE_FW_INVALID_ARGUMENT;
    }
    return oplage_fw_validate_evidence_v1(
        &evidence, (uint32_t)sizeof(evidence),
        &diagnostic, (uint32_t)sizeof(diagnostic));
}

int32_t oplage_reaper_read_only_action_v1(const char *action) {
    size_t length;
    if (action == NULL) return 0;
    length = strlen(action);
    if (length > UINT32_MAX) return 0;
    return oplage_fw_read_only_action_v1(action, (uint32_t)length);
}


#include "reaper/provider_sdk_v1.h"
#include <string.h>

static ReaperTypedStatus oplage_action_allowed_handler(
    void *context, const ReaperTypedValue *arguments, size_t count, ReaperTypedValue *result
) {
    (void)context;
    if (arguments == NULL || result == NULL || count != 1U ||
        arguments[0].kind != REAPER_TYPED_UTF8 ||
        arguments[0].as.text.data == NULL ||
        arguments[0].as.text.length > UINT32_MAX)
        return REAPER_TYPED_INVALID_ARGUMENT;
    char action[129];
    if (arguments[0].as.text.data == NULL ||
        arguments[0].as.text.length == 0U ||
        arguments[0].as.text.length >= sizeof(action) ||
        memchr(arguments[0].as.text.data, '\\0', arguments[0].as.text.length) != NULL)
        return REAPER_TYPED_INVALID_ARGUMENT;
    memcpy(action, arguments[0].as.text.data, arguments[0].as.text.length);
    action[arguments[0].as.text.length] = '\\0';
    const int32_t allowed = oplage_reaper_read_only_action_v1(action);
    result->kind = REAPER_TYPED_BOOL;
    result->flags = 0U;
    result->as.boolean = allowed != 0 ? 1U : 0U;
    return REAPER_TYPED_OK;
}

int32_t reaper_provider_register_v1(const ReaperProviderHostV1 *host) {
    static const ReaperTypedArgumentSpec args[] = {
        {.kind = REAPER_TYPED_UTF8, .max_length = 128U}
    };
    static const ReaperTypedOperationSpec operation = {
        .domain = "policy", .name = "read_only_action_allowed",
        .abi_major = 1U, .abi_minor = 0U, .required_capabilities = 0U,
        .arguments = args, .argument_count = 1U,
        .result = {.kind = REAPER_TYPED_BOOL},
        .handler = oplage_action_allowed_handler, .context = NULL
    };
    static const ReaperProviderExportV1 provider_export = {
        .struct_size = (uint32_t)sizeof(ReaperProviderExportV1),
        .contract_suffix = "policy.read_only_action_allowed",
        .domain = "policy", .name = "read_only_action_allowed",
        .abi_major = 1U, .abi_minor = 0U, .effects = 0U,
        .operation = &operation
    };
    if (host == NULL || host->struct_size < (uint32_t)sizeof(*host) ||
        host->abi_version != REAPER_PROVIDER_SDK_ABI_VERSION ||
        host->identity == NULL || host->register_export == NULL)
        return REAPER_PROVIDER_SDK_ABI_MISMATCH;
    return host->register_export(host->context, &provider_export);
}
