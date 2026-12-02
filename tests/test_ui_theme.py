import unittest

from ui_theme import PALETTES, _save_preferred_theme, contrast_ratio, load_preferred_theme, palette_contrast_issues, palette_for


class UiThemeTests(unittest.TestCase):
    def test_semantic_tokens_exist_in_both_palettes(self) -> None:
        required = {
            "bg", "surface", "elevated", "fg", "secondary", "muted",
            "blue", "blue_hover", "on_blue", "red", "red_hover", "on_red",
            "border", "focus", "selection", "selection_fg", "disabled",
            "success", "warning", "error", "info",
        }
        for palette in PALETTES.values():
            self.assertTrue(required.issubset(palette))

    def test_primary_text_and_actions_have_readable_contrast(self) -> None:
        for palette in PALETTES.values():
            self.assertGreaterEqual(contrast_ratio(palette["fg"], palette["bg"]), 7.0)
            self.assertGreaterEqual(contrast_ratio(palette["on_blue"], palette["blue"]), 4.5)
            self.assertGreaterEqual(contrast_ratio(palette["on_red"], palette["red"]), 4.5)

    def test_every_palette_meets_ui_ux_40026_text_contrast(self):
        for name, palette in PALETTES.items():
            self.assertEqual(palette_contrast_issues(palette), [], name)
            for token in ("success", "warning", "error", "info"):
                self.assertIn(token, palette)

    def test_invalid_color_is_rejected(self):
        with self.assertRaises(ValueError):
            contrast_ratio("blue", "#FFFFFF")


if __name__ == "__main__":
    unittest.main()
