from __future__ import annotations

import json
import unittest
from pathlib import Path

from oplag.compiler import build_manifest


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "examples" / "offline-compute-fabric.oplag"


class OfflineComputeFabricOplagTests(unittest.TestCase):
    def test_static_offline_profile_compiles_deterministically(self) -> None:
        source = SOURCE.read_text(encoding="utf-8")
        first = build_manifest(source)
        second = build_manifest(source)

        self.assertEqual(first, second)
        self.assertEqual(first["schema"], "oplag.manifest.v1")
        self.assertEqual(first["project"]["id"], "duck.offline.compute")
        self.assertEqual(first["execution"]["mode"], "static_inspection_only")
        self.assertFalse(first["policy"]["allow_network"])
        self.assertFalse(first["policy"]["allow_driver_install"])
        self.assertFalse(first["policy"]["allow_dll_load"])
        self.assertFalse(first["execution"]["driver_install_attempted"])
        self.assertFalse(first["execution"]["native_library_loaded"])
        self.assertFalse(first["execution"]["payload_executed"])
        self.assertFalse(first["execution"]["network_accessed"])

    def test_runtime_policy_is_local_first_and_never_claims_acceleration(self) -> None:
        profile_path = ROOT / "examples" / "compute-fabric" / "offline-runtime.v1.json"
        policy_path = ROOT / "examples" / "compute-fabric" / "device-policy.v1.json"
        profile = json.loads(profile_path.read_text(encoding="utf-8"))
        policy = json.loads(policy_path.read_text(encoding="utf-8"))

        self.assertEqual(profile["mode"], "local-only")
        self.assertFalse(profile["cloud_control_plane"])
        self.assertFalse(profile["network_access"])
        self.assertFalse(profile["remote_execution"])
        self.assertEqual(
            profile["provider_preference"],
            ["gpu_local", "npu_local", "cpu_simd", "cpu_reference"],
        )
        self.assertTrue(profile["cpu_fallback"]["enabled"])
        self.assertFalse(profile["hardware_acceleration_claims"]["enabled_by_profile"])
        self.assertTrue(profile["hardware_acceleration_claims"]["require_runtime_probe"])
        self.assertTrue(policy["local_devices_only"])
        self.assertFalse(policy["remote_devices_allowed"])
        self.assertFalse(policy["driver_install_allowed"])
        self.assertFalse(policy["dynamic_library_load_allowed"])


if __name__ == "__main__":
    unittest.main()
