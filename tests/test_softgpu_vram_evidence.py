from __future__ import annotations
import json
import unittest
from tools.softgpu_vram_evidence import ReportError, inspect_report_bytes, validate_report

def valid_report() -> dict[str, object]:
    return {
        "schema": "pytyliki.softgpu-vram-report.v1",
        "provider": "pytyliki-softgpu-vram",
        "backend": "cpu-paged",
        "backing": "pageable_system_memory",
        "logical_capacity_bytes": 34359738368,
        "reserved_bytes": 196608,
        "committed_host_bytes": 65536,
        "host_budget_bytes": 268435456,
        "system_memory_backed_bytes": 65536,
        "dedicated_vram_bytes": 0,
        "disk_backed_bytes": 0,
        "page_size_bytes": 65536,
        "allocation_count": 1,
        "physical_device_present": False,
        "hardware_accelerated": False,
        "host_memory_pinned": False,
        "controls_performed": False,
    }

class SoftwareGpuVramEvidenceTests(unittest.TestCase):
    def test_valid_report_stays_host_backed(self):
        raw = json.dumps(valid_report(), separators=(",", ":")).encode()
        evidence = inspect_report_bytes(raw)
        self.assertEqual(evidence["logical_capacity_bytes"], 34359738368)
        self.assertEqual(evidence["committed_host_bytes"], 65536)
        self.assertEqual(evidence["dedicated_vram_bytes"], 0)
        self.assertFalse(evidence["hardware_accelerated"])
    def test_fake_dedicated_vram_is_rejected(self):
        report = valid_report()
        report["dedicated_vram_bytes"] = 34359738368
        with self.assertRaises(ReportError):
            validate_report(report)
    def test_committed_pages_cannot_exceed_budget(self):
        report = valid_report()
        report["committed_host_bytes"] = 536870912
        report["system_memory_backed_bytes"] = 536870912
        with self.assertRaises(ReportError):
            validate_report(report)
    def test_virtual_capacity_is_capped(self):
        report = valid_report()
        report["logical_capacity_bytes"] = 34359738369
        with self.assertRaises(ReportError):
            validate_report(report)
    def test_hardware_acceleration_claim_is_rejected(self):
        report = valid_report()
        report["hardware_accelerated"] = True
        with self.assertRaises(ReportError):
            validate_report(report)
    def test_duplicate_json_fields_are_rejected(self):
        raw = b'{"schema":"pytyliki.softgpu-vram-report.v1","schema":"other"}'
        with self.assertRaises(ReportError):
            inspect_report_bytes(raw)

if __name__ == "__main__":
    unittest.main()
