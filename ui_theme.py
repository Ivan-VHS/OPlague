"""OPlague Imperial Blue theme with restrained glass and opaque fallbacks."""
from __future__ import annotations

import ctypes
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk
from typing import Iterator

THEME_ENV = "OPLAGUE_UI_THEME"

# Shared 2026 visual-system geometry in logical Tk points.
VISUAL_SPACING_SCALE_PX: tuple[int, ...] = (4, 8, 12, 16, 24, 32, 48)
MINIMUM_INTERACTIVE_TARGET_PX = 44
FOCUS_RING_WIDTH_PX = 2
MATERIAL_BLUR_DEFAULT_PX = 0
MOTION_FEEDBACK_MS = (90, 140)
MOTION_PANEL_MS = (180, 240)
MOTION_CONTEXT_MS = (180, 260)
ECO_VISUALS_MAX_MS = 80

# Tk font sizes are points (not percentages); keep every surface within a
# legible desktop scale so a 760x520 workbench never inherits oversized text.
BASE_FONT_PT = 10
TITLE_FONT_PT = 22
SECTION_FONT_PT = 12
LABEL_FRAME_FONT_PT = 11
MONO_FONT_PT = 10


def spacing_px(index: int) -> int:
    """Return one bounded spacing token by zero-based scale index."""
    if isinstance(index, bool) or not isinstance(index, int) or index < 0:
        raise ValueError("spacing index must be a non-negative integer")
    return VISUAL_SPACING_SCALE_PX[min(index, len(VISUAL_SPACING_SCALE_PX) - 1)]

_DARK_PALETTE: dict[str, str] = {
    "bg":"#08090B", "surface":"#111417", "elevated":"#171B1F",
    "fg":"#FFFFFF", "secondary":"#D5D9D8", "muted":"#A4ACB0",
    "heading":"#FFFFFF", "blue":"#F4D34E", "blue_hover":"#FFE27A", "on_blue":"#080808",
    "red":"#9E5048", "red_hover":"#87443D", "on_red":"#FFFFFF",
    "border":"#343A40", "focus":"#F4D34E", "selection":"#3B3520",
    "selection_fg":"#FFFFFF", "disabled":"#8B9498", "log":"#08090B", "log_text":"#FFFFFF",
    "success":"#8EAA82", "warning":"#E6B968", "error":"#D1847B", "info":"#9CB6C7",
    "brand":"#F4D34E", "brand_hover":"#FFE27A", "on_brand":"#080808", "on_brand_hover":"#080808",
    "brand_secondary":"#2E2E2E", "on_brand_secondary":"#FFFFFF",
    "page":"#08090B", "surface_alt":"#171B1F", "text":"#FFFFFF",
    "accent":"#F4D34E", "accent_hover":"#FFE27A", "danger":"#9E5048",
    "editor":"#111417", "editor_text":"#FFFFFF", "mode":"dark",
}
_LIGHT_PALETTE: dict[str, str] = {
    "bg":"#F1F6F3","surface":"#FFFFFF","elevated":"#E6EFEB",
    "fg":"#16251F","secondary":"#344B40","muted":"#526B60",
    "heading":"#16251F","blue":"#236D4E","blue_hover":"#195A40","on_blue":"#FFFFFF",
    "red":"#A13D38","red_hover":"#85312D","on_red":"#FFFFFF",
    "border":"#C7D6CE","focus":"#286B57","selection":"#D7EFE3",
    "selection_fg":"#17352A","disabled":"#667B70","log":"#FFFFFF","log_text":"#16251F",
    "success":"#236C50","warning":"#80560C","error":"#A13D38","info":"#236A8A",
    "brand":"#236D4E","brand_hover":"#195A40","on_brand":"#FFFFFF","on_brand_hover":"#FFFFFF",
    "brand_secondary":"#E6EFEB","on_brand_secondary":"#16251F",
    "page":"#F1F6F3","surface_alt":"#E6EFEB","text":"#16251F",
    "accent":"#236D4E","accent_hover":"#195A40","danger":"#A13D38",
    "editor":"#FFFFFF","editor_text":"#16251F","mode":"light",
}

