import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ui_theme import (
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
    def test_only_the_dak_palette_is_available(self):
        self.assertEqual(set(PALETTES), {"dak"})
        palette = palette_for("dak")
        self.assertEqual(palette["bg"], "#050505")
        self.assertEqual(palette["surface"], "#141414")
        self.assertEqual(palette["elevated"], "#1F1F1F")
        self.assertEqual(palette["fg"], "#FFFFFF")
        self.assertEqual(palette["secondary"], "#F5EED6")
        self.assertEqual(palette["muted"], "#D4D4D4")
        self.assertEqual(palette["brand"], "#FFE600")
        self.assertEqual(palette["brand_hover"], "#E09F00")
        self.assertEqual(palette["border"], "#4A4A4A")
        self.assertEqual(palette["selection"], "#2E2E2E")
        self.assertEqual(palette["glass"], "#141414")
        self.assertEqual(palette["glass_elevated"], "#1F1F1F")
        self.assertEqual(palette["glass_border"], "#4A4A4A")
        self.assertEqual(palette["gold_glint"], "#FFE600")
        self.assertEqual(palette["gold_soft"], "#2E2E2E")
        self.assertEqual(palette["progress_track"], "#2E2E2E")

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

    def test_semantic_statuses_use_canonical_dak_tokens_and_explicit_labels(self):
        palette = palette_for()
        expected = {
            "success": "#CCA000",
            "warning": "#FFE600",
            "error": "#A66A00",
            "info": "#F5EED6",
            "brand": "#FFE600",
            "blue": "#FFE600",
            "red": "#FFC400",
        }
        for token, color in expected.items():
            with self.subTest(token=token):
                self.assertEqual(palette[token], color)
        self.assertEqual(palette["on_blue"], "#0A0A0A")
        self.assertEqual(palette["on_red"], "#0A0A0A")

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


