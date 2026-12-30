from __future__ import annotations

import unittest
from pathlib import Path

from oplag.compiler import build_manifest, manifest_json


ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / "examples" / "ventu-audio-quality-worker.oplag"


class VentuAudioQualityProfileTests(unittest.TestCase):
    def setUp(self) -> None:
        self.source = PROFILE.read_text(encoding="utf-8")

    def test_profile_compiles_as_static_v2_capacity_plan(self) -> None:
        manifest = build_manifest(self.source)
        self.assertEqual(manifest["schema"], "oplag.manifest.v2")
        self.assertEqual(manifest["project"]["id"], "ventu.audio_quality_worker")
        self.assertEqual(manifest["execution"]["mode"], "static_cloud_plan_only")
        self.assertEqual(manifest["cloud"]["providers"][0]["provider"], "generic")
        self.assertEqual(len(manifest["cloud"]["resources"]), 6)

    def test_plan_cannot_provision_or_execute_anything(self) -> None:
        manifest = build_manifest(self.source)
        policy = manifest["policy"]
        for key in (
            "allow_network",
            "allow_cloud_provisioning",
            "allow_remote_execution",
            "allow_public_network",
            "allow_secret_export",
            "allow_driver_install",
            "allow_dll_load",
        ):
            self.assertFalse(policy[key], key)
        self.assertTrue(policy["static_inspection_only"])
        execution = manifest["execution"]
        for key in (
            "driver_install_attempted",
            "native_library_loaded",
            "payload_executed",
            "network_accessed",
            "cloud_api_calls",
            "cloud_resources_provisioned",
            "remote_workload_executed",
            "secrets_resolved",
        ):
            self.assertFalse(execution[key], key)

    def test_manifest_is_deterministic_and_locality_is_private(self) -> None:
        first = manifest_json(self.source)
        second = manifest_json(self.source)
        self.assertEqual(first.encode("utf-8"), second.encode("utf-8"))
        ingress = next(
            resource for resource in build_manifest(self.source)["cloud"]["resources"]
            if resource["id"] == "private_ingress"
        )
        self.assertEqual(ingress["exposure"], "private")


if __name__ == "__main__":
    unittest.main()