# Legacy identifiers remain accepted but resolve to the current product appearance.
PALETTES: dict[str, dict[str, str]] = {
    "light": {
        "bg": "#F5F3FA", "surface": "#FFFFFF", "elevated": "#ECE9F5",
        "fg": "#211F31", "secondary": "#4E4B63", "muted": "#66627A",
        "heading": "#211F31", "blue": "#5B43B5", "blue_hover": "#49359D",
        "on_blue": "#FFFFFF", "red": "#A91F49", "red_hover": "#8F1A3F",
        "on_red": "#FFFFFF", "border": "#D6D0E7", "focus": "#5B43B5",
        "selection": "#E6E0F7", "selection_fg": "#211F31", "disabled": "#66627A",
        "log": "#F5F3FA", "log_text": "#211F31", "mode": "light",
        "success": "#006F68", "warning": "#5B43B5", "error": "#A91F49", "info": "#4E4B63",
        "brand": "#5B43B5", "brand_hover": "#49359D", "on_brand": "#FFFFFF",
        "brand_secondary": "#526347", "on_brand_secondary": "#FFF3E2",
        "page": "#F5F3FA", "surface_alt": "#ECE9F5", "text": "#211F31",
        "accent": "#5B43B5", "accent_hover": "#49359D", "danger": "#A91F49",
        "editor": "#FFFFFF", "editor_text": "#211F31",
    },
    "dark": {
        "bg": "#10142A", "surface": "#191E39", "elevated": "#252B4B",
        "fg": "#F5F4FF", "secondary": "#D5D6EB", "muted": "#A8ADC8",
        "heading": "#F5F4FF", "blue": "#A78BFA", "blue_hover": "#C1AEFF",
        "on_blue": "#211F31", "red": "#FF8EAC", "red_hover": "#FFAAC0",
        "on_red": "#211F31", "border": "#3B4262", "focus": "#C1AEFF",
        "selection": "#353054", "selection_fg": "#F5F4FF", "disabled": "#A8ADC8",
        "log": "#10142A", "log_text": "#F5F4FF", "mode": "dark",
        "success": "#38D4B7", "warning": "#C1AEFF", "error": "#FF8EAC", "info": "#D5D6EB",
        "brand": "#A78BFA", "brand_hover": "#C1AEFF", "on_brand": "#211F31",
        "brand_secondary": "#526347", "on_brand_secondary": "#FFF3E2",
        "page": "#10142A", "surface_alt": "#252B4B", "text": "#F5F4FF",
        "accent": "#A78BFA", "accent_hover": "#C1AEFF", "danger": "#FF8EAC",
        "editor": "#191E39", "editor_text": "#F5F4FF",
    },
}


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


PALETTES.update({
    name: _make_triad_palette(*colors)
    for name, colors in NATURAL_TRIADS.items()
})



def palette_contrast_issues(palette: dict[str, str]) -> list[str]:
    """Check text-bearing pairs; status hues are reserved for icons and boundaries."""
    text_pairs = (
        ("fg", "bg"), ("fg", "surface"), ("muted", "bg"),
        ("heading", "bg"), ("on_blue", "blue"), ("on_red", "red"),
        ("selection_fg", "selection"), ("success", "bg"),
        ("warning", "bg"), ("error", "bg"), ("info", "bg"),
        ("on_brand", "brand"), ("on_brand_secondary", "brand_secondary"),
    )
    issues: list[str] = []
    for foreground, background in pairs:
        if foreground not in palette or background not in palette:
            issues.append(f"missing token: {foreground}/{background}")
        elif contrast_ratio(palette[foreground], palette[background]) < 4.5:
            issues.append(f"{foreground}/{background} below 4.5:1")
    for foreground, background in (("focus", "bg"), ("focus", "surface")):
        if foreground not in palette or background not in palette:
            issues.append(f"missing token: {foreground}/{background}")
        elif contrast_ratio(palette[foreground], palette[background]) < 3.0:
            issues.append(f"{foreground}/{background} below 3:1")
    for signal in ("warning", "error", "info"):
        if signal not in palette or "bg" not in palette:
            issues.append(f"missing signal token: {signal}/bg")
        elif contrast_ratio(palette[signal], palette["bg"]) < 3.0:
            issues.append(f"{signal}/bg below 3:1")
    return issues



