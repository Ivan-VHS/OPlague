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
        self.assertEqual(palette["bg"], "#070707")
        self.assertEqual(palette["surface"], "#111315")
        self.assertEqual(palette["elevated"], "#1A1C20")
        self.assertEqual(palette["fg"], "#FFFFFF")
        self.assertEqual(palette["secondary"], "#E5E5E5")
        self.assertEqual(palette["muted"], "#A6A6A6")
        self.assertEqual(palette["brand"], "#FFD400")
        self.assertEqual(palette["brand_hover"], "#FFE45C")
        self.assertEqual(palette["border"], "#34373D")
        self.assertEqual(palette["selection"], "#332A00")
        self.assertEqual(palette["glass"], "#111315")
        self.assertEqual(palette["glass_elevated"], "#1A1C20")
        self.assertEqual(palette["glass_border"], "#34373D")
        self.assertEqual(palette["gold_glint"], "#FFD700")
        self.assertEqual(palette["gold_soft"], "#332A00")
        self.assertEqual(palette["progress_track"], "#292B2F")

    def test_legacy_modes_all_resolve_to_the_same_dak_palette(self):
        expected = palette_for("dak")
        for mode in ("system", "light", "dark", "amber"):
            with self.subTest(mode=mode):
                self.assertEqual(palette_for(mode), expected)
        self.assertEqual(palette_for("system", system_dark=True), expected)
        self.assertEqual(palette_for("system", system_dark=False), expected)

    def test_every_palette_meets_ui_ux_40026_text_contrast(self):
        for name, palette in PALETTES.items():
            self.assertEqual(palette_contrast_issues(palette), [], name)

    def test_semantic_statuses_use_distinct_hues_and_explicit_labels(self):
        palette = palette_for()
        expected = {
            "success": "#2EAD68",
            "warning": "#FFD400",
            "error": "#FF6B72",
            "info": "#6CA8FF",
            "brand": "#FFD400",
            "blue": "#FFD400",
            "red": "#C43A45",
        }
        for token, color in expected.items():
            with self.subTest(token=token):
                self.assertEqual(palette[token], color)
        self.assertEqual(palette["on_blue"], "#070707")
        self.assertEqual(palette["on_red"], "#FFFFFF")

    def test_legacy_user_settings_are_normalized_to_dak(self):
        for old_mode in ("system", "light", "dark", "amber", "dak"):
            with tempfile.TemporaryDirectory() as directory:
                target = Path(directory) / "ui-settings.json"
                target.write_text(json.dumps({"version": 1, "mode": old_mode}), encoding="utf-8")
                with patch("ui_theme._settings_path", return_value=target):
                    _save_preferred_theme(old_mode)
                self.assertEqual(json.loads(target.read_text(encoding="utf-8"))["mode"], "dak")
                self.assertEqual(load_preferred_theme(), "dak")
                self.assertEqual(sorted(path.name for path in Path(directory).iterdir()),
                                 ["ui-settings.json"])

    def test_failed_atomic_replace_preserves_previous_settings(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "ui-settings.json"
            original = '{"version": 1, "mode": "light"}\\n'
            target.write_text(original, encoding="utf-8")
            with patch("ui_theme._settings_path", return_value=target):
                with patch("tools.ui_theme.os.replace", side_effect=OSError("simulated replace failure")):
                    _save_preferred_theme("dark")
            self.assertEqual(target.read_text(encoding="utf-8"), original)
            self.assertEqual(sorted(path.name for path in Path(directory).iterdir()),
                             ["ui-settings.json"])

    def test_theme_saver_rejects_unknown_mode(self):
        with self.assertRaisesRegex(ValueError, "system"):
            _save_preferred_theme("neon")

    def test_preferred_theme_loader_returns_supported_mode(self):
        self.assertEqual(load_preferred_theme(), "dak")

    def test_mora_brand_tokens_are_available_and_contrast_safe(self):
        for name, palette in PALETTES.items():
            self.assertIn('brand', palette, name)
            self.assertIn('brand_hover', palette, name)
            self.assertIn('on_brand', palette, name)
            self.assertIn('brand_secondary', palette, name)
            self.assertGreaterEqual(contrast_ratio(palette['on_brand'], palette['brand']), 4.5, name)
            self.assertGreaterEqual(
                contrast_ratio(palette['on_brand_secondary'], palette['brand_secondary']), 4.5, name
            )
    def test_legacy_modes_keep_the_canonical_dak_tokens(self):
        expected = palette_for("dak")
        for mode in ("system", "light", "dark", "amber"):
            with self.subTest(mode=mode):
                palette = palette_for(mode)
                for token in ("bg", "surface", "elevated", "fg", "secondary",
                              "muted", "blue", "brand", "success", "warning",
                              "error", "info", "red"):
                    self.assertEqual(palette[token], expected[token])

    def test_focus_and_supporting_text_have_semantic_contrast(self):
        for palette in PALETTES.values():
            self.assertGreaterEqual(contrast_ratio(palette["focus"], palette["bg"]), 3.0)
            self.assertGreaterEqual(contrast_ratio(palette["muted"], palette["bg"]), 4.5)
            self.assertNotEqual(palette["blue"], palette["red"])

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


