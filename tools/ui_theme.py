"""Compatibility facade loading the canonical root MORA theme by file path."""
from __future__ import annotations
import importlib.util
import sys
from pathlib import Path
_CANONICAL_PATH = Path(__file__).resolve().parents[1] / "ui_theme.py"
_MODULE_NAME = "_oplague_canonical_mora_theme"
_module = sys.modules.get(_MODULE_NAME)
if _module is None:
    _spec = importlib.util.spec_from_file_location(_MODULE_NAME, _CANONICAL_PATH)
    if _spec is None or _spec.loader is None:
        raise ImportError(f"Cannot load canonical MORA theme from {_CANONICAL_PATH}")
    _module = importlib.util.module_from_spec(_spec)
    sys.modules[_MODULE_NAME] = _module
    try:
        _spec.loader.exec_module(_module)
    except Exception:
        sys.modules.pop(_MODULE_NAME, None)
        raise
PALETTES = _module.PALETTES
THEME_ENV = _module.THEME_ENV
apply_native_backdrop = _module.apply_native_backdrop
apply_ui_theme = _module.apply_ui_theme
contrast_ratio = _module.contrast_ratio
load_preferred_theme = _module.load_preferred_theme
native_backdrop_policy = _module.native_backdrop_policy
palette_contrast_issues = _module.palette_contrast_issues
palette_for = _module.palette_for
set_dpi_awareness = _module.set_dpi_awareness
spacing_px = _module.spacing_px
_save_preferred_theme = _module._save_preferred_theme
def apply_theme(root, app_key: str = "oplague", theme: str | None = None) -> str:
    del app_key
    selected = theme or load_preferred_theme()
    apply_ui_theme(root, selected)
    return selected
def toggle_theme(root, app_key: str = "oplague") -> str:
    del app_key
    current = getattr(root, "_oplague_theme_mode", load_preferred_theme())
    selected = "dark" if current == "light" else "light"
    apply_ui_theme(root, selected)
    return selected
__all__ = ["PALETTES", "THEME_ENV", "apply_native_backdrop", "apply_theme", "apply_ui_theme", "contrast_ratio", "load_preferred_theme", "native_backdrop_policy", "palette_contrast_issues", "palette_for", "set_dpi_awareness", "spacing_px", "toggle_theme"]
