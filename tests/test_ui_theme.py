import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ui_theme import (
    PALETTES,
    _save_preferred_theme,
    apply_native_backdrop,
    contrast_ratio,
    load_preferred_theme,
    native_backdrop_policy,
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

    def test_state_roles_are_distinct_from_brand_and_include_text_semantics(self):
        palette = palette_for()
        for token in ("success", "warning", "error", "info", "brand", "brand_hover",
                      "on_brand", "brand_secondary", "on_brand_secondary"):
            self.assertIn(token, palette)
            self.assertTrue(palette[token])
        self.assertEqual(len({palette[name] for name in ("success", "warning", "error", "info")}), 4)

    def test_legacy_preferences_are_atomically_normalized_to_dak(self):
        for old_mode in ("system", "light", "dark", "amber", "dak"):
            with self.subTest(mode=old_mode), tempfile.TemporaryDirectory() as directory:
                target = Path(directory) / "ui-settings.json"
                with patch("ui_theme._settings_path", return_value=target):
                    _save_preferred_theme(old_mode)
                self.assertEqual(json.loads(target.read_text(encoding="utf-8"))["mode"], "dak")
                self.assertEqual(sorted(path.name for path in Path(directory).iterdir()),
                                 ["ui-settings.json"])

    def test_theme_saver_rejects_unknown_mode(self):
        with self.assertRaisesRegex(ValueError, "legacy modes"):
            _save_preferred_theme("neon")

    def test_spacing_tokens_are_bounded_and_reject_invalid_indices(self):
        self.assertEqual(tuple(spacing_px(i) for i in range(7)), (4, 8, 12, 16, 24, 32, 48))
        self.assertEqual(spacing_px(100), 48)
        for value in (-1, True, 1.5):
            with self.subTest(value=value), self.assertRaises(ValueError):
                spacing_px(value)

    def test_native_backdrop_keeps_a_solid_portable_fallback(self):
        self.assertEqual(native_backdrop_policy("win32"), "mica")
        self.assertEqual(native_backdrop_policy("linux"), "opaque")
        self.assertEqual(native_backdrop_policy("darwin"), "opaque")
        if __import__("sys").platform != "win32":
            self.assertFalse(apply_native_backdrop(object()))


if __name__ == "__main__":
    unittest.main()
