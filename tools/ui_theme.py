"""Compatibility facade for the canonical OPlague MORA theme module."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import ui_theme as _theme  # noqa: E402

PALETTES = _theme.PALETTES
MINIMUM_INTERACTIVE_TARGET_PX = _theme.MINIMUM_INTERACTIVE_TARGET_PX
VISUAL_SPACING_SCALE_PX = _theme.VISUAL_SPACING_SCALE_PX
contrast_ratio = _theme.contrast_ratio
palette_contrast_issues = _theme.palette_contrast_issues
palette_for = _theme.palette_for
spacing_px = _theme.spacing_px
apply_theme = _theme.apply_theme
load_preferred_theme = _theme.load_preferred_theme
native_backdrop_policy = _theme.native_backdrop_policy
set_dpi_awareness = _theme.set_dpi_awareness
