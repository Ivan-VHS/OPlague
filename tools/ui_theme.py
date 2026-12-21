"""MORA Light/Dark theme primitives for OPlague auxiliary Tk tools."""
from __future__ import annotations

import importlib.util
import os
from pathlib import Path
import sys

VISUAL_SPACING_SCALE_PX: tuple[int, ...] = (4, 8, 12, 16, 24, 32, 48)
MINIMUM_INTERACTIVE_TARGET_PX = 44
FOCUS_RING_WIDTH_PX = 2

PALETTES: dict[str, dict[str, str]] = {
    "light": {
        "bg": "#EDE7DC", "surface": "#F8F4EC", "elevated": "#FFFDF8",
        "fg": "#272018", "secondary": "#51463B", "muted": "#706255",
        "blue": "#285C82", "blue_hover": "#3B739B", "on_blue": "#FFFFFF",
        "red": "#AA4541", "red_hover": "#8E3532", "on_red": "#FFFFFF",
        "border": "#D5C7B4", "focus": "#3E756B",
        "selection": "#EBDCC5", "selection_fg": "#272018", "disabled": "#8C8175",
    },
    "dark": {
        "bg": "#0B0C0E", "surface": "#181B20", "elevated": "#252A32",
        "fg": "#F5F1E8", "secondary": "#D7D0C5", "muted": "#B4AA9B",
        "blue": "#86B8D9", "blue_hover": "#A8CBE4", "on_blue": "#0B1B24",
        "red": "#E17470", "red_hover": "#F28E88", "on_red": "#270D0A",
        "border": "#45454A", "focus": "#86B7AA",
        "selection": "#3D2C17", "selection_fg": "#F5F1E8", "disabled": "#9D968C",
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
        return {"mora": "dark", "amber": "dark", "night": "dark", "dawn": "light", "sunset": "light"}.get(theme, theme) if theme in {"light", "dark", "mora", "amber", "night", "dawn", "sunset"} else "dark"
    except (OSError, ValueError, TypeError):
        return "dark"


def _save_theme(app_key: str, theme: str) -> None:
    path = _settings_path(app_key)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps({"version": 1, "theme": theme}, ensure_ascii=False, indent=2) + "\n",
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
    aliases = {"mora": "dark", "amber": "dark", "night": "dark", "dawn": "light", "sunset": "light"}
    requested = aliases.get(str(theme or "").casefold(), str(theme or "").casefold())
    selected = requested if requested in PALETTES else (
        getattr(root, "_anatidae_theme", None) or _load_theme(app_key)
    )
    palette = PALETTES[selected]
    root._anatidae_theme = selected  # type: ignore[attr-defined]
    root._anatidae_palette = dict(palette)  # type: ignore[attr-defined]

    try:
        root.configure(background=palette["bg"])
        root.option_add("*Font", ("Segoe UI", 11))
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

    style.configure(".", font=("Segoe UI", 11), background=palette["bg"], foreground=palette["fg"])
    style.configure("TFrame", background=palette["bg"])
    style.configure("Pane.TFrame", background=palette["surface"])
    style.configure("Card.TFrame", background=palette["elevated"])
    style.configure("TLabel", background=palette["bg"], foreground=palette["fg"])
    style.configure(
        "Title.TLabel", background=palette["bg"], foreground=palette["blue"],
        font=("Segoe UI Semibold", 19), padding=(0, 2),
    )
    style.configure(
        "Section.TLabel", background=palette["bg"], foreground=palette["blue"],
        font=("Segoe UI Semibold", 11), padding=(4, 5),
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
        font=("Segoe UI Semibold", 10), padding=(9, 9), borderwidth=0,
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
