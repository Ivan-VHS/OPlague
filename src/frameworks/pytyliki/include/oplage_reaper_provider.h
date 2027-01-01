#ifndef OPLAGE_REAPER_PROVIDER_H
#define OPLAGE_REAPER_PROVIDER_H

#include <stdint.h>

#if defined(_WIN32)
#  if defined(OPLAGE_REAPER_PROVIDER_BUILD)
#    define OPLAGE_REAPER_PROVIDER_API __declspec(dllexport)
#  else
#    define OPLAGE_REAPER_PROVIDER_API __declspec(dllimport)
#  endif
#else
#  define OPLAGE_REAPER_PROVIDER_API __attribute__((visibility("default")))
#endif

#ifdef __cplusplus
extern "C" {
#endif

#define OPLAGE_REAPER_PROVIDER_ABI_VERSION UINT32_C(1)

OPLAGE_REAPER_PROVIDER_API uint32_t oplage_reaper_provider_abi_compatible_v1(uint32_t requested_abi);
OPLAGE_REAPER_PROVIDER_API int32_t oplage_reaper_validate_evidence_v1(
    const char *provider,
    const char *source_id,
    const char *kind,
    const char *sha256,
    uint32_t payload_bytes,
    uint32_t validation_state
);
OPLAGE_REAPER_PROVIDER_API int32_t oplage_reaper_read_only_action_v1(const char *action);

#ifdef __cplusplus
}
#endif

#endif
