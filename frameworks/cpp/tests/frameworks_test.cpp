#include "oplage/frameworks.hpp"

#include <array>
#include <cassert>
#include <string_view>

using namespace oplague::frameworks;

int main() {
    constexpr std::string_view digest =
        "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa";
    const EvidenceView evidence{
        "oplague.frameworks.v1", "OPlague", "pnp.inventory",
        "device.snapshot", digest, 4096, ValidationState::valid
    };
    assert(validate_evidence(evidence));
    assert(!read_only_action_allowed("install-driver"));
    assert(read_only_action_allowed("inspect"));

    constexpr std::array<std::string_view, 2> ids{
        "PCI\\VEN_1234&DEV_5678", "PCI\\VEN_ABCD&DEV_0001"
    };
    const std::array packages{PackageView{"pkg-a", ids}};
    const std::array devices{
        DeviceView{"dev-1", " pci\\ven_1234&dev_5678 "},
        DeviceView{"dev-2", "PCI\\VEN_1234&DEV_9999"}
    };
    const auto edges = build_exact_candidates(devices, packages);
    assert(edges.size() == 1);
    assert(edges.front().device_key == "dev-1");
    assert(edges.front().meaning == ""); // Candidate semantics are carried by the contract, not a verdict field.
    return 0;
}
