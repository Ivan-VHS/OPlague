"""Compatibility facade for the canonical MORA Light/Dark theme engine.

All application surfaces use the root ui_theme module. This module preserves the
historic tools.ui_theme import path without maintaining a second palette system.
"""
from __future__ import annotations

from tkinter import Misc

from ui_theme import (
    PALETTES,
    THEME_ENV,
    apply_native_backdrop,
    apply_ui_theme,
    contrast_ratio,
    load_preferred_theme,
    native_backdrop_policy,
    palette_contrast_issues,
    palette_for,
    set_dpi_awareness,
    spacing_px,
    _save_preferred_theme,
)


def apply_theme(root: Misc, app_key: str = "oplague", theme: str | None = None) -> str:
    """Apply the shared MORA theme; app_key is retained for source compatibility."""
    del app_key
    selected = theme or load_preferred_theme()
    apply_ui_theme(root, selected)
    return selected if selected in {"light", "dark"} else load_preferred_theme()


def toggle_theme(root: Misc, app_key: str = "oplague") -> str:
    """Toggle between MORA Light and MORA Dark and persist the selection."""
    del app_key
    current = getattr(root, "_oplague_theme_mode", load_preferred_theme())
    selected = "dark" if current == "light" else "light"
    apply_ui_theme(root, selected)
    return selected


__all__ = [
    "PALETTES", "THEME_ENV", "apply_native_backdrop", "apply_theme",
    "apply_ui_theme", "contrast_ratio", "load_preferred_theme",
    "native_backdrop_policy", "palette_contrast_issues", "palette_for",
    "set_dpi_awareness", "spacing_px", "toggle_theme",
]
