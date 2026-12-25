from __future__ import annotations

import json
import unittest

from tools.gpu_backend_evidence import ReportError, inspect_report_bytes, validate_report


def report() -> dict[str, object]:
    return {
        "schema": "pytyliki.gpu-backend-inventory.v1",
        "provider": "pytyliki-gpu-probe",
        "cpu_backend": "cpu-simd-parallel",
        "cpu_simd_feature_bits": 3,
        "logical_processors": 8,
        "recommended_workers": 8,
        "cpu_memory_budget_bytes": 268435456,
        "vulkan_compiled": True,
        "vulkan_available": True,
        "vulkan_hardware_accelerated": False,
        "vulkan_device_type": "cpu_software",
        "vulkan_device_name": "lavapipe",
        "vulkan_device_local_heap_bytes": 536870912,
        "cuda_driver_compiled": False,
        "cuda_driver_available": False,
        "cuda_driver_device_name": "",
        "cuda_driver_device_memory_bytes": 0,
        "d3d12_compiled": False,
        "d3d12_available": False,
        "d3d12_hardware_accelerated": False,
        "d3d12_warp_software_adapter": False,
        "d3d12_adapter_name": "",
        "d3d12_local_memory_budget_bytes": 0,
        "d3d12_local_memory_usage_bytes": 0,
        "native_provider_count": 1,
        "hardware_provider_count": 0,
        "software_provider_count": 2,
        "controls_performed": False,
    }


class NativeGpuEvidenceTests(unittest.TestCase):
    def test_software_vulkan_is_not_counted_as_hardware(self) -> None:
        raw = json.dumps(report(), separators=(",", ":")).encode("utf-8")
        evidence = inspect_report_bytes(raw)
        self.assertEqual(evidence["schema"], "oplage.gpu-backend-evidence.v1")
        self.assertEqual(evidence["native_provider_count"], 1)
        self.assertEqual(evidence["hardware_provider_count"], 0)
        self.assertEqual(evidence["software_provider_count"], 2)
        self.assertFalse(evidence["controls_performed"])
        self.assertEqual(len(evidence["source_report_sha256"]), 64)

    def test_warp_must_not_claim_hardware(self) -> None:
        value = report()
        value.update({
            "vulkan_compiled": False,
            "vulkan_available": False,
            "vulkan_hardware_accelerated": False,
            "vulkan_device_type": "unavailable",
            "vulkan_device_name": "",
            "vulkan_device_local_heap_bytes": 0,
            "d3d12_compiled": True,
            "d3d12_available": True,
            "d3d12_hardware_accelerated": True,
            "d3d12_warp_software_adapter": True,
            "d3d12_adapter_name": "Microsoft WARP",
            "d3d12_local_memory_budget_bytes": 1024,
            "d3d12_local_memory_usage_bytes": 0,
            "native_provider_count": 1,
            "hardware_provider_count": 1,
            "software_provider_count": 1,
        })
        with self.assertRaises(ReportError):
            validate_report(value)

    def test_provider_counts_must_match_flags(self) -> None:
        value = report()
        value["hardware_provider_count"] = 1
        with self.assertRaises(ReportError):
            validate_report(value)

    def test_unavailable_provider_cannot_publish_device_values(self) -> None:
        value = report()
        value["vulkan_available"] = False
        with self.assertRaises(ReportError):
            validate_report(value)

    def test_unclassified_software_d3d12_provider_is_rejected(self) -> None:
        value = report()
        value.update({
            "vulkan_compiled": False,
            "vulkan_available": False,
            "vulkan_hardware_accelerated": False,
            "vulkan_device_type": "unavailable",
            "vulkan_device_name": "",
            "vulkan_device_local_heap_bytes": 0,
            "d3d12_compiled": True,
            "d3d12_available": True,
            "d3d12_hardware_accelerated": False,
            "d3d12_warp_software_adapter": False,
            "d3d12_adapter_name": "Unclassified software adapter",
            "native_provider_count": 1,
            "hardware_provider_count": 0,
            "software_provider_count": 1,
        })
        with self.assertRaises(ReportError):
            validate_report(value)

    def test_duplicate_json_fields_are_rejected(self) -> None:
        raw = b'{"schema":"pytyliki.gpu-backend-inventory.v1","schema":"bad"}'
        with self.assertRaises(ReportError):
            inspect_report_bytes(raw)


if __name__ == "__main__":
    unittest.main()
