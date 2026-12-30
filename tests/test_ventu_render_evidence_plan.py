from __future__ import annotations

import unittest
from pathlib import Path

from oplag.compiler import build_manifest, manifest_json


ROOT = Path(__file__).resolve().parents[1]
SOURCE_PATH = ROOT / "examples" / "ventu-render-evidence.oplag"


class VentuRenderEvidencePlanTests(unittest.TestCase):
    def setUp(self) -> None:
        self.source = SOURCE_PATH.read_text(encoding="utf-8")
        self.manifest = build_manifest(self.source)

    def test_plan_is_a_static_v2_render_evidence_topology(self) -> None:
        manifest = self.manifest
        self.assertEqual(manifest["schema"], "oplag.manifest.v2")
        self.assertEqual(manifest["project"]["id"], "ventu.render_evidence")
        self.assertEqual(manifest["execution"]["mode"], "static_cloud_plan_only")
        resources = manifest["cloud"]["resources"]
        kinds = {item["kind"] for item in resources}
        self.assertTrue({"compute", "storage", "queue", "network", "identity",
                         "service", "autoscale", "slo"}.issubset(kinds))

    def test_plan_keeps_network_and_provisioning_disabled(self) -> None:
        self.assertFalse(self.manifest["policy"]["allow_network"])
        self.assertFalse(self.manifest["policy"]["allow_cloud_provisioning"])
        self.assertFalse(self.manifest["policy"]["allow_remote_execution"])
        self.assertFalse(self.manifest["policy"]["allow_public_network"])
        self.assertFalse(self.manifest["policy"]["allow_secret_export"])
        execution = self.manifest["execution"]
        self.assertFalse(execution["network_accessed"])
        self.assertFalse(execution["cloud_api_calls"])
        self.assertFalse(execution["cloud_resources_provisioned"])
        self.assertFalse(execution["remote_workload_executed"])

    def test_static_plan_compilation_is_byte_deterministic(self) -> None:
        first = manifest_json(self.source)
        second = manifest_json(self.source)
        self.assertEqual(first.encode("utf-8"), second.encode("utf-8"))


if __name__ == "__main__":
    unittest.main()
