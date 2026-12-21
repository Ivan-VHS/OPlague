import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ui_theme import (
    MATERIAL_TOKENS,
    PALETTES,
    _save_preferred_theme,
    contrast_ratio,
    load_preferred_theme,
    palette_contrast_issues,
    palette_for,
    spacing_px,
)


class OPlagueThemeTests(unittest.TestCase):
    def test_one_fixed_technical_atlas_palette_is_canonical(self):
        self.assertEqual(set(PALETTES), {"dak"})
        palette = palette_for("dak")
        self.assertEqual(palette["bg"], "#081B29")
        self.assertEqual(palette["surface"], "#102B3D")
        self.assertEqual(palette["elevated"], "#17384B")
        self.assertEqual(palette["fg"], "#EDF4F7")
        self.assertEqual(palette["brand"], "#7EB9D1")
        self.assertEqual(palette["brand_secondary"], "#F0C27B")

    def test_legacy_theme_names_resolve_to_the_same_fixed_palette(self):
        expected = palette_for("dak")
        for mode in ("system", "light", "dark", "amber"):
            with self.subTest(mode=mode):
                self.assertEqual(palette_for(mode), expected)
        self.assertEqual(palette_for("system", system_dark=True), expected)
        self.assertEqual(palette_for("system", system_dark=False), expected)
        self.assertEqual(load_preferred_theme(), "dak")

    def test_every_semantic_text_pair_meets_wcag_aa(self):
        palette = palette_for()
        self.assertEqual(palette_contrast_issues(palette), [])
        for foreground, background in (
            ("fg", "bg"), ("fg", "surface"), ("muted", "bg"),
            ("on_blue", "blue"), ("on_red", "red"),
            ("on_brand", "brand"), ("on_brand_secondary", "brand_secondary"),
        ):
            self.assertGreaterEqual(
                contrast_ratio(palette[foreground], palette[background]),
                4.5,
                f"{foreground} on {background}",
            )

    def test_state_roles_are_distinct_and_have_explicit_names(self):
        palette = palette_for()
        for token in (
            "success", "warning", "error", "info", "brand",
            "brand_hover", "on_brand", "brand_secondary", "on_brand_secondary",
        ):
            self.assertTrue(palette[token], token)
        self.assertEqual(
            len({palette[name] for name in ("success", "warning", "error", "info")}),
            4,
        )

    def test_legacy_preferences_are_normalized_to_the_single_theme(self):
        for mode in ("system", "light", "dark", "amber", "dak"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as directory:
                target = Path(directory) / "ui-settings.json"
                with patch("tools.ui_theme._settings_path", return_value=target):
                    _save_preferred_theme(mode)
                self.assertEqual(json.loads(target.read_text(encoding="utf-8")),
                                 {"version": 1, "theme": "dak"})

    def test_unknown_theme_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "dak"):
            palette_for("neon")

    def test_application_compatibility_entry_point_is_exported(self):
        from tools.ui_theme import apply_ui_theme
        self.assertTrue(callable(apply_ui_theme))



    def test_retro_future_shell_materials_do_not_redefine_semantic_brand_colors(self):
        self.assertEqual(MATERIAL_TOKENS["chassis"], "#0B1118")
        self.assertEqual(MATERIAL_TOKENS["frame"], "#111C26")
        self.assertEqual(MATERIAL_TOKENS["surface_opaque"], "#151F29")
        self.assertEqual(MATERIAL_TOKENS["target_min_px"], 44)
        self.assertEqual(MATERIAL_TOKENS["softkey_height_px"], 44)
        self.assertEqual(palette_for("dak")["brand"], "#FFD400")
        self.assertEqual(palette_for("dak")["red"], "#C43A45")

    def test_native_backdrop_uses_windows_mica_with_portable_fallback(self):
        self.assertEqual(native_backdrop_policy("win32"), "mica")
        self.assertEqual(native_backdrop_policy("linux"), "opaque")
        self.assertEqual(native_backdrop_policy("darwin"), "opaque")
        if __import__("sys").platform != "win32":
            self.assertFalse(apply_native_backdrop(object()))


if __name__ == "__main__":
    unittest.main()
