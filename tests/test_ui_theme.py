import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("_oplague_root_ui_theme", ROOT / "ui_theme.py")
ui_theme = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(ui_theme)

PALETTES = ui_theme.PALETTES
MINIMUM_INTERACTIVE_TARGET_PX = ui_theme.MINIMUM_INTERACTIVE_TARGET_PX
VISUAL_SPACING_SCALE_PX = ui_theme.VISUAL_SPACING_SCALE_PX
_save_preferred_theme = ui_theme._save_preferred_theme
contrast_ratio = ui_theme.contrast_ratio
load_preferred_theme = ui_theme.load_preferred_theme
palette_contrast_issues = ui_theme.palette_contrast_issues
palette_for = ui_theme.palette_for
spacing_px = ui_theme.spacing_px


class OPlagueThemeTests(unittest.TestCase):
    def test_only_the_dak_palette_is_available(self):
        self.assertEqual(set(PALETTES), {"dak"})
        palette = palette_for("dak")
        self.assertEqual(palette["bg"], "#050507")
        self.assertEqual(palette["surface"], "#101116")
        self.assertEqual(palette["elevated"], "#1E2028")
        self.assertEqual(palette["fg"], "#FFFFFF")
        self.assertEqual(palette["secondary"], "#F2F3F5")
        self.assertEqual(palette["muted"], "#A1A6B3")
        self.assertEqual(palette["brand"], "#FFD600")
        self.assertEqual(palette["brand_hover"], "#FFF07A")
        self.assertEqual(palette["border"], "#1E2028")
        self.assertEqual(palette["selection"], "#B88600")
        self.assertEqual(palette["glass"], "#101116B8")
        self.assertEqual(palette["glass_elevated"], "#1E2028")
        self.assertEqual(palette["glass_border"], "#FFFFFF1F")
        self.assertEqual(palette["gold_glint"], "#FFF07A")
        self.assertEqual(palette["gold_soft"], "#B88600")
        self.assertEqual(palette["progress_track"], "#1E2028")

    def test_dark_palette_uses_verdant_security_tokens(self):
        palette = palette_for("dark")
        self.assertEqual(palette["bg"], "#0C1110")
        self.assertEqual(palette["surface"], "#151D1B")
        self.assertEqual(palette["elevated"], "#202B27")
        self.assertEqual(palette["fg"], "#F3F8F5")
        self.assertEqual(palette["secondary"], "#CBDAD3")
        self.assertEqual(palette["muted"], "#91A79C")
        self.assertEqual(palette["brand"], "#59D99E")
        self.assertEqual(palette["brand_hover"], "#83E8B8")
        self.assertEqual(palette["border"], "#3C5149")
        self.assertEqual(palette["selection"], "#1E3C30")
        self.assertEqual(palette["mode"], "dark")

    def test_light_palette_uses_verdant_paper_and_contrast_safe_green(self):
        palette = palette_for("light")
        self.assertEqual(palette["bg"], "#F1F6F3")
        self.assertEqual(palette["surface"], "#FFFFFF")
        self.assertEqual(palette["elevated"], "#E6EFEB")
        self.assertEqual(palette["fg"], "#16251F")
        self.assertEqual(palette["brand"], "#236D4E")
        self.assertEqual(palette["mode"], "light")
        self.assertGreaterEqual(contrast_ratio(palette["on_brand"], palette["brand"]), 4.5)

    def test_all_palettes_pass_text_focus_and_status_contrast_checks(self):
        for name, palette in PALETTES.items():
            with self.subTest(palette=name):
                self.assertEqual(palette_contrast_issues(palette), [])
                self.assertGreaterEqual(contrast_ratio(palette["focus"], palette["bg"]), 3.0)
                self.assertGreaterEqual(contrast_ratio(palette["muted"], palette["bg"]), 4.5)
                self.assertGreaterEqual(contrast_ratio(palette["on_brand"], palette["brand"]), 4.5)
                self.assertGreaterEqual(
                    contrast_ratio(palette["on_brand_secondary"], palette["brand_secondary"]), 4.5
                )

    def test_semantic_status_hues_are_muted_and_separate_from_brand(self):
        palette = palette_for("dark")
        self.assertEqual(palette["success"], "#79C59B")
        self.assertEqual(palette["warning"], "#E7B65D")
        self.assertEqual(palette["error"], "#E1736A")
        self.assertEqual(palette["info"], "#68BCE6")
        self.assertNotEqual(palette["success"], palette["brand"])
        self.assertNotEqual(palette["error"], palette["brand"])

    def test_legacy_names_normalize_to_the_supported_modes(self):
        self.assertEqual(palette_for("DAK"), palette_for("dark"))
        self.assertEqual(palette_for("amber"), palette_for("dark"))
        self.assertEqual(palette_for("night"), palette_for("dark"))
        self.assertEqual(palette_for("dawn"), palette_for("light"))
        self.assertEqual(palette_for("sunset"), palette_for("light"))
        self.assertEqual(palette_for("system", system_dark=True), palette_for("dark"))
        self.assertEqual(palette_for("system", system_dark=False), palette_for("light"))
        with self.assertRaisesRegex(ValueError, "MORA Light or MORA Dark"):
            palette_for("neon")

    def test_preferred_theme_is_read_from_environment_before_saved_settings(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "ui-settings.json"
            target.write_text(json.dumps({"version": 1, "mode": "light"}), encoding="utf-8")
            with patch.object(ui_theme, "_settings_path", return_value=target):
                with patch.dict(os.environ, {"MORA_THEME_MODE": "dark", "OPLAGUE_UI_THEME": ""}):
                    self.assertEqual(load_preferred_theme(), "dark")
                with patch.dict(os.environ, {"MORA_THEME_MODE": "", "OPLAGUE_UI_THEME": "light"}):
                    self.assertEqual(load_preferred_theme(), "light")
                with patch.dict(os.environ, {"MORA_THEME_MODE": "", "OPLAGUE_UI_THEME": ""}):
                    self.assertEqual(load_preferred_theme(), "light")

    def test_saved_theme_names_are_migrated_without_forcing_light_to_dark(self):
        expected = {
            "success": "#22C55E",
            "warning": "#FFD700",
            "error": "#EF4444",
            "info": "#60A5FA",
            "brand": "#FFD700",
            "blue": "#FFD700",
            "red": "#C43A45",
        }
        for legacy, canonical in expected.items():
            with self.subTest(legacy=legacy), tempfile.TemporaryDirectory() as folder:
                target = Path(folder) / "ui-settings.json"
                with patch.object(ui_theme, "_settings_path", return_value=target):
                    with patch.object(ui_theme, "_system_dark", return_value=True):
                        _save_preferred_theme(legacy)
                    stored = json.loads(target.read_text(encoding="utf-8"))
                self.assertEqual(stored["mode"], canonical)

    def test_atomic_theme_write_preserves_previous_settings_on_replace_failure(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "ui-settings.json"
            original = json.dumps({"version": 1, "mode": "light"}) + chr(10)
            target.write_text(original, encoding="utf-8")
            with patch.object(ui_theme, "_settings_path", return_value=target):
                with patch.object(ui_theme.os, "replace", side_effect=OSError("simulated replace failure")):
                    _save_preferred_theme("dark")
            self.assertEqual(target.read_text(encoding="utf-8"), original)
            self.assertEqual(sorted(item.name for item in Path(folder).iterdir()), ["ui-settings.json"])

    def test_theme_saver_rejects_unknown_mode(self):
        with self.assertRaisesRegex(ValueError, "system"):
            _save_preferred_theme("neon")

    def test_spacing_and_hit_targets_follow_the_shared_contract(self):
        self.assertEqual(MINIMUM_INTERACTIVE_TARGET_PX, 44)
        self.assertEqual(VISUAL_SPACING_SCALE_PX, (4, 8, 12, 16, 24, 32, 48))
        self.assertEqual(spacing_px(3), 16)
        self.assertEqual(spacing_px(99), 48)
        with self.assertRaises(ValueError):
            spacing_px(-1)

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
    def test_shared_mora_dark_tokens_are_used_by_legacy_theme_aliases(self):
        expected = palette_for("dak")
        for mode in ("system", "light", "dark", "amber"):
            with self.subTest(mode=mode):
                self.assertEqual(palette_for(mode), expected)
        self.assertEqual(expected["brand"], "#FFD700")
        self.assertEqual(expected["surface"], "#111315")

    def test_native_slint_window_inherits_and_switches_mora_appearance(self):
        slint = (ROOT / "ui" / "app.slint").read_text(encoding="utf-8")
        rust = (ROOT / "apps" / "desktop" / "src" / "main.rs").read_text(encoding="utf-8")
        self.assertIn("in-out property <bool> dark-mode: true;", slint)
        self.assertIn('label: root.dark-mode ? "MORA Dark" : "MORA Light";', slint)
        self.assertIn("accessible-role: button;", slint)
        self.assertIn('window.set_dark_mode(appearance != "light");', rust)
        self.assertIn('std::env::var("MORA_THEME_MODE")', rust)
        self.assertIn("min-width: 960px;", slint)
        action_button = slint.split("component ActionButton", 1)[1].split("component StatCard", 1)[0]
        self.assertIn("height: 44px;", action_button)
        self.assertIn("font-size: 16px;", action_button)

    def test_primary_tk_workbench_inherits_mora_mode_and_exposes_toggle(self):
        source = (ROOT / "oplage_app.py").read_text(encoding="utf-8")
        self.assertIn('os.environ.get("MORA_THEME_MODE", "dark")', source)
        self.assertIn('text=f"MORA {self._theme_mode.title()}"', source)
        self.assertIn("def toggle_visual_theme(self)", source)
        self.assertNotIn('apply_ui_theme(self, "dak")', source)


if __name__ == "__main__":
    unittest.main()



    def test_cyber_gold_nine_color_scale_and_glass_tokens(self):
        palette = palette_for("dak")
        expected = {
            "black_1": "#050507", "black_2": "#101116", "black_3": "#1E2028",
            "yellow_1": "#FFD600", "yellow_2": "#FFF07A", "yellow_3": "#B88600",
            "white_1": "#FFFFFF", "white_2": "#F2F3F5", "white_3": "#A1A6B3",
        }
        for token, color in expected.items():
            self.assertEqual(palette[token], color)
        self.assertEqual(palette["active_glass"], "#FFD60024")
        self.assertEqual(palette["active_glass_border"], "#FFD60073")
        self.assertEqual(palette["light_glass"], "#FFFFFFD1")
        self.assertEqual(palette["light_glass_border"], "#0505071F")