def set_dpi_awareness() -> None:
    """Request Per-Monitor V2 DPI awareness before creating the Tk root."""
    if os.name != "nt":
        return
    try:
        setter = getattr(ctypes.windll.user32, "SetProcessDpiAwarenessContext", None)
        if setter is not None:
            setter(ctypes.c_void_p(-4))
        else:
            ctypes.windll.user32.SetProcessDPIAware()
    except (AttributeError, OSError):
        return


def _settings_path() -> Path:
    if os.environ.get("APPDATA"):
        return Path(os.environ["APPDATA"]) / "OPlague" / "ui-settings.json"
    root = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return root / "oplague" / "ui-settings.json"


def _system_dark() -> bool:
    if sys.platform == "win32":
        try:
            import winreg
            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize",
            ) as key:
                value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
                return int(value) == 0
        except (OSError, ImportError, ValueError):
            return False
    if sys.platform == "darwin":
        try:
            result = subprocess.run(
                ["defaults", "read", "-g", "AppleInterfaceStyle"],
                capture_output=True, text=True, timeout=1, check=False,
            )
            return result.stdout.strip().casefold() == "dark"
        except (OSError, subprocess.SubprocessError):
            return False
    gtk_theme = os.environ.get("GTK_THEME", "").casefold()
    return gtk_theme.endswith(":dark") or "-dark" in gtk_theme


def _normalize_theme(mode: str | None, *, system_dark: bool | None = None) -> str:
    requested = str(mode or "").strip().casefold()
    if requested in {"dark", "night", "dak"}:
        return "dark"
    if requested in {"light", "dawn", "sunset", "amber"}:
        return "light"
    if requested in {"system", "mora", ""}:
        is_dark = _system_dark() if system_dark is None else bool(system_dark)
        return "dark" if is_dark else "light"
    raise ValueError("Theme must be 'light' or 'dark' (MORA Light / MORA Dark)")


def load_preferred_theme() -> str:
    """Load the MORA preference, migrating legacy names and invalid values safely."""
    override = os.environ.get(THEME_ENV)
    if override:
        try:
            return _normalize_theme(override)
        except ValueError:
            pass
    try:
        payload = json.loads(_settings_path().read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        return "light"
    mode = payload.get("mode", payload.get("theme")) if isinstance(payload, dict) else None
    try:
        return _normalize_theme(mode)
    except ValueError:
        return "light"


def _save_preferred_theme(mode: str) -> None:
    """Persist a normalized MORA Light/Dark preference using atomic replacement."""
    normalized = _normalize_theme(mode)
    temporary: Path | None = None
    try:
        path = _settings_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            prefix=f".{path.name}.",
            suffix=".tmp",
            dir=path.parent,
            delete=False,
        ) as stream:
            temporary = Path(stream.name)
            json.dump({"version": 2, "mode": normalized}, stream, ensure_ascii=False, indent=2)
            stream.write(chr(10))
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        temporary = None
    except OSError:
        return
    finally:
        if temporary is not None:
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                pass


def palette_for(mode: str = "light", *, system_dark: bool | None = None) -> dict[str, str]:
    """Return a complete MORA Light or MORA Dark semantic palette."""
    resolved = _normalize_theme(mode, system_dark=system_dark)
    result = dict(PALETTES[resolved])
    issues = palette_contrast_issues(result)
    if issues:
        raise ValueError(f"MORA {resolved.title()} palette fails contrast requirements: " + "; ".join(issues))
    return result


