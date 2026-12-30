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
    # Keep the legacy "dak" key so existing settings and callers remain compatible.
    "dak": {
        "imperial_blue": "#0A2463", "strawberry_red": "#FB3640",
        "charcoal": "#605F5E", "cerulean": "#247BA0",
        "alabaster_grey": "#E2E2E2",
        "bg": "#0A2463", "surface": "#605F5E", "elevated": "#605F5E",
        "fg": "#E2E2E2", "secondary": "#E2E2E2", "muted": "#E2E2E2",
        "heading": "#E2E2E2", "blue": "#0A2463", "blue_hover": "#0A2463",
        "on_blue": "#E2E2E2", "red": "#FB3640", "red_hover": "#FB3640",
        "on_red": "#E2E2E2", "border": "#E2E2E2", "focus": "#E2E2E2",
        "selection": "#E2E2E2", "selection_fg": "#0A2463",
        "disabled": "#E2E2E2", "log": "#0A2463", "log_text": "#E2E2E2",
        "mode": "dak", "success": "#E2E2E2", "warning": "#FB3640",
        "error": "#FB3640", "info": "#247BA0",
        "brand": "#E2E2E2", "brand_hover": "#E2E2E2",
        "on_brand": "#0A2463", "brand_secondary": "#605F5E",
        "on_brand_secondary": "#E2E2E2",
        "page": "#0A2463", "surface_alt": "#605F5E", "text": "#E2E2E2",
        "accent": "#247BA0", "accent_hover": "#0A2463", "danger": "#FB3640",
        "editor": "#605F5E", "editor_text": "#E2E2E2", "glass": "#605F5E",
        "glass_elevated": "#605F5E", "glass_border": "#E2E2E2",
        "cerulean_glint": "#247BA0", "cerulean_soft": "#605F5E",
        "gold_glint": "#247BA0", "gold_soft": "#605F5E",
        "progress_track": "#605F5E",
    },
}


# Shared natural triads: dominant workspace, blended native material, focused CTA.
NATURAL_TRIADS: dict[str, tuple[str, str, str]] = {
    "triad-1-volcanic-amber": ("#0A0B0E", "#F4F5F7", "#FFB800"),
    "triad-2-fjord-copper": ("#0D1B2A", "#E0E6ED", "#FF6B35"),
    "triad-3-pine-saffron": ("#11221B", "#F7F5EE", "#F2A900"),
    "triad-4-alpine-cobalt": ("#F8FAFC", "#0F172A", "#0066FF"),
    "triad-5-dune-terracotta": ("#FAF6F0", "#231F20", "#D94E34"),
    "triad-6-eucalyptus-coral": ("#EEF4F2", "#16262E", "#FF4F5E"),
    "triad-7-ocean-bioluminescence": ("#06121E", "#E6F4F1", "#00E5A8"),
    "triad-8-fig-nectar": ("#1B1026", "#F9F6F2", "#F5B700"),
    "triad-9-basalt-moss": ("#0C0F0D", "#F2F4F3", "#A3E635"),
}


def _hex_mix(first: str, second: str, amount: float) -> str:
    left = tuple(int(first[index:index + 2], 16) for index in (1, 3, 5))
    right = tuple(int(second[index:index + 2], 16) for index in (1, 3, 5))
    return "#" + "".join(
        f"{round(a + (b - a) * amount):02X}" for a, b in zip(left, right)
    )


def _relative_luminance(value: str) -> float:
    raw = value.lstrip("#")
    if len(raw) != 6:
        raise ValueError(f"Expected #RRGGBB color, got {value!r}")
    channels = [int(raw[index:index + 2], 16) / 255 for index in (0, 2, 4)]
    linear = [
        channel / 12.92 if channel <= 0.04045
        else ((channel + 0.055) / 1.055) ** 2.4
        for channel in channels
    ]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def _contrast_ink(background: str) -> str:
    return "#000000" if contrast_ratio("#000000", background) >= contrast_ratio("#FFFFFF", background) else "#FFFFFF"


