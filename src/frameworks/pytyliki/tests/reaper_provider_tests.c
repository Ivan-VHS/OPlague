#include "oplage_reaper_provider.h"
#include "oplage_frameworks.h"

#include <assert.h>
#include <stdint.h>

int main(void) {
    const char *valid_digest = "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef";
    const char *invalid_digest = "0123456789ABCDEF0123456789abcdef0123456789abcdef0123456789abcdef";

    assert(oplage_reaper_provider_abi_compatible_v1(1U) == 1U);
    assert(oplage_reaper_provider_abi_compatible_v1(2U) == 0U);

    assert(oplage_reaper_validate_evidence_v1(
        "reaper", "source-revision-001", "native-adapter",
        valid_digest, 4096U, 1U
    ) == OPLAGE_FW_OK);
    assert(oplage_reaper_validate_evidence_v1(
        "reaper", "source-revision-001", "native-adapter",
        invalid_digest, 4096U, 1U
    ) == OPLAGE_FW_INVALID_ARGUMENT);
    assert(oplage_reaper_validate_evidence_v1(
        "reaper", "source-revision-001", "native-adapter",
        valid_digest, OPLAGE_FW_MAX_PAYLOAD_BYTES + 1U, 1U
    ) == OPLAGE_FW_LIMIT_EXCEEDED);
    assert(oplage_reaper_validate_evidence_v1(
        "", "source-revision-001", "native-adapter", valid_digest, 1U, 1U
    ) == OPLAGE_FW_INVALID_ARGUMENT);
    assert(oplage_reaper_validate_evidence_v1(
        "reaper", "source-revision-001", "native-adapter",
        valid_digest, 1U, 4U
    ) == OPLAGE_FW_INVALID_ARGUMENT);

    assert(oplage_reaper_read_only_action_v1("inspect") == 1);
    assert(oplage_reaper_read_only_action_v1("verify-evidence") == 1);
    assert(oplage_reaper_read_only_action_v1("export-report") == 1);
    assert(oplage_reaper_read_only_action_v1("install-driver") == 0);
    assert(oplage_reaper_read_only_action_v1(NULL) == 0);
    return 0;
}