def _walk(widget: tk.Misc) -> Iterator[tk.Misc]:
    for child in widget.winfo_children():
        yield child
        yield from _walk(child)


def apply_ui_theme(root: tk.Misc, mode: str | None = None) -> dict[str, str]:
    """Apply a complete theme atomically to ttk and classic Tk data widgets."""
    resolved_mode = _normalize_theme(mode if mode is not None else load_preferred_theme())
    colors = palette_for(resolved_mode)
    root._oplague_theme_mode = resolved_mode  # type: ignore[attr-defined]
    style = ttk.Style(root)
    try:
        installed = {family.casefold(): family for family in tkfont.families(root)}
    except tk.TclError:
        installed = {}
    try:
        default_ui_font = tkfont.nametofont("TkDefaultFont", root).cget("family")
        default_mono_font = tkfont.nametofont("TkFixedFont", root).cget("family")
    except tk.TclError:
        default_ui_font, default_mono_font = "Arial", "Courier New"
    ui_font = next(
        (installed[name.casefold()] for name in (
            "Segoe UI Variable", "Segoe UI Semibold", "Segoe UI",
            "Inter", "Noto Sans", "DejaVu Sans", "Arial",
        ) if name.casefold() in installed),
        default_ui_font,
    )
    mono_font = next(
        (installed[name.casefold()] for name in (
            "Cascadia Mono", "Consolas", "DejaVu Sans Mono", "Liberation Mono",
        ) if name.casefold() in installed),
        default_mono_font,
    )
    display_font = ui_font
    section_font = ui_font
    try:
        if "clam" in style.theme_names() and style.theme_use() != "clam":
            style.theme_use("clam")
    except tk.TclError:
        pass

    try:
        root.configure(background=colors["bg"])
        root.option_add("*Font", (ui_font, BASE_FONT_PT))
        root.option_add("*Text.background", colors["surface"])
        root.option_add("*Text.foreground", colors["fg"])
        root.option_add("*Text.insertBackground", colors["fg"])
        root.option_add("*Text.selectBackground", colors["selection"])
        root.option_add("*Text.selectForeground", colors["selection_fg"])
    except tk.TclError:
        pass

    style.configure(".", font=(ui_font, BASE_FONT_PT), background=colors["bg"], foreground=colors["fg"])
    style.configure("TFrame", background=colors["bg"])
    edge_light = "#62656A"
    edge_shadow = "#080808"
    style.configure(
        "Panel.TFrame", background=colors["surface"], borderwidth=1,
        bordercolor=colors["border"], lightcolor=edge_light,
        darkcolor=edge_shadow, relief="raised",
    )
    style.configure(
        "Card.TFrame", background=colors["elevated"], borderwidth=1,
        bordercolor=colors["border"], lightcolor=edge_light,
        darkcolor=edge_shadow, relief="raised",
    )
    style.configure(
        "Workbench.TFrame", background=colors["surface"], borderwidth=2,
        bordercolor=colors["border"], lightcolor=edge_light,
        darkcolor=edge_shadow, relief="sunken",
    )
    style.configure(
        "Inset.TFrame", background=colors["bg"], borderwidth=1,
        bordercolor=colors["border"], lightcolor=edge_shadow,
        darkcolor=edge_light, relief="sunken",
    )
    style.configure(
        "Toolbar.TFrame", background=colors["elevated"], borderwidth=1,
        bordercolor=colors["border"], lightcolor=edge_light,
        darkcolor=edge_shadow, relief="raised",
    )
    style.configure(
        "Status.TFrame", background=colors["elevated"], borderwidth=1,
        bordercolor=colors["border"], lightcolor=edge_shadow,
        darkcolor=edge_light, relief="sunken",
    )
    style.configure("TLabel", background=colors["bg"], foreground=colors["fg"])
    style.configure("Title.TLabel", background=colors["bg"], foreground=colors["heading"], font=(display_font, TITLE_FONT_PT, "bold"))
    style.configure("Section.TLabel", background=colors["bg"], foreground=colors["heading"], font=(section_font, SECTION_FONT_PT, "bold"), padding=(4, 5))
    style.configure("Muted.TLabel", background=colors["bg"], foreground=colors["muted"])
    for status_name in ("Success", "Warning", "Error", "Info"):
        token = status_name.lower()
        style.configure(
            f"Status.{status_name}.TLabel",
            background=colors["surface"], foreground=colors["fg"], padding=(6, 3),
        )
    style.configure(
        "TButton", padding=(14, 13), focuscolor=colors["focus"],
        foreground=colors["fg"], background=colors["surface"],
        bordercolor=colors["border"], lightcolor=edge_light,
        darkcolor=edge_shadow, borderwidth=1, relief="raised", focusthickness=2,
    )
    style.map(
        "TButton",
        foreground=[("disabled", colors["disabled"]), ("pressed", colors["selection_fg"]), ("active", colors["fg"])],
        background=[("disabled", colors["elevated"]), ("pressed", colors["selection"]), ("active", colors["elevated"])],
        relief=[("pressed", "sunken"), ("!pressed", "raised")],
    )
    style.configure(
        "Primary.TButton", padding=(spacing_px(4), spacing_px(3)), foreground=colors["on_brand"],
        background=colors["brand"], bordercolor=colors["brand"],
        lightcolor=colors["brand_hover"], darkcolor=colors["brand_secondary"],
        borderwidth=1, relief="raised",
    )
    style.map(
        "Primary.TButton",
        foreground=[("disabled", colors["disabled"]), ("pressed", colors["on_brand"]), ("active", colors["on_brand_hover"])],
        background=[("disabled", colors["elevated"]), ("pressed", colors["brand"]), ("active", colors["brand_hover"])],
        relief=[("pressed", "sunken"), ("!pressed", "raised")],
    )
    style.configure(
        "Danger.TButton", padding=(14, 13), foreground=colors["fg"],
        background=colors["surface"], bordercolor=colors["red"],
        lightcolor=colors["surface"], darkcolor=colors["red"],
    )
    style.map(
        "Danger.TButton",
        foreground=[("disabled", colors["disabled"]), ("!disabled", colors["fg"])],
        background=[("disabled", colors["elevated"]), ("pressed", colors["selection"]), ("active", colors["surface"])],
    )
    style.configure(
        "TEntry", fieldbackground=colors["surface"], foreground=colors["fg"],
        bordercolor=colors["border"], lightcolor=colors["border"],
        darkcolor=colors["border"], padding=(spacing_px(2), spacing_px(2)),
    )
    style.map("TEntry", fieldbackground=[("focus", colors["surface"])], bordercolor=[("focus", colors["focus"])])
    style.configure("TNotebook", background=colors["bg"], borderwidth=0, tabmargins=(0, spacing_px(1), 0, 0))
    style.configure(
        "TNotebook.Tab", padding=(16, 13), background=colors["elevated"],
        foreground=colors["secondary"], borderwidth=0,
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", colors["surface"]), ("active", colors["surface_alt"])],
        foreground=[("selected", colors["fg"]), ("active", colors["fg"])],
    )
    style.configure("TLabelframe", background=colors["surface"], bordercolor=colors["border"], lightcolor=edge_light, darkcolor=edge_shadow, borderwidth=1, relief="raised", padding=10)
    style.configure("TLabelframe.Label", background=colors["surface"], foreground=colors["heading"], font=(section_font, 55, "bold"))
    style.configure(
        "Treeview", rowheight=MINIMUM_INTERACTIVE_TARGET_PX, background=colors["surface"],
        fieldbackground=colors["surface"], foreground=colors["fg"],
        bordercolor=colors["border"], relief="sunken", borderwidth=1,
    )
    style.map(
        "Treeview",
        background=[("selected", colors["selection"])],
        foreground=[("selected", colors["selection_fg"])],
    )
    style.configure(
        "Treeview.Heading", padding=(9, 9), background=colors["elevated"],
        foreground=colors["fg"], relief="raised", borderwidth=1, font=(ui_font, 50, "bold"),
    )
    style.configure("TSeparator", background=colors["border"])
    style.configure("Horizontal.TProgressbar", background=colors["brand"], troughcolor=colors["elevated"], bordercolor=colors["border"], lightcolor=colors["brand_hover"], darkcolor=colors["brand_secondary"])

    for widget in _walk(root):
        try:
            if isinstance(widget, tk.Text):
                widget.configure(
                    background=colors["editor"], foreground=colors["editor_text"],
                    insertbackground=colors["editor_text"], selectbackground=colors["selection"],
                    selectforeground=colors["selection_fg"], highlightbackground=colors["border"],
                    highlightcolor=colors["focus"], highlightthickness=1, relief="flat", borderwidth=1,
                    font=(mono_font, MONO_FONT_PT),
                )
            elif isinstance(widget, tk.Listbox):
                widget.configure(
                    background=colors["surface"], foreground=colors["fg"],
                    selectbackground=colors["selection"], selectforeground=colors["selection_fg"],
                    highlightbackground=colors["border"], highlightcolor=colors["focus"],
                    highlightthickness=1, relief="flat", borderwidth=1,
                    font=(mono_font, MONO_FONT_PT),
                )
            elif isinstance(widget, tk.Entry):
                widget.configure(
                    background=colors["editor"], foreground=colors["editor_text"],
                    insertbackground=colors["editor_text"], selectbackground=colors["selection"],
                    selectforeground=colors["selection_fg"], highlightbackground=colors["border"],
                    highlightcolor=colors["focus"], relief="flat",
                )
            elif isinstance(widget, tk.Menu):
                widget.configure(
                    background=colors["surface"], foreground=colors["fg"],
                    activebackground=colors["selection"], activeforeground=colors["selection_fg"],
                    relief="flat", borderwidth=0,
                )
        except tk.TclError:
            continue

    root._oplague_native_backdrop = apply_native_backdrop(root)  # type: ignore[attr-defined]
    _save_preferred_theme(resolved_mode)
    return colors



