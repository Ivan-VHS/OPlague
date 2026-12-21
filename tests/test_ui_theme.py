import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ui_theme import (
    BASE_FONT_PT,
    TITLE_FONT_PT,
    SECTION_FONT_PT,
    LABEL_FRAME_FONT_PT,
    MONO_FONT_PT,
    PALETTES,
    apply_native_backdrop,
    native_backdrop_policy,
    _save_preferred_theme,
    contrast_ratio,
    load_preferred_theme,
    palette_contrast_issues,
    palette_for,
)


class OPlagueThemeTests(unittest.TestCase):
    def test_typography_uses_a_bounded_desktop_point_scale(self):
        self.assertEqual(BASE_FONT_PT, 10)
        self.assertGreaterEqual(TITLE_FONT_PT, 18)
        self.assertLessEqual(TITLE_FONT_PT, 24)
        for size in (SECTION_FONT_PT, LABEL_FRAME_FONT_PT, MONO_FONT_PT):
            with self.subTest(size=size):
                self.assertGreaterEqual(size, 9)
                self.assertLessEqual(size, 14)

    def test_only_the_dak_palette_is_available(self):
        self.assertEqual(set(PALETTES), {"dak"})
        palette = palette_for("dak")
        expected = {
            "imperial_blue": "#0A2463",
            "strawberry_red": "#FB3640",
            "charcoal": "#605F5E",
            "cerulean": "#247BA0",
            "alabaster_grey": "#E2E2E2",
        }
        for token, color in expected.items():
            with self.subTest(token=token):
                self.assertEqual(palette[token], color)

    def test_material_roles_preserve_opaque_precision_surfaces(self):
        palette = palette_for()
        self.assertEqual(palette["bg"], "#0A2463")
        self.assertEqual(palette["blue_hover"], "#0A2463")
        self.assertEqual(palette["surface"], "#605F5E")
        self.assertEqual(palette["elevated"], "#605F5E")
        self.assertEqual(palette["glass"], "#605F5E")
        self.assertEqual(palette["glass_elevated"], "#605F5E")
        self.assertEqual(palette["glass_border"], "#E2E2E2")
        self.assertEqual(palette["editor"], "#605F5E")
        self.assertEqual(palette["editor_text"], "#E2E2E2")

    def test_legacy_modes_resolve_to_the_same_product_palette(self):
        expected = palette_for("dak")
        for mode in ("system", "light", "dark", "amber"):
            with self.subTest(mode=mode):
                palette = palette_for(mode)
                self.assertEqual(palette["bg"], dominant)
                self.assertEqual(palette["dominant"], dominant)
                self.assertEqual(palette["structure"], structure)
                self.assertEqual(palette["cta"], cta)
                self.assertEqual(palette["mode"], mode)
                self.assertEqual(palette["surface"], palette["glass"])
                self.assertEqual(palette["elevated"], palette["glass_elevated"])
                self.assertEqual(palette_contrast_issues(palette), [])
                self.assertGreaterEqual(contrast_ratio(palette["on_brand"], palette["brand"]), 4.5)
                self.assertGreaterEqual(contrast_ratio(palette["muted"], palette["bg"]), 4.5)

    def test_text_and_focus_pairs_meet_contrast_contract(self):
        palette = palette_for()
        self.assertEqual(palette_contrast_issues(palette), [])
        self.assertGreaterEqual(contrast_ratio(palette["fg"], palette["bg"]), 4.5)
        self.assertGreaterEqual(contrast_ratio(palette["fg"], palette["surface"]), 4.5)
        self.assertGreaterEqual(contrast_ratio(palette["on_brand"], palette["brand"]), 4.5)
        self.assertGreaterEqual(contrast_ratio(palette["focus"], palette["surface"]), 3.0)

    def test_status_hues_are_non_text_signals(self):
        palette = palette_for()
        self.assertEqual(palette["warning"], "#FB3640")
        self.assertEqual(palette["error"], "#FB3640")
        self.assertEqual(palette["info"], "#247BA0")
        self.assertEqual(palette["success"], "#E2E2E2")
        self.assertLess(contrast_ratio(palette["error"], palette["surface"]), 4.5)
        self.assertLess(contrast_ratio(palette["info"], palette["surface"]), 4.5)
        self.assertGreaterEqual(contrast_ratio(palette["warning"], palette["bg"]), 3.0)
        self.assertGreaterEqual(contrast_ratio(palette["error"], palette["bg"]), 3.0)
        self.assertGreaterEqual(contrast_ratio(palette["info"], palette["bg"]), 3.0)

    def test_legacy_settings_keep_the_existing_dak_storage_key(self):
        for old_mode in ("system", "light", "dark", "amber", "dak"):
            with tempfile.TemporaryDirectory() as directory:
                target = Path(directory) / "ui-settings.json"
                target.write_text(json.dumps({"version": 1, "mode": old_mode}), encoding="utf-8")
                with patch("ui_theme._settings_path", return_value=target):
                    _save_preferred_theme(old_mode)
                    self.assertEqual(load_preferred_theme(), expected)
                self.assertEqual(sorted(path.name for path in Path(directory).iterdir()),
                                 ["ui-settings.json"])

    def test_failed_atomic_replace_preserves_previous_settings(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "ui-settings.json"
            original = '{"version": 1, "mode": "light"}\n'
            target.write_text(original, encoding="utf-8")
            with patch("ui_theme._settings_path", return_value=target):
                with patch("tools.ui_theme.os.replace", side_effect=OSError("simulated replace failure")):
                    _save_preferred_theme("dark")
            self.assertEqual(target.read_text(encoding="utf-8"), original)
            self.assertEqual(sorted(path.name for path in Path(directory).iterdir()),
                             ["ui-settings.json"])

    def test_unknown_theme_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "triad"):
            palette_for("neon")
        with self.assertRaisesRegex(ValueError, "triad"):
            _save_preferred_theme("neon")

    def test_preferred_theme_loader_returns_compatible_mode_key(self):
        self.assertEqual(load_preferred_theme(), "dak")

    def test_brand_tokens_remain_contrast_safe(self):
        for name, palette in PALETTES.items():
            with self.subTest(palette=name):
                self.assertGreaterEqual(contrast_ratio(palette["on_brand"], palette["brand"]), 4.5)
                self.assertGreaterEqual(
                    contrast_ratio(palette["on_brand_secondary"], palette["brand_secondary"]), 4.5
                )

    def test_unknown_theme_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "dak"):
            palette_for("neon")

    def test_native_backdrop_uses_windows_mica_with_portable_fallback(self):
        self.assertEqual(native_backdrop_policy("win32"), "mica")
        self.assertEqual(native_backdrop_policy("linux"), "opaque")
        self.assertEqual(native_backdrop_policy("darwin"), "opaque")
        if __import__("sys").platform != "win32":
            self.assertFalse(apply_native_backdrop(object()))


if __name__ == "__main__":
    unittest.main()
