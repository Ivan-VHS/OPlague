"""Compatibility import for the canonical OPlague DAK theme.

The application theme is maintained once at the repository root. This module
keeps legacy tools-first import paths on that same implementation.
"""
from __future__ import annotations

import importlib.util
import os
from pathlib import Path
import sys

_ROOT_THEME = Path(__file__).resolve().parents[1] / "ui_theme.py"
_SPEC = importlib.util.spec_from_file_location("_oplague_canonical_ui_theme", _ROOT_THEME)
if _SPEC is None or _SPEC.loader is None:
    raise ImportError(f"cannot load canonical OPlague theme from {_ROOT_THEME}")

_THEME = importlib.util.module_from_spec(_SPEC)
sys.modules.setdefault(_SPEC.name, _THEME)
_SPEC.loader.exec_module(_THEME)

PALETTES = _THEME.PALETTES
NATURAL_TRIADS = _THEME.NATURAL_TRIADS
apply_native_backdrop = _THEME.apply_native_backdrop
native_backdrop_policy = _THEME.native_backdrop_policy
_settings_path = _THEME._settings_path

def _save_preferred_theme(mode: str) -> None:
    # Keep tests and legacy importers that patch this module's settings path
    # attached to the canonical implementation without duplicating its writer.
    original = _THEME._settings_path
    _THEME._settings_path = _settings_path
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
    "PALETTES", "NATURAL_TRIADS", "apply_native_backdrop", "native_backdrop_policy", "_settings_path", "apply_theme",
    "_save_preferred_theme", "contrast_ratio", "load_preferred_theme",
    "palette_contrast_issues", "palette_for", "apply_ui_theme",
    "set_dpi_awareness", "spacing_px", "toggle_theme", "os",
]
