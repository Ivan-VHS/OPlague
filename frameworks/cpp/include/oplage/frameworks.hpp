#pragma once

#include <cstddef>
#include <cstdint>
#include <span>
#include <string>
#include <string_view>
#include <vector>

namespace oplague::frameworks {

inline constexpr std::uint32_t contract_version = 1;
inline constexpr std::size_t max_evidence_items = 4096;
inline constexpr std::size_t max_payload_bytes = 1U << 20U;
inline constexpr std::size_t max_hardware_ids = 65'536;

enum class ValidationState : std::uint8_t {
    valid = 0,
    invalid = 1,
    unknown = 2,
    unavailable = 3
};

struct EvidenceView {
    std::string_view schema;
    std::string_view provider;
    std::string_view source_id;
    std::string_view kind;
    std::string_view sha256;
    std::size_t payload_bytes{};
    ValidationState state{ValidationState::unknown};
};

struct DeviceView {
    std::string_view device_key;
    std::string_view hardware_id;
};

struct PackageView {
    std::string_view package_id;
    std::span<const std::string_view> hardware_ids;
};

struct CandidateEdge {
    std::string device_key;
    std::string package_id;
    std::string hardware_id;
};

[[nodiscard]] bool is_lower_sha256(std::string_view value) noexcept;
[[nodiscard]] bool is_bounded_token(std::string_view value, std::size_t max_chars = 256) noexcept;
[[nodiscard]] std::string normalize_hardware_id(std::string_view value);
[[nodiscard]] bool validate_evidence(const EvidenceView& evidence) noexcept;
[[nodiscard]] bool read_only_action_allowed(std::string_view action) noexcept;
[[nodiscard]] std::vector<CandidateEdge> build_exact_candidates(
    std::span<const DeviceView> devices,
    std::span<const PackageView> packages);

} // namespace oplague::frameworks
