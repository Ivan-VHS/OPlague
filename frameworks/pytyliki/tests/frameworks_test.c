#include "oplage_frameworks.h"

#include <assert.h>
#include <string.h>

int main(void) {
    oplage_fw_evidence_v1 evidence;
    oplage_fw_diagnostic_v1 diagnostic;
    int32_t status;

    memset(&evidence, 0, sizeof(evidence));
    memset(&diagnostic, 0, sizeof(diagnostic));
    evidence.struct_size = (uint32_t)sizeof(evidence);
    evidence.abi_version = OPLAGE_FW_ABI_VERSION;
    evidence.payload_bytes = 4096u;
    evidence.validation_state = 0u;
    (void)strcpy(evidence.provider, "OPlague");
    (void)strcpy(evidence.source_id, "pnp.inventory");
    (void)strcpy(evidence.kind, "device.snapshot");
    (void)strcpy(evidence.sha256,
        "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa");

    assert(oplage_fw_abi_version() == OPLAGE_FW_ABI_VERSION);
    status = oplage_fw_validate_evidence_v1(
        &evidence, (uint32_t)sizeof(evidence),
        &diagnostic, (uint32_t)sizeof(diagnostic));
    assert(status == OPLAGE_FW_OK);
    assert(diagnostic.code == OPLAGE_FW_DIAG_OK);

    evidence.payload_bytes = OPLAGE_FW_MAX_PAYLOAD_BYTES + 1u;
    status = oplage_fw_validate_evidence_v1(
        &evidence, (uint32_t)sizeof(evidence),
        &diagnostic, (uint32_t)sizeof(diagnostic));
    assert(status == OPLAGE_FW_LIMIT_EXCEEDED);

    assert(oplage_fw_read_only_action_v1("inspect", 7u) == 1);
    assert(oplage_fw_read_only_action_v1("install-driver", 14u) == 0);
    return 0;
}
