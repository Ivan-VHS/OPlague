import json
import unittest
from pathlib import Path

from ui_theme import contrast_ratio

ROOT = Path(__file__).resolve().parents[1]


class VerdantSecurityPaletteContractTests(unittest.TestCase):
    def test_machine_readable_palette_declares_verdant_dark_and_light_modes(self):
        data = json.loads((ROOT / "design-system" / "product-palette.v2.json").read_text(encoding="utf-8"))
        self.assertEqual(data["product"], "OPlague")
        self.assertEqual(data["direction"], "Verdant Security")
        dark, light = data["semantic"]["dark"], data["semantic"]["light"]
        self.assertEqual(dark["page"], "#0C1110")
        self.assertEqual(dark["surface"], "#151D1B")
        self.assertEqual(dark["elevated"], "#202B27")
        self.assertEqual(dark["accent"], "#59D99E")
        self.assertEqual(light["page"], "#F1F6F3")
        self.assertEqual(light["accent"], "#236D4E")

    def test_text_action_and_focus_pairs_meet_accessible_contrast(self):
        data = json.loads((ROOT / "design-system" / "product-palette.v2.json").read_text(encoding="utf-8"))
        for mode in ("dark", "light"):
            palette = data["semantic"][mode]
            self.assertGreaterEqual(contrast_ratio(palette["text"], palette["page"]), 4.5)
            self.assertGreaterEqual(contrast_ratio(palette["muted"], palette["surface"]), 4.5)
            self.assertGreaterEqual(contrast_ratio(palette["onAccent"], palette["accent"]), 4.5)
            self.assertGreaterEqual(contrast_ratio(palette["focus"], palette["page"]), 3.0)

    def test_native_adapters_expose_the_product_palette(self):
        required = {"#0C1110", "#151D1B", "#202B27", "#F3F8F5", "#59D99E", "#3C5149"}
        paths = (
            ROOT / "design-system" / "oplague-imperial-blue.v1.css",
            ROOT / "design-system" / "oplague-imperial-blue.v1.qss",
            ROOT / "apps" / "desktop" / "ui" / "app.slint",
        )
        for path in paths:
            source = path.read_text(encoding="utf-8")
            found = set(__import__("re").findall(r"#[0-9A-Fa-f]{6}", source.upper()))
            self.assertTrue(found, str(path))
            self.assertTrue(required.intersection(found), f"{path} does not expose Verdant tokens")


if __name__ == "__main__":
    unittest.main()