def _make_triad_palette(dominant: str, structure: str, cta: str) -> dict[str, str]:
    dark = _relative_luminance(dominant) < 0.18
    surface = _hex_mix(dominant, structure, 0.10)
    elevated = _hex_mix(dominant, structure, 0.16)
    selection = _hex_mix(dominant, cta, 0.25)
    ink = _contrast_ink(dominant)
    surface_ink = _contrast_ink(surface)
    danger = "#FF7B7B" if dark else "#A52A2A"
    hover = _hex_mix(cta, "#FFFFFF" if dark else "#000000", 0.08)
    focus = cta if contrast_ratio(cta, dominant) >= 3.0 else _hex_mix(cta, "#000000", 0.20)
    return {
        "bg": dominant, "surface": surface, "elevated": elevated,
        "fg": ink, "secondary": _hex_mix(ink, dominant, 0.12),
        "muted": _hex_mix(ink, dominant, 0.30), "heading": ink,
        "blue": cta, "blue_hover": hover, "on_blue": _contrast_ink(cta),
        "red": danger, "red_hover": _hex_mix(danger, "#FFFFFF" if dark else "#000000", 0.08),
        "on_red": _contrast_ink(danger), "border": _hex_mix(dominant, structure, 0.16),
        "focus": focus, "selection": selection, "selection_fg": _contrast_ink(selection),
        "disabled": _hex_mix(ink, dominant, 0.30),
        "success": "#6EDAA3" if dark else "#176B43",
        "warning": "#FFD166" if dark else "#835500",
        "error": danger, "info": "#79B8FF" if dark else "#1658A5",
        "brand": cta, "brand_hover": hover, "on_brand": _contrast_ink(cta),
        "brand_secondary": "#79B8FF" if dark else "#1658A5",
        "on_brand_secondary": _contrast_ink("#79B8FF" if dark else "#1658A5"),
        "page": dominant, "surface_alt": elevated, "text": ink,
        "accent": cta, "accent_hover": hover, "danger": danger,
        "editor": surface, "editor_text": surface_ink,
        "log": surface, "log_text": surface_ink,
        "glass": surface, "glass_elevated": elevated,
        "glass_border": _hex_mix(dominant, structure, 0.16),
        "gold_glint": cta, "gold_soft": selection,
        "progress_track": elevated, "progress_fill": cta,
        "dominant": dominant, "structure": structure, "cta": cta,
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



def _install_semantic_status_tokens() -> None:
    """Use Mora's teal, purple and danger roles; labels keep status meaning explicit."""
    for theme_name, palette in PALETTES.items():
        if theme_name in NATURAL_TRIADS:
            continue
        if theme_name == "dak":
            # The canonical DAK tokens are authored with their own contrast-safe hues.
            continue
        if theme_name == "mora":
            palette.update({
                "success": "#9EC39A", "warning": "#F0BE73",
                "error": "#EF8E7C", "info": "#E8C99F",
                "brand": "#D58B3D", "brand_hover": "#EAA653",
                "on_brand": "#211913", "brand_secondary": "#526347",
                "on_brand_secondary": "#FFF3E2",
            })
            continue

        dark = _relative_luminance(palette["bg"]) < 0.18
        palette.update({
            "success": "#38D4B7" if dark else "#006F68",
            "warning": "#C1AEFF" if dark else "#5B43B5",
            "error": "#FF8EAC" if dark else "#A91F49",
            "info": "#D5D6EB" if dark else "#4E4B63",
        })


def palette_contrast_issues(palette: dict[str, str]) -> list[str]:
    """Check text-bearing pairs; status hues are reserved for icons and boundaries."""
    text_pairs = (
        ("fg", "bg"), ("fg", "surface"), ("muted", "bg"),
        ("muted", "surface"), ("heading", "bg"), ("heading", "surface"),
        ("on_blue", "blue"), ("on_blue", "blue_hover"), ("on_brand", "brand"),
        ("selection_fg", "selection"),
        ("on_brand_secondary", "brand_secondary"),
    )
    issues = []
    for foreground, background in text_pairs:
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


def _normalize_theme_mode(mode: str, *, system_dark: bool | None = None) -> str:
    requested = str(mode or "").strip().casefold()
    if requested in {"dark", "dak", "night", "amber"}:
        return "dark"
    if requested in {"light", "dawn", "sunset"}:
        return "light"
    if requested == "system":
        return "dark" if (_system_dark() if system_dark is None else system_dark) else "light"
    raise ValueError("Theme must be MORA Light or MORA Dark")


def load_preferred_theme() -> str:
    """Return the fixed OPlague palette; the old persisted DAK key is retained."""
    return "dak"

def _save_preferred_theme(mode: str) -> None:
    """Persist the OPlague palette using the legacy key and atomic replacement."""
    if str(mode or "").casefold() not in {"system", "light", "dark", "amber", "dak"}:
        raise ValueError("Theme must be one of 'system', 'light', 'dark', 'amber' or 'dak'")

    canonical = _normalize_theme_mode(mode)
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
            json.dump({"version": 2, "mode": requested}, stream, ensure_ascii=False, indent=2)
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


def palette_for(mode: str = "dak", *, system_dark: bool | None = None) -> dict[str, str]:
    """Return the OPlague palette while accepting legacy theme identifiers."""
    requested = str(mode or "dak").casefold()
    if requested not in {"dak", "system", "light", "dark", "amber"}:
        raise ValueError("Theme must be one of 'dak', 'system', 'light', 'dark' or 'amber'")

    result = dict(PALETTES[requested])
    result["mode"] = requested
    result.update({
        "page": result["bg"],
        "surface_alt": result["elevated"],
        "text": result["fg"],
        "accent": result["cerulean"],
        "accent_hover": result["imperial_blue"],
        "danger": result["red"],
        "success": result["success"],
        "editor": result["surface"],
        "editor_text": result["fg"],
        "log_text": result["log_text"],
    })
    issues = palette_contrast_issues(result)
    if issues:
        raise ValueError("OPlague palette fails UI/UX contrast requirements: " + "; ".join(issues))
    return result


def _walk(widget: tk.Misc) -> Iterator[tk.Misc]:
    for child in widget.winfo_children():
        yield child
        yield from _walk(child)


def apply_ui_theme(root: tk.Misc, mode: str = "dak") -> dict[str, str]:
    """Apply the OPlague palette to ttk and classic Tk data widgets."""
    colors = palette_for(mode)
    root._oplague_theme_mode = colors["mode"]  # type: ignore[attr-defined]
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
    style.configure("Panel.TFrame", background=colors["surface"])
    style.configure("Toolbar.TFrame", background=colors["elevated"], borderwidth=1, bordercolor=colors["border"], relief="raised", padding=(10, 8))
    style.configure("Brand.TLabel", background=colors["surface"], foreground=colors["brand"], font=(ui_font, 10, "bold"), padding=(8, 5))
    style.configure("Card.TFrame", background=colors["elevated"], borderwidth=1, bordercolor=colors["border"], relief="raised", padding=(14, 12))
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
        bordercolor=colors["border"], lightcolor=colors["surface"],
        darkcolor=colors["border"], borderwidth=1, relief="raised", focusthickness=2,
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
        lightcolor=colors["brand_hover"], darkcolor=colors["border"], borderwidth=1, relief="raised",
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
    style.configure("TLabelframe", background=colors["surface"], bordercolor=colors["border"])
    style.configure("TLabelframe.Label", background=colors["surface"], foreground=colors["heading"], font=(section_font, LABEL_FRAME_FONT_PT, "bold"))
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
        foreground=colors["fg"], relief="flat", font=(ui_font, BASE_FONT_PT, "bold"),
    )
    style.configure("TSeparator", background=colors["border"])
    style.configure("Horizontal.TProgressbar", background=colors["brand"], troughcolor=colors["elevated"])
    # Finish the native control family with the same tactile states as buttons,
    # keeping inventory evidence and trust/status signals semantically untouched.
    style.configure(
        "TCombobox", fieldbackground=colors["surface"], background=colors["elevated"],
        foreground=colors["fg"], arrowcolor=colors["brand"], bordercolor=colors["border"],
        lightcolor=colors["surface"], darkcolor=colors["border"],
        padding=(10, 7), relief="sunken",
    )
    style.map(
        "TCombobox",
        fieldbackground=[("disabled", colors["elevated"]), ("readonly", colors["surface"])],
        foreground=[("disabled", colors["disabled"]), ("readonly", colors["fg"])],
        bordercolor=[("focus", colors["focus"]), ("!focus", colors["border"])],
    )
    style.configure(
        "TSpinbox", fieldbackground=colors["surface"], background=colors["elevated"],
        foreground=colors["fg"], arrowcolor=colors["brand"], bordercolor=colors["border"],
        padding=(9, 6), relief="sunken",
    )
    style.map(
        "TSpinbox",
        fieldbackground=[("disabled", colors["elevated"]), ("focus", colors["surface"])],
        foreground=[("disabled", colors["disabled"])],
        bordercolor=[("focus", colors["focus"]), ("!focus", colors["border"])],
    )
    for control in ("TCheckbutton", "TRadiobutton"):
        style.configure(
            control, background=colors["bg"], foreground=colors["fg"],
            padding=(5, 5), focuscolor=colors["focus"],
        )
        style.map(
            control,
            background=[("active", colors["selection"]), ("!active", colors["bg"])],
            foreground=[("disabled", colors["disabled"]), ("active", colors["fg"])],
        )
    style.configure(
        "TScale", background=colors["bg"], troughcolor=colors["elevated"],
        sliderlength=20, bordercolor=colors["border"],
    )
    style.configure(
        "Vertical.TScrollbar", background=colors["elevated"], troughcolor=colors["bg"],
        bordercolor=colors["border"], arrowcolor=colors["muted"], width=12,
    )
    style.configure(
        "Horizontal.TScrollbar", background=colors["elevated"], troughcolor=colors["bg"],
        bordercolor=colors["border"], arrowcolor=colors["muted"], width=12,
    )

    style.configure(
        "Hero.TFrame", background=colors["surface"], borderwidth=1,
        bordercolor=colors["border"], relief="solid", padding=(18, 14),
    )
    style.configure(
        "Inspector.TFrame", background=colors["elevated"], borderwidth=1,
        bordercolor=colors["border"], relief="sunken", padding=(12, 10),
    )
    style.configure(
        "Instrument.TFrame", background=colors["surface"], borderwidth=1,
        bordercolor=colors["border"], relief="raised", padding=(14, 12),
    )
    style.configure(
        "HeroTitle.TLabel", background=colors["surface"],
        foreground=colors["heading"], font=(display_font, 24, "bold"),
    )
    style.configure(
        "Eyebrow.TLabel", background=colors["surface"],
        foreground=colors["brand"], font=(mono_font, 9, "bold"),
    )
    style.configure(
        "Metric.TLabel", background=colors["elevated"],
        foreground=colors["brand"], font=(mono_font, 18, "bold"),
        padding=(8, 6),
    )
    style.configure(
        "Status.TLabel", background=colors["elevated"],
        foreground=colors["secondary"], font=(mono_font, 9),
        padding=(8, 5),
    )
    style.configure(
        "Quiet.TButton", padding=(12, 10), foreground=colors["secondary"],
        background=colors["surface"], bordercolor=colors["border"],
        lightcolor=colors["surface"], darkcolor=colors["border"],
    )
    style.map(
        "Quiet.TButton",
        foreground=[("disabled", colors["disabled"]), ("active", colors["fg"])],
        background=[("disabled", colors["elevated"]), ("pressed", colors["selection"]), ("active", colors["elevated"])],
    )
    style.configure(
        "Treeview.Heading", padding=(10, 9),
        background=colors["elevated"], foreground=colors["secondary"],
        font=(ui_font, 10, "bold"), relief="flat",
    )
    style.configure(
        "Vertical.TScrollbar", background=colors["elevated"],
        troughcolor=colors["bg"], bordercolor=colors["border"],
    )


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
    _save_preferred_theme(colors["mode"])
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
