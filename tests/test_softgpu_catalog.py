from __future__ import annotations
import unittest
from tools.softgpu_catalog import CatalogError, load_catalog, selectable_profiles, select_model, select_profile, validate_catalog

class SoftwareGpuCatalogTests(unittest.TestCase):
    def test_nvidia_head_and_two_predecessors(self):
        self.assertEqual([p["generation"] for p in selectable_profiles("nvidia", load_catalog())], [5, 4, 3])
    def test_amd_head_and_two_predecessors(self):
        self.assertEqual([p["generation"] for p in selectable_profiles("amd", load_catalog())], [4, 3, 2])
    def test_rejects_unknown_or_too_old_profile(self):
        with self.assertRaises(CatalogError):
            select_profile("nvidia", "nvidia-geforce-rtx-20-turing", load_catalog())

    def test_catalog_exposes_selectable_card_models(self):
        profiles = selectable_profiles("nvidia", load_catalog())
        rtx30 = next(item for item in profiles if item["generation"] == 3)
        self.assertIn("GeForce RTX 3090", rtx30["models"])
        amd = selectable_profiles("amd", load_catalog())
        rdna3 = next(item for item in amd if item["generation"] == 3)
        self.assertIn("Radeon RX 7900 XTX", rdna3["models"])


    def test_selects_exact_model_from_eligible_profile(self):
        selected = select_model(
            "nvidia",
            "nvidia-geforce-rtx-30-ampere",
            "GeForce RTX 3090",
            load_catalog(),
        )
        self.assertEqual(selected["selected_model"], "GeForce RTX 3090")
        self.assertEqual(selected["selection_kind"], "compatibility_target_only")

    def test_rejects_model_outside_selected_profile(self):
        with self.assertRaises(CatalogError):
            select_model(
                "nvidia",
                "nvidia-geforce-rtx-30-ampere",
                "GeForce RTX 4090",
                load_catalog(),
            )

    def test_rejects_boolean_generation(self):
        catalog = load_catalog()
        invalid = {**catalog, "profiles": [dict(catalog["profiles"][0])]}
        invalid["profiles"][0]["generation"] = True
        with self.assertRaises(CatalogError):
            validate_catalog(invalid)
    def test_rejects_inconsistent_vendor_heads(self):
        catalog = load_catalog()
        invalid = {**catalog, "profiles": [dict(p) for p in catalog["profiles"]]}
        invalid["profiles"][1]["catalog_head_generation"] = 6
        with self.assertRaises(CatalogError):
            validate_catalog(invalid)

if __name__ == "__main__":
    unittest.main()
