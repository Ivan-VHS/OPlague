import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ui_theme import (
    NATURAL_TRIADS, PALETTES, apply_native_backdrop,
    native_backdrop_policy, _save_preferred_theme, contrast_ratio,
    load_preferred_theme, palette_contrast_issues, palette_for,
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

    def test_legacy_identifiers_map_to_stable_natural_profiles(self):
        self.assertEqual(palette_for("dak")["mode"], "triad-1-volcanic-amber")
        self.assertEqual(palette_for("system")["mode"], "triad-1-volcanic-amber")
        self.assertEqual(palette_for("dark")["mode"], "triad-1-volcanic-amber")
        self.assertEqual(palette_for("amber")["mode"], "triad-1-volcanic-amber")
        self.assertEqual(palette_for("light")["mode"], "triad-4-alpine-cobalt")

    def test_semantic_statuses_use_canonical_tokens_and_explicit_labels(self):
        palette = palette_for()
        expected = {
            "success": "#CCA000",
            "warning": "#FFC400",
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

    def test_semantic_statuses_remain_distinct_from_the_cta(self):
        for name in NATURAL_TRIADS:
            palette = palette_for(name)
            with self.subTest(name=name):
                self.assertNotEqual(palette["brand"], palette["red"])
                self.assertGreaterEqual(contrast_ratio(palette["on_red"], palette["red"]), 4.5)
                self.assertGreaterEqual(contrast_ratio(palette["success"], palette["bg"]), 4.5)
                self.assertGreaterEqual(contrast_ratio(palette["warning"], palette["bg"]), 4.5)
                self.assertGreaterEqual(contrast_ratio(palette["error"], palette["bg"]), 4.5)
                self.assertGreaterEqual(contrast_ratio(palette["info"], palette["bg"]), 4.5)

    def test_settings_round_trip_preserves_selected_triad(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "ui-settings.json"
            with patch("ui_theme._settings_path", return_value=target):
                _save_preferred_theme("triad-7-ocean-bioluminescence")
                self.assertEqual(load_preferred_theme(), "triad-7-ocean-bioluminescence")
                _save_preferred_theme("light")
                self.assertEqual(load_preferred_theme(), "triad-4-alpine-cobalt")
                self.assertEqual(
                    json.loads(target.read_text(encoding="utf-8"))["mode"],
                    "triad-4-alpine-cobalt",
                )
                self.assertEqual(sorted(path.name for path in Path(directory).iterdir()),
                                 ["ui-settings.json"])

    def test_legacy_settings_are_migrated_without_extra_files(self):
        for old_mode, expected in (
            ("system", "triad-1-volcanic-amber"),
            ("dark", "triad-1-volcanic-amber"),
            ("amber", "triad-1-volcanic-amber"),
            ("dak", "triad-1-volcanic-amber"),
            ("light", "triad-4-alpine-cobalt"),
        ):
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
            original = '{"version": 1, "mode": "light"}\\n'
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

    def test_preferred_theme_loader_returns_supported_mode(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "missing.json"
            with patch("ui_theme._settings_path", return_value=target):
                self.assertEqual(load_preferred_theme(), "triad-1-volcanic-amber")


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
