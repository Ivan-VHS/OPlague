import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("_oplague_root_ui_theme", ROOT / "ui_theme.py")
ui_theme = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ui_theme)
PALETTES = ui_theme.PALETTES
apply_native_backdrop = ui_theme.apply_native_backdrop
native_backdrop_policy = ui_theme.native_backdrop_policy
_save_preferred_theme = ui_theme._save_preferred_theme
contrast_ratio = ui_theme.contrast_ratio
load_preferred_theme = ui_theme.load_preferred_theme
palette_contrast_issues = ui_theme.palette_contrast_issues
palette_for = ui_theme.palette_for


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

    def test_mora_dark_preserves_the_oplague_gold_brand(self):
        palette = palette_for("dark")
        self.assertEqual(palette["bg"], "#070707")
        self.assertEqual(palette["surface"], "#151515")
        self.assertEqual(palette["elevated"], "#242424")
        self.assertEqual(palette["brand"], "#FFD400")
        self.assertEqual(palette["on_brand"], "#070707")
        self.assertEqual(palette["mode"], "dark")

    def test_mora_light_has_its_own_semantic_surface_and_contrast_safe_brand(self):
        palette = palette_for("light")
        self.assertEqual(palette["bg"], "#FAF8F2")
        self.assertEqual(palette["surface"], "#FFFFFF")
        self.assertEqual(palette["fg"], "#171717")
        self.assertEqual(palette["mode"], "light")
        self.assertGreaterEqual(contrast_ratio(palette["on_brand"], palette["brand"]), 4.5)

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
                with patch("ui_theme.os.replace", side_effect=OSError("simulated replace failure")):
                    _save_preferred_theme("dark")
            self.assertEqual(target.read_text(encoding="utf-8"), original)
            self.assertEqual(sorted(path.name for path in Path(directory).iterdir()),
                             ["ui-settings.json"])

    def test_theme_saver_rejects_unknown_mode(self):
        with self.assertRaisesRegex(ValueError, "system"):
            _save_preferred_theme("neon")

    def test_preferred_theme_loader_returns_fixed_dak_mode(self):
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
    def test_legacy_theme_names_always_resolve_to_dak(self):
        expected = palette_for("dak")
        for mode in ("system", "light", "dark", "amber"):
            with self.subTest(mode=mode):
                self.assertEqual(palette_for(mode), expected)
        self.assertEqual(set(PALETTES), {"dak"})

    def test_focus_and_supporting_text_have_semantic_contrast(self):
        for palette in PALETTES.values():
            self.assertGreaterEqual(contrast_ratio(palette["focus"], palette["bg"]), 3.0)
            self.assertGreaterEqual(contrast_ratio(palette["muted"], palette["bg"]), 4.5)

    def test_semantic_status_hues_are_distinct_from_brand_and_danger(self):
        palette = palette_for("dark")
        self.assertEqual(palette["success"], "#38C58A")
        self.assertEqual(palette["warning"], "#FFD400")
        self.assertEqual(palette["error"], "#FF6B72")
        self.assertEqual(palette["info"], "#6CA8FF")
        self.assertNotEqual(palette["success"], palette["warning"])
        self.assertNotEqual(palette["error"], palette["brand"])

    def test_mora_environment_overrides_saved_startup_preference(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "ui-settings.json"
            target.write_text(json.dumps({"version": 1, "mode": "dark"}), encoding="utf-8")
            with patch("tools.ui_theme._settings_path", return_value=target):
                with patch.dict(os.environ, {"MORA_THEME_MODE": "light", "OPLAGUE_UI_THEME": ""}):
                    self.assertEqual(load_preferred_theme(), "light")
                with patch.dict(os.environ, {"MORA_THEME_MODE": "", "OPLAGUE_UI_THEME": "dark"}):
                    self.assertEqual(load_preferred_theme(), "dark")

    def test_explicit_user_preference_persists_as_one_of_two_modes(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "ui-settings.json"
            with patch("ui_theme._settings_path", return_value=target):
                with patch.dict(os.environ, {"MORA_THEME_MODE": "", "OPLAGUE_UI_THEME": ""}):
                    _save_preferred_theme("light")
                    self.assertEqual(json.loads(target.read_text(encoding="utf-8"))["mode"], "light")
                    self.assertEqual(load_preferred_theme(), "light")
                    _save_preferred_theme("dak")
                    self.assertEqual(json.loads(target.read_text(encoding="utf-8"))["mode"], "dark")

    def test_failed_atomic_replace_preserves_previous_settings(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "ui-settings.json"
            original = json.dumps({"version": 1, "mode": "light"}) + chr(10)
            target.write_text(original, encoding="utf-8")
            with patch("ui_theme._settings_path", return_value=target):
                with patch("tools.ui_theme.os.replace", side_effect=OSError("simulated replace failure")):
                    _save_preferred_theme("dark")
            self.assertEqual(target.read_text(encoding="utf-8"), original)
            self.assertEqual(sorted(path.name for path in Path(folder).iterdir()), ["ui-settings.json"])

    def test_unknown_theme_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "MORA Light or MORA Dark"):
            palette_for("neon")

    def test_touch_targets_and_spacing_follow_the_shared_contract(self):
        self.assertEqual(MINIMUM_INTERACTIVE_TARGET_PX, 44)
        self.assertEqual(VISUAL_SPACING_SCALE_PX, (4, 8, 12, 16, 24, 32, 48))
        self.assertEqual(spacing_px(3), 16)
        with self.assertRaises(ValueError):
            spacing_px(-1)

    def test_native_backdrop_uses_a_portable_opaque_fallback(self):
        self.assertEqual(native_backdrop_policy("win32"), "mica")
        self.assertEqual(native_backdrop_policy("linux"), "opaque")
        self.assertEqual(native_backdrop_policy("darwin"), "opaque")


    def test_native_slint_window_inherits_and_switches_mora_appearance(self):
        root = Path(__file__).resolve().parents[1]
        slint = (root / "ui" / "app.slint").read_text(encoding="utf-8")
        rust = (root / "apps" / "desktop" / "src" / "main.rs").read_text(encoding="utf-8")
        self.assertIn("in-out property <bool> dark-mode: true;", slint)
        self.assertIn('label: root.dark-mode ? "MORA Dark" : "MORA Light";', slint)
        self.assertIn("accessible-role: button;", slint)
        self.assertIn("window.set_dark_mode(appearance != \"light\");", rust)
        self.assertIn('std::env::var("MORA_THEME_MODE")', rust)
        self.assertIn("min-width: 960px;", slint)
        action_button = slint.split("component ActionButton", 1)[1].split("component StatCard", 1)[0]
        self.assertIn("height: 44px;", action_button)
        self.assertIn("font-size: 16px;", action_button)


    def test_primary_tk_workbench_inherits_mora_mode_and_exposes_toggle(self):
        root = Path(__file__).resolve().parents[1]
        source = (root / "oplage_app.py").read_text(encoding="utf-8")
        self.assertIn('os.environ.get("MORA_THEME_MODE", "dark")', source)
        self.assertIn('text=f"MORA {self._theme_mode.title()}"', source)
        self.assertIn("def toggle_visual_theme(self)", source)
        self.assertNotIn('apply_ui_theme(self, "dak")', source)


if __name__ == "__main__":
    unittest.main()
