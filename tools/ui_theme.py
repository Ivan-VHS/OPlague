"""Compatibility import for the canonical OPlague Imperial Blue theme (legacy DAK key).

The application theme is maintained once at the repository root. This module
keeps legacy tools-first import paths on that same implementation.
"""
from __future__ import annotations

import importlib.util
import os
from pathlib import Path
import sys

VISUAL_SPACING_SCALE_PX: tuple[int, ...] = (4, 8, 12, 16, 24, 32, 48)
MINIMUM_INTERACTIVE_TARGET_PX = 44
FOCUS_RING_WIDTH_PX = 2

PALETTES: dict[str, dict[str, str]] = {
    "dak": {
        "bg": "#081B29", "surface": "#102B3D", "elevated": "#17384B",
        "fg": "#EDF4F7", "secondary": "#C6D5DE", "muted": "#A1B6C1",
        "heading": "#F3F8FA", "blue": "#7EB9D1", "blue_hover": "#9ACBE0", "on_blue": "#08202C",
        "red": "#FF9A90", "red_hover": "#FFC0B6", "on_red": "#241012",
        "border": "#3F6172", "focus": "#F0C27B", "selection": "#254A5E",
        "selection_fg": "#FFFFFF", "disabled": "#92A3AE", "log": "#081B29",
        "log_text": "#EDF4F7", "mode": "dak",
        "success": "#8AC9A8", "warning": "#F0C27B", "error": "#FF938E", "info": "#8CBEDC",
        "brand": "#7EB9D1", "brand_hover": "#9ACBE0", "on_brand": "#08202C",
        "brand_secondary": "#F0C27B", "on_brand_secondary": "#1D1A11",
        "page": "#081B29", "surface_alt": "#17384B", "text": "#EDF4F7",
        "accent": "#7EB9D1", "accent_hover": "#9ACBE0", "danger": "#FF9A90",
        "editor": "#102B3D", "editor_text": "#EDF4F7",
    },
}

_THEME = importlib.util.module_from_spec(_SPEC)
sys.modules.setdefault(_SPEC.name, _THEME)
_SPEC.loader.exec_module(_THEME)

PALETTES = _THEME.PALETTES
BASE_FONT_PT = _THEME.BASE_FONT_PT
TITLE_FONT_PT = _THEME.TITLE_FONT_PT
SECTION_FONT_PT = _THEME.SECTION_FONT_PT
LABEL_FRAME_FONT_PT = _THEME.LABEL_FRAME_FONT_PT
MONO_FONT_PT = _THEME.MONO_FONT_PT
apply_native_backdrop = _THEME.apply_native_backdrop
native_backdrop_policy = _THEME.native_backdrop_policy
_settings_path = _THEME._settings_path

def _save_preferred_theme(mode: str) -> None:
    """Compatibility helper: validate legacy values, then persist the canonical theme."""
    if str(mode or "").casefold() not in {"dak", "system", "light", "dark", "amber"}:
        raise ValueError("Theme must be one of 'dak', 'system', 'light', 'dark' or 'amber'")
    _save_theme("oplague", "dak")


def set_dpi_awareness() -> None:
    """Request per-monitor DPI awareness on Windows before creating Tk."""
    if os.name != "nt":
        return
    try:
        _THEME._save_preferred_theme(mode)
    finally:
        _THEME._settings_path = original
contrast_ratio = _THEME.contrast_ratio
load_preferred_theme = _THEME.load_preferred_theme
palette_contrast_issues = _THEME.palette_contrast_issues
palette_for = _THEME.palette_for
apply_ui_theme = _THEME.apply_ui_theme
apply_theme = _THEME.apply_ui_theme

def toggle_theme(root, mode: str | None = None) -> str:
    """Cycle through all natural triads while preserving legacy call compatibility."""
    current = getattr(root, "_oplague_theme_mode", None) or load_preferred_theme()
    order = tuple(NATURAL_TRIADS)
    if mode in NATURAL_TRIADS:
        selected = mode
    else:
        if current not in NATURAL_TRIADS:
            current = order[0]
        selected = order[(order.index(current) + 1) % len(order)]
    apply_theme(root, selected)
    _save_preferred_theme(selected)
    return selected
set_dpi_awareness = _THEME.set_dpi_awareness
spacing_px = _THEME.spacing_px

__all__ = [
    "PALETTES", "BASE_FONT_PT", "TITLE_FONT_PT", "SECTION_FONT_PT",
    "LABEL_FRAME_FONT_PT", "MONO_FONT_PT",
    "apply_native_backdrop", "native_backdrop_policy", "_settings_path", "apply_theme",
    "_save_preferred_theme", "contrast_ratio", "load_preferred_theme",
    "palette_contrast_issues", "palette_for", "apply_ui_theme",
    "set_dpi_awareness", "spacing_px", "toggle_theme", "os",
]
