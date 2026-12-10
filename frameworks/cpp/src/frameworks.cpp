#include "oplage/frameworks.hpp"

#include <algorithm>
#include <array>
#include <cctype>
#include <set>
#include <stdexcept>
#include <tuple>
#include <unordered_map>

namespace oplague::frameworks {
namespace {
constexpr std::string_view expected_schema = "oplague.frameworks.v1";

bool is_hex_lower(char value) noexcept {
    return (value >= '0' && value <= '9') || (value >= 'a' && value <= 'f');
}
} // namespace

bool is_lower_sha256(std::string_view value) noexcept {
    return value.size() == 64 && std::all_of(value.begin(), value.end(), is_hex_lower);
}

bool is_bounded_token(std::string_view value, std::size_t max_chars) noexcept {
    if (value.empty() || value.size() > max_chars) return false;
    return std::all_of(value.begin(), value.end(), [](unsigned char ch) {
        return (ch >= 'a' && ch <= 'z') || (ch >= 'A' && ch <= 'Z') ||
               (ch >= '0' && ch <= '9') || ch == '.' || ch == '_' || ch == '-';
    });
}

std::string normalize_hardware_id(std::string_view value) {
    if (value.empty() || value.size() > 512)
        throw std::invalid_argument("hardware identifier is empty or too long");

    std::size_t first = 0;
    std::size_t last = value.size();
    while (first < last && value[first] == ' ') ++first;
    while (last > first && value[last - 1] == ' ') --last;
    if (first == last) throw std::invalid_argument("hardware identifier is blank");

    std::string normalized;
    normalized.reserve(last - first);
    for (std::size_t index = first; index < last; ++index) {
        const auto ch = static_cast<unsigned char>(value[index]);
        if (ch <= 0x20U || ch >= 0x7fU)
            throw std::invalid_argument("hardware identifier must be printable ASCII without embedded whitespace");
        normalized.push_back(static_cast<char>(std::toupper(ch)));
    }
    return normalized;
}

bool validate_evidence(const EvidenceView& evidence) noexcept {
    if (evidence.schema != expected_schema) return false;
    if (!is_bounded_token(evidence.provider) || !is_bounded_token(evidence.source_id)) return false;
    if (!is_bounded_token(evidence.kind, 128) || !is_lower_sha256(evidence.sha256)) return false;
    if (evidence.payload_bytes > max_payload_bytes) return false;
    return evidence.state == ValidationState::valid ||
           evidence.state == ValidationState::invalid ||
           evidence.state == ValidationState::unknown ||
           evidence.state == ValidationState::unavailable;
}

bool read_only_action_allowed(std::string_view action) noexcept {
    constexpr std::array allowed{
        std::string_view{"inspect"},
        std::string_view{"compare"},
        std::string_view{"export-report"},
        std::string_view{"validate-package"},
        std::string_view{"verify-evidence"}
    };
    return std::find(allowed.begin(), allowed.end(), action) != allowed.end();
}

std::vector<CandidateEdge> build_exact_candidates(
    std::span<const DeviceView> devices,
    std::span<const PackageView> packages) {
    if (devices.size() > max_evidence_items || packages.size() > max_evidence_items)
        throw std::length_error("graph input exceeds record limit");

    std::unordered_map<std::string, std::vector<std::string>> device_index;
    device_index.reserve(devices.size());
    for (const auto& device : devices) {
        if (!is_bounded_token(device.device_key))
            throw std::invalid_argument("invalid device key");
        if (device.hardware_id.empty()) continue;
        const auto id = normalize_hardware_id(device.hardware_id);
        device_index[id].emplace_back(device.device_key);
    }

    std::vector<CandidateEdge> output;
    std::set<std::tuple<std::string, std::string, std::string>> unique;
    std::size_t inspected_hardware_ids = 0;

    for (const auto& package : packages) {
        if (!is_bounded_token(package.package_id))
            throw std::invalid_argument("invalid package identifier");
        if (package.hardware_ids.size() > max_hardware_ids)
            throw std::length_error("package hardware ID count exceeds limit");

        for (const auto raw_id : package.hardware_ids) {
            if (++inspected_hardware_ids > max_hardware_ids)
                throw std::length_error("total hardware ID input exceeds limit");
            const auto wanted = normalize_hardware_id(raw_id);
            const auto matched = device_index.find(wanted);
            if (matched == device_index.end()) continue;

            for (const auto& device_key : matched->second) {
                auto key = std::make_tuple(device_key, std::string{package.package_id}, wanted);
                if (!unique.insert(key).second) continue;
                output.push_back(CandidateEdge{device_key, std::string{package.package_id}, wanted});
                if (output.size() > max_evidence_items)
                    throw std::length_error("candidate edge count exceeds limit");
            }
        }
    }

    std::sort(output.begin(), output.end(), [](const auto& left, const auto& right) {
        return std::tie(left.device_key, left.package_id, left.hardware_id) <
               std::tie(right.device_key, right.package_id, right.hardware_id);
    });
    return output;
}

} // namespace oplague::frameworks