def native_backdrop_policy(platform_name: str | None = None) -> str:
    """Use Windows Mica for the shell; all other hosts retain opaque surfaces."""
    import sys
    return "mica" if (platform_name or sys.platform) == "win32" else "opaque"


def apply_native_backdrop(root: tk.Misc) -> bool:
    """Request DWM Mica for the top-level window; unsupported hosts stay opaque."""
    if native_backdrop_policy() != "mica":
        return False
    try:
        root.update_idletasks()
        handle = root.winfo_id()
        dwmapi = ctypes.WinDLL("dwmapi", use_last_error=True)
        set_attribute = dwmapi.DwmSetWindowAttribute
        set_attribute.argtypes = (
            ctypes.c_void_p, ctypes.c_uint, ctypes.c_void_p, ctypes.c_uint,
        )
        set_attribute.restype = ctypes.c_long
        backdrop_type = ctypes.c_int(2)  # DWMSBT_MAINWINDOW
        result = set_attribute(
            ctypes.c_void_p(handle), 38, ctypes.byref(backdrop_type),
            ctypes.sizeof(backdrop_type),
        )
        return result == 0
    except (AttributeError, OSError, tk.TclError, TypeError, ValueError):
        return False


# Premium shell materials and task chrome. These are not semantic status colors.
MATERIAL_TOKENS: dict[str, str | int] = {
    "chassis": "#0B1118",
    "frame": "#111C26",
    "frame_edge": "#526777",
    "surface_glass": "rgba(17, 28, 38, .88)",
    "surface_opaque": "#151F29",
    "surface_raised": "#1E2D39",
    "metal_edge": "#71899A",
    "specular": "rgba(230, 241, 248, .10)",
    "target_min_px": MINIMUM_INTERACTIVE_TARGET_PX,
    "focus_ring_px": FOCUS_RING_WIDTH_PX,
    "softkey_height_px": 44,
}
