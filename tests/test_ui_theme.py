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
    _save_preferred_theme,
    contrast_ratio,
    load_preferred_theme,
    native_backdrop_policy,
    palette_contrast_issues,
    palette_for,
)


class OPlagueMoraThemeTests(unittest.TestCase):
    def test_canonical_palettes_are_mora_light_and_dark(self):
        self.assertTrue({"dark", "light", "mora", "dak"}.issubset(PALETTES))
        dark = palette_for("dark")
        light = palette_for("light")
        self.assertEqual(dark["bg"], "#0B0C0E")
        self.assertEqual(dark["surface"], "#181B20")
        self.assertEqual(dark["brand"], "#D7A34A")
        self.assertEqual(light["bg"], "#EDE7DC")
        self.assertEqual(light["surface"], "#F8F4EC")
        self.assertEqual(light["brand"], "#835719")

    def test_legacy_theme_names_resolve_without_new_palettes(self):
        self.assertEqual(palette_for("dak")["mode"], "dark")
        self.assertEqual(palette_for("mora")["mode"], "dark")
        self.assertEqual(palette_for("amber")["mode"], "dark")
        self.assertEqual(palette_for("dawn")["mode"], "light")
        self.assertEqual(palette_for("sunset")["mode"], "light")
        self.assertEqual(palette_for("night")["mode"], "dark")

    def test_system_mode_is_deterministic_when_os_value_is_supplied(self):
        self.assertEqual(palette_for("system", system_dark=True)["mode"], "dark")
        self.assertEqual(palette_for("system", system_dark=False)["mode"], "light")

    def test_every_canonical_palette_has_accessible_status_and_brand_pairs(self):
        for mode in ("dark", "light"):
            palette = palette_for(mode)
            self.assertEqual(palette_contrast_issues(palette), [], mode)
            self.assertGreaterEqual(contrast_ratio(palette["on_brand"], palette["brand"]), 4.5, mode)
            self.assertGreaterEqual(contrast_ratio(palette["on_brand_secondary"], palette["brand_secondary"]), 4.5, mode)
            self.assertGreaterEqual(contrast_ratio(palette["muted"], palette["bg"]), 4.5, mode)

    def test_unknown_theme_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "MORA"):
            palette_for("neon")

    def test_preferences_write_and_read_only_canonical_modes(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "ui-settings.json"
            with patch("ui_theme._settings_path", return_value=target):
                _save_preferred_theme("light")
                self.assertEqual(json.loads(target.read_text(encoding="utf-8"))["mode"], "light")
                self.assertEqual(load_preferred_theme(), "light")
                _save_preferred_theme("dak")
                self.assertEqual(json.loads(target.read_text(encoding="utf-8"))["mode"], "dark")
                self.assertEqual(load_preferred_theme(), "dark")

    def test_legacy_settings_are_migrated_when_saved(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "ui-settings.json"
            target.write_text(json.dumps({"version": 1, "mode": "amber"}), encoding="utf-8")
            with patch("ui_theme._settings_path", return_value=target):
                self.assertEqual(load_preferred_theme(), "dark")
                _save_preferred_theme(load_preferred_theme())
                self.assertEqual(json.loads(target.read_text(encoding="utf-8"))["mode"], "dark")

    def test_failed_atomic_replace_preserves_existing_settings(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "ui-settings.json"
            original = '{"version": 1, "mode": "light"}\n'
            target.write_text(original, encoding="utf-8")
            with patch("ui_theme._settings_path", return_value=target):
                with patch("tools.ui_theme.os.replace", side_effect=OSError("simulated replace failure")):
                    _save_preferred_theme("dark")
            self.assertEqual(target.read_text(encoding="utf-8"), original)
            self.assertEqual(sorted(path.name for path in Path(directory).iterdir()), ["ui-settings.json"])

    def test_native_backdrop_uses_portable_fallback(self):
        self.assertEqual(native_backdrop_policy("win32"), "mica")
        self.assertEqual(native_backdrop_policy("linux"), "opaque")
        self.assertEqual(native_backdrop_policy("darwin"), "opaque")


if __name__ == "__main__":
    unittest.main()
