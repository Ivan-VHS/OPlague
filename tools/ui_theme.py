"""Compatibility import for the canonical OPlague DAK theme.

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

def spacing_px(index: int) -> int:
    """Return a bounded Technical Atlas spacing token by zero-based index."""
    if isinstance(index, bool) or not isinstance(index, int) or index < 0:
        raise ValueError("spacing index must be a non-negative integer")
    return VISUAL_SPACING_SCALE_PX[min(index, len(VISUAL_SPACING_SCALE_PX) - 1)]



def contrast_ratio(foreground: str, background: str) -> float:
    """Return WCAG contrast ratio for two #RRGGBB colors."""
    def luminance(value: str) -> float:
        raw = value.lstrip("#")
        if len(raw) != 6:
            raise ValueError(f"Expected #RRGGBB color, got {value!r}")
        channels = [int(raw[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        linear = [
            channel / 12.92 if channel <= 0.04045
            else ((channel + 0.055) / 1.055) ** 2.4
            for channel in channels
        ]
        return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

    first, second = sorted((luminance(foreground), luminance(background)), reverse=True)
    return (first + 0.05) / (second + 0.05)


def palette_contrast_issues(palette: dict[str, str]) -> list[str]:
    """Return WCAG AA text-pair violations for the canonical palette."""
    pairs = (
        ("fg", "bg"), ("fg", "surface"), ("muted", "bg"),
        ("heading", "bg"), ("on_blue", "blue"), ("on_red", "red"),
        ("selection_fg", "selection"), ("success", "bg"),
        ("warning", "bg"), ("error", "bg"), ("info", "bg"),
        ("on_brand", "brand"), ("on_brand_secondary", "brand_secondary"),
    )
    issues = []
    for foreground, background in pairs:
        if foreground not in palette or background not in palette:
            issues.append(f"missing token: {foreground}/{background}")
        elif contrast_ratio(palette[foreground], palette[background]) < 4.5:
            issues.append(f"{foreground}/{background} below 4.5:1")
    return issues


def palette_for(mode: str = "dak", *, system_dark: bool | None = None) -> dict[str, str]:
    """Return the single Technical Atlas palette for current and legacy theme names."""
    requested = str(mode or "dak").casefold()
    if requested not in {"dak", "system", "light", "dark", "amber"}:
        raise ValueError("Theme must be one of 'dak', 'system', 'light', 'dark' or 'amber'")
    palette = dict(PALETTES["dak"])
    issues = palette_contrast_issues(palette)
    if issues:
        raise ValueError("Technical Atlas palette fails WCAG AA: " + "; ".join(issues))
    return palette


def load_preferred_theme() -> str:
    """Load preferences while normalizing every historical theme to the fixed palette."""
    return "dak"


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

def toggle_theme(root, mode: str = "dak") -> str:
    """Apply the canonical DAK palette and return its persisted mode."""
    apply_theme(root, mode)
    _save_preferred_theme("dak")
    return "dak"
set_dpi_awareness = _THEME.set_dpi_awareness
spacing_px = _THEME.spacing_px

def _settings_path(app_key: str) -> Path:
    base = os.environ.get("APPDATA")
    if base:
        return Path(base) / app_key / "ui-settings.json"
    config_home = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return config_home / app_key / "ui-settings.json"


def _load_theme(app_key: str) -> str:
    try:
        payload = json.loads(_settings_path(app_key).read_text(encoding="utf-8"))
        theme = payload.get("theme") if isinstance(payload, dict) else None
        return "dak"
    except (OSError, ValueError, TypeError):
        return "dak"


def _save_theme(app_key: str, theme: str) -> None:
    path = _settings_path(app_key)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps({"version": 1, "theme": "dak"}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    except OSError:
        return


def _paint_native_widgets(root: tk.Misc, palette: dict[str, str]) -> None:
    """Update classic Tk text/list/menu widgets after a theme switch."""
    stack = list(root.winfo_children())
    while stack:
        widget = stack.pop()
        stack.extend(widget.winfo_children())
        try:
            widget_class = widget.winfo_class()
            if widget_class in {"Text", "Listbox", "Entry"}:
                widget.configure(
                    background=palette["surface"], foreground=palette["fg"],
                    insertbackground=palette["fg"],
                    selectbackground=palette["selection"],
                    selectforeground=palette["selection_fg"],
                    highlightbackground=palette["border"], highlightcolor=palette["focus"],
                    highlightthickness=1, relief="flat", borderwidth=1,
                )
            elif widget_class == "Menu":
                widget.configure(
                    background=palette["surface"], foreground=palette["fg"],
                    activebackground=palette["selection"],
                    activeforeground=palette["selection_fg"],
                    selectcolor=palette["blue"], relief="flat", borderwidth=0,
                )
        except tk.TclError:
            continue


def apply_theme(root: tk.Misc, app_key: str, theme: str | None = None) -> str:
    """Apply and persist the light/dark semantic palette across a Tk window."""
    selected = "dak" if theme is None or theme not in PALETTES else (
        getattr(root, "_anatidae_theme", None) or "dak"
    )
    palette = PALETTES[selected]
    root._anatidae_theme = selected  # type: ignore[attr-defined]
    root._anatidae_palette = dict(palette)  # type: ignore[attr-defined]

    try:
        root.configure(background=palette["bg"])
        root.option_add("*Font", ("Segoe UI", 12))
        for key, value in {
            "*Text.background": palette["surface"],
            "*Text.foreground": palette["fg"],
            "*Text.insertBackground": palette["fg"],
            "*Text.selectBackground": palette["selection"],
            "*Text.selectForeground": palette["selection_fg"],
            "*Text.highlightBackground": palette["border"],
            "*Text.highlightColor": palette["focus"],
            "*Listbox.background": palette["surface"],
            "*Listbox.foreground": palette["fg"],
            "*Listbox.selectBackground": palette["selection"],
            "*Listbox.selectForeground": palette["selection_fg"],
        }.items():
            root.option_add(key, value)
    except tk.TclError:
        pass

    style = ttk.Style(root)
    try:
        if "clam" in style.theme_names():
            style.theme_use("clam")
    except tk.TclError:
        pass

    style.configure(".", font=("Segoe UI", 12), background=palette["bg"], foreground=palette["fg"])
    style.configure("TFrame", background=palette["bg"])
    style.configure("Pane.TFrame", background=palette["surface"])
    style.configure("Card.TFrame", background=palette["elevated"])
    style.configure("TLabel", background=palette["bg"], foreground=palette["fg"])
    style.configure(
        "Title.TLabel", background=palette["bg"], foreground=palette["blue"],
        font=("Segoe UI Semibold", 20), padding=(0, 2),
    )
    style.configure(
        "Section.TLabel", background=palette["bg"], foreground=palette["blue"],
        font=("Segoe UI Semibold", 12), padding=(4, 5),
    )
    style.configure("Muted.TLabel", background=palette["bg"], foreground=palette["muted"])
    style.configure(
        "TButton", background=palette["surface"], foreground=palette["blue"],
        bordercolor=palette["border"], lightcolor=palette["surface"],
        darkcolor=palette["border"], borderwidth=1, relief="flat",
        focusthickness=2, focuscolor=palette["focus"], padding=(14, 13),
    )
    style.map(
        "TButton",
        background=[("disabled", palette["elevated"]), ("pressed", palette["selection"]), ("active", palette["elevated"])],
        foreground=[("disabled", palette["disabled"]), ("pressed", palette["selection_fg"]), ("active", palette["blue"])],
    )
    style.configure(
        "Primary.TButton", background=palette["blue"], foreground=palette["on_blue"],
        bordercolor=palette["blue"], lightcolor=palette["blue"],
        darkcolor=palette["blue"], padding=(15, 13),
    )
    style.map(
        "Primary.TButton",
        background=[("disabled", palette["elevated"]), ("pressed", palette["blue"]), ("active", palette["blue_hover"])],
        foreground=[("disabled", palette["disabled"]), ("!disabled", palette["on_blue"])],
    )
    style.configure(
        "Danger.TButton", background=palette["red"], foreground=palette["on_red"],
        bordercolor=palette["red"], lightcolor=palette["red"],
        darkcolor=palette["red"], padding=(14, 13),
    )
    style.map(
        "Danger.TButton",
        background=[("disabled", palette["elevated"]), ("pressed", palette["red"]), ("active", palette["red_hover"])],
        foreground=[("disabled", palette["disabled"]), ("!disabled", palette["on_red"])],
    )
    style.configure(
        "TEntry", fieldbackground=palette["surface"], foreground=palette["fg"],
        bordercolor=palette["border"], lightcolor=palette["border"],
        darkcolor=palette["border"], padding=(8, 7),
    )
    style.map("TEntry", fieldbackground=[("focus", palette["surface"])], bordercolor=[("focus", palette["focus"])])
    style.configure("TNotebook", background=palette["bg"], borderwidth=0, tabmargins=(0, 3, 0, 0))
    style.configure(
        "TNotebook.Tab", background=palette["elevated"], foreground=palette["secondary"],
        padding=(16, 13), borderwidth=0,
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", palette["surface"]), ("active", palette["selection"])],
        foreground=[("selected", palette["blue"]), ("active", palette["blue"])],
    )
    style.configure(
        "Treeview", background=palette["surface"], fieldbackground=palette["surface"],
        foreground=palette["fg"], rowheight=42, bordercolor=palette["border"], relief="flat",
    )
    style.configure(
        "Treeview.Heading", background=palette["elevated"], foreground=palette["fg"],
        font=("Segoe UI Semibold", 12), padding=(9, 9), borderwidth=0,
    )
    style.map(
        "Treeview", background=[("selected", palette["selection"])],
        foreground=[("selected", palette["selection_fg"])],
    )
    style.configure("TLabelFrame", background=palette["bg"], foreground=palette["fg"], bordercolor=palette["border"])
    style.configure("TLabelFrame.Label", background=palette["bg"], foreground=palette["blue"], font=("Segoe UI Semibold", 10))
    style.configure("TSeparator", background=palette["border"])
    style.configure("Horizontal.TProgressbar", background=palette["blue"], troughcolor=palette["elevated"])
    style.configure("Vertical.TScrollbar", background=palette["elevated"], troughcolor=palette["bg"], arrowcolor=palette["blue"])

    _paint_native_widgets(root, palette)
    _save_theme(app_key, selected)
    return selected


def toggle_theme(root: tk.Misc, app_key: str) -> str:
    """Toggle the current window between persisted light and dark themes."""
    current = getattr(root, "_anatidae_theme", "dak")
    return apply_theme(root, app_key, "dak")


def apply_ui_theme(root: tk.Misc, mode: str = "dak") -> dict[str, str]:
    """Compatibility entry point shared by the OPlague application and tests."""
    apply_theme(root, "oplague", mode)
    return dict(PALETTES["dak"])
