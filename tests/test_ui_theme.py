from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import ui_theme as theme_module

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
    def test_only_mora_light_and_dark_palettes_are_available(self):
        self.assertEqual(set(PALETTES), {"light", "dark"})
        self.assertEqual(palette_for("light")["bg"], "#F5F3FA")
        self.assertEqual(palette_for("dark")["bg"], "#10142A")

    def test_legacy_theme_names_migrate_to_mora_modes(self):
        expected = {
            "dak": "dark",
            "amber": "light",
            "dawn": "light",
            "sunset": "light",
            "night": "dark",
        }
        for legacy, current in expected.items():
            with self.subTest(legacy=legacy):
                self.assertEqual(palette_for(legacy), palette_for(current))
        self.assertEqual(palette_for("system", system_dark=True), palette_for("dark"))
        self.assertEqual(palette_for("system", system_dark=False), palette_for("light"))
        self.assertEqual(palette_for("mora", system_dark=True), palette_for("dark"))
        self.assertEqual(palette_for("mora", system_dark=False), palette_for("light"))

    def test_every_palette_meets_wcag_aa_semantic_text_contrast(self):
        for name, palette in PALETTES.items():
            self.assertEqual(palette_contrast_issues(palette), [], name)

    def test_semantic_statuses_and_brand_roles_are_distinct(self):
        expected = {
            "light": {
                "success": "#006F68", "warning": "#5B43B5",
                "error": "#A91F49", "info": "#4E4B63",
            },
            "dark": {
                "success": "#38D4B7", "warning": "#C1AEFF",
                "error": "#FF8EAC", "info": "#D5D6EB",
            },
        }
        for mode, statuses in expected.items():
            palette = palette_for(mode)
            for token, color in statuses.items():
                self.assertEqual(palette[token], color)
            self.assertEqual(palette["brand"], palette["blue"])
            self.assertEqual(palette["brand_hover"], palette["blue_hover"])
            self.assertGreaterEqual(
                contrast_ratio(palette["on_brand"], palette["brand"]), 4.5
            )
            self.assertGreaterEqual(
                contrast_ratio(palette["on_brand_secondary"], palette["brand_secondary"]), 4.5
            )

    def test_mora_light_and_dark_tokens_are_canonical(self):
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

    def test_legacy_user_settings_are_migrated_atomically(self):
        expected = {
            "system": "light",
            "light": "light",
            "dark": "dark",
            "amber": "light",
            "dak": "dark",
        }
        for old_mode, current_mode in expected.items():
            with tempfile.TemporaryDirectory() as directory:
                target = Path(directory) / "ui-settings.json"
                target.write_text(
                    json.dumps({"version": 1, "mode": old_mode}), encoding="utf-8"
                )
                with patch.object(theme_module._module, "_settings_path", return_value=target), patch(
                    "ui_theme._module._system_dark", return_value=False
                ):
                    _save_preferred_theme(old_mode)
                    self.assertEqual(load_preferred_theme(), current_mode)
                saved = json.loads(target.read_text(encoding="utf-8"))
                self.assertEqual(saved, {"version": 2, "mode": current_mode})
                self.assertEqual(sorted(path.name for path in Path(directory).iterdir()),
                                 ["ui-settings.json"])

    def test_failed_atomic_replace_preserves_previous_settings(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "ui-settings.json"
            original = '{"version": 1, "mode": "light"}\n'
            target.write_text(original, encoding="utf-8")
            with patch.object(theme_module._module, "_settings_path", return_value=target), patch(
                "ui_theme._module.os.replace", side_effect=OSError("simulated replace failure")
            ):
                _save_preferred_theme("dark")
            self.assertEqual(target.read_text(encoding="utf-8"), original)
            self.assertEqual(sorted(path.name for path in Path(directory).iterdir()),
                             ["ui-settings.json"])

    def test_theme_saver_rejects_unknown_mode(self):
        with self.assertRaisesRegex(ValueError, "MORA"):
            _save_preferred_theme("neon")

    def test_preferred_theme_loader_returns_supported_mode(self):
        self.assertIn(load_preferred_theme(), {"light", "dark"})

    def test_unknown_theme_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "MORA"):
            palette_for("neon")

    def test_native_backdrop_uses_windows_mica_with_portable_fallback(self):
        self.assertEqual(native_backdrop_policy("win32"), "mica")
        self.assertEqual(native_backdrop_policy("linux"), "opaque")
        self.assertEqual(native_backdrop_policy("darwin"), "opaque")
        if sys.platform != "win32":
            self.assertFalse(apply_native_backdrop(object()))


if __name__ == "__main__":
    unittest.main()
