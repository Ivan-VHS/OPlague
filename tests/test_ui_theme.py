import unittest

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
        self.assertEqual(palette["surface"], "#101010")
        self.assertEqual(palette["elevated"], "#181818")
        self.assertEqual(palette["fg"], "#FFFFFF")
        self.assertEqual(palette["secondary"], "#D8D8D8")
        self.assertEqual(palette["muted"], "#A3A3A3")
        self.assertEqual(palette["brand"], "#FFD700")
        self.assertEqual(palette["brand_hover"], "#FFE36E")
        self.assertEqual(palette["border"], "#343434")
        self.assertEqual(palette["selection"], "#3B3000")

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
        self.assertEqual(palette["success"], "#6EDAA3")
        self.assertEqual(palette["warning"], "#FFD700")
        self.assertEqual(palette["error"], "#FF7777")
        self.assertEqual(palette["info"], "#79B8FF")
        self.assertEqual(palette["brand"], "#FFD700")
        self.assertEqual(palette["blue"], "#79B8FF")
        self.assertEqual(palette["red"], "#FF7777")
        self.assertEqual(palette["on_blue"], "#070707")
        self.assertEqual(palette["on_red"], "#070707")

    def test_unknown_theme_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "system"):
            palette_for("neon")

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

    def test_preferred_theme_loader_returns_supported_mode(self):
        self.assertIn(load_preferred_theme(), {"system", "light", "dark", "mora"})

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
    def test_shared_mora_tokens_are_used_for_light_and_dark(self):
        expected = {
            "light": {
                "bg": "#F5F3FA", "surface": "#FFFFFF", "elevated": "#ECE9F5",
                "fg": "#211F31", "secondary": "#4E4B63", "muted": "#66627A",
                "blue": "#5B43B5", "blue_hover": "#49359D", "red": "#A91F49",
                "border": "#D6D0E7", "selection": "#E6E0F7",
            },
            "dark": {
                "bg": "#10142A", "surface": "#191E39", "elevated": "#252B4B",
                "fg": "#F5F4FF", "secondary": "#D5D6EB", "muted": "#A8ADC8",
                "blue": "#A78BFA", "blue_hover": "#C1AEFF", "red": "#FF8EAC",
                "border": "#3B4262", "selection": "#353054",
            },
        }
        for mode, tokens in expected.items():
            palette = palette_for(mode)
            for token, value in tokens.items():
                with self.subTest(mode=mode, token=token):
                    self.assertEqual(palette[token], value)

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


