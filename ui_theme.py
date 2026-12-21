"""Single-palette DAK theme for the OPlague read-only workbench."""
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
MATERIAL_BLUR_DEFAULT_PX = 18
MOTION_FEEDBACK_MS = (80, 140)
MOTION_PANEL_MS = (160, 240)
MOTION_CONTEXT_MS = (260, 380)
ECO_VISUALS_MAX_MS = 80


def spacing_px(index: int) -> int:
    """Return one bounded spacing token by zero-based scale index."""
    if isinstance(index, bool) or not isinstance(index, int) or index < 0:
        raise ValueError("spacing index must be a non-negative integer")
    return VISUAL_SPACING_SCALE_PX[min(index, len(VISUAL_SPACING_SCALE_PX) - 1)]

PALETTES: dict[str, dict[str, str]] = {
    "dak": {
        "bg": "#0C0B09", "surface": "#181511", "elevated": "#25201A",
        "fg": "#F3EDE4", "secondary": "#D8C9B6", "muted": "#B3A18D",
        "heading": "#F3EDE4", "blue": "#E8BE76", "blue_hover": "#F1D39A",
        "on_blue": "#21180F", "red": "#E8897D", "red_hover": "#F1A197",
        "on_red": "#210F0D", "border": "#5A4937", "focus": "#E8BE76",
        "selection": "#403326", "selection_fg": "#F3EDE4", "disabled": "#8D7B69",
        "log": "#0C0B09", "log_text": "#F3EDE4", "mode": "dak",
        "success": "#8FC6A0", "warning": "#E8BE76", "error": "#E8897D", "info": "#86B9D5",
        "brand": "#E8BE76", "brand_hover": "#F1D39A", "on_brand": "#21180F",
        "brand_secondary": "#B08A55", "on_brand_secondary": "#160F08",
        "page": "#0C0B09", "surface_alt": "#25201A", "text": "#F3EDE4",
        "accent": "#E8BE76", "accent_hover": "#F1D39A", "danger": "#E8897D",
        "editor": "#181511", "editor_text": "#F3EDE4",
        "glass": "#181511", "glass_elevated": "#25201A",
        "glass_border": "#5A4937", "gold_glint": "#E8BE76",
        "gold_soft": "#403326", "progress_track": "#3C332A",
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
    """Return WCAG AA violations for semantic text on its actual base surface."""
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


def load_preferred_theme() -> str:
    """Load the last valid triad selection, with a stable natural default."""
    fallback = "triad-1-volcanic-amber"
    try:
        payload = json.loads(_settings_path().read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        return fallback
    mode = payload.get("mode") if isinstance(payload, dict) else None
    return mode if mode in NATURAL_TRIADS else fallback

def _save_preferred_theme(mode: str) -> None:
    """Persist the fixed DAK palette with same-directory atomic replacement."""
    requested = str(mode or "triad-1-volcanic-amber").casefold()
    aliases = {
        "system": "triad-1-volcanic-amber", "dark": "triad-1-volcanic-amber",
        "amber": "triad-1-volcanic-amber", "dak": "triad-1-volcanic-amber",
        "light": "triad-4-alpine-cobalt",
    }
    requested = aliases.get(requested, requested)
    if requested not in NATURAL_TRIADS:
        raise ValueError("Unknown theme. Choose one of the nine natural triads.")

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
                r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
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
    """Return a complete selected triad; legacy names map to the closest profile."""
    requested = str(mode or load_preferred_theme()).casefold()
    aliases = {
        "dak": "triad-1-volcanic-amber", "system": "triad-1-volcanic-amber",
        "dark": "triad-1-volcanic-amber", "amber": "triad-1-volcanic-amber",
        "light": "triad-4-alpine-cobalt",
    }
    requested = aliases.get(requested, requested)
    if requested not in NATURAL_TRIADS:
        raise ValueError("Unknown theme. Choose one of the nine natural triads.")

    result = dict(PALETTES[requested])
    result["mode"] = requested
    result.update({
        "page": result["bg"],
        "surface_alt": result["elevated"],
        "text": result["fg"],
        "accent": result["brand"],
        "accent_hover": result["brand_hover"],
        "danger": result["red"],
        "success": result["success"],
        "editor": result["surface"],
        "editor_text": result["fg"],
        "log_text": result["log_text"],
    })
    issues = palette_contrast_issues(result)
    if issues:
        raise ValueError("DAK palette fails UI/UX 40026: " + "; ".join(issues))
    return result

def _walk(widget: tk.Misc) -> Iterator[tk.Misc]:
    for child in widget.winfo_children():
        yield child
        yield from _walk(child)


def apply_ui_theme(root: tk.Misc, mode: str = "dak") -> dict[str, str]:
    """Apply a complete theme atomically to ttk and classic Tk data widgets."""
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
        root.option_add("*Font", (ui_font, 50))
        root.option_add("*Text.background", colors["surface"])
        root.option_add("*Text.foreground", colors["fg"])
        root.option_add("*Text.insertBackground", colors["fg"])
        root.option_add("*Text.selectBackground", colors["selection"])
        root.option_add("*Text.selectForeground", colors["selection_fg"])
    except tk.TclError:
        pass

    style.configure(".", font=(ui_font, 12), background=colors["bg"], foreground=colors["fg"])
    style.configure("TFrame", background=colors["bg"])
    style.configure("Panel.TFrame", background=colors["surface"])
    style.configure("Card.TFrame", background=colors["elevated"])
    style.configure("TLabel", background=colors["bg"], foreground=colors["fg"])
    style.configure("Title.TLabel", background=colors["bg"], foreground=colors["heading"], font=(display_font, 20, "bold"))
    style.configure("Section.TLabel", background=colors["bg"], foreground=colors["heading"], font=(section_font, 12, "bold"), padding=(4, 5))
    style.configure("Muted.TLabel", background=colors["bg"], foreground=colors["muted"])
    for status_name in ("Success", "Warning", "Error", "Info"):
        token = status_name.lower()
        style.configure(
            f"Status.{status_name}.TLabel",
            background=colors["bg"], foreground=colors[token], padding=(6, 3),
        )
    style.configure(
        "TButton", padding=(14, 13), focuscolor=colors["focus"],
        foreground=colors["fg"], background=colors["surface"],
        bordercolor=colors["border"], lightcolor=colors["surface"],
        darkcolor=colors["border"], borderwidth=1, relief="flat", focusthickness=2,
    )
    style.map(
        "TButton",
        foreground=[("disabled", colors["disabled"]), ("pressed", colors["selection_fg"]), ("active", colors["fg"])],
        background=[("disabled", colors["elevated"]), ("pressed", colors["selection"]), ("active", colors["elevated"])],
    )
    style.configure(
        "Primary.TButton", padding=(spacing_px(4), spacing_px(3)), foreground=colors["on_brand"],
        background=colors["brand"], bordercolor=colors["brand"],
        lightcolor=colors["brand"], darkcolor=colors["brand"],
    )
    style.map(
        "Primary.TButton",
        foreground=[("disabled", colors["disabled"]), ("!disabled", colors["on_brand"])],
        background=[("disabled", colors["elevated"]), ("pressed", colors["brand"]), ("active", colors["brand_hover"])],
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
        background=[("selected", colors["surface"]), ("active", colors["selection"])],
        foreground=[("selected", colors["fg"]), ("active", colors["fg"])],
    )
    style.configure("TLabelframe", background=colors["surface"], bordercolor=colors["border"])
    style.configure("TLabelframe.Label", background=colors["surface"], foreground=colors["heading"], font=(section_font, 12, "bold"))
    style.configure(
        "Treeview", rowheight=MINIMUM_INTERACTIVE_TARGET_PX, background=colors["surface"],
        fieldbackground=colors["surface"], foreground=colors["fg"],
        bordercolor=colors["border"], relief="flat",
    )
    style.map(
        "Treeview",
        background=[("selected", colors["selection"])],
        foreground=[("selected", colors["selection_fg"])],
    )
    style.configure(
        "Treeview.Heading", padding=(9, 9), background=colors["elevated"],
        foreground=colors["fg"], relief="flat", font=(ui_font, 12, "bold"),
    )
    style.configure("TSeparator", background=colors["border"])
    style.configure("Horizontal.TProgressbar", background=colors["brand"], troughcolor=colors["elevated"])

    for widget in _walk(root):
        try:
            if isinstance(widget, tk.Text):
                widget.configure(
                    background=colors["editor"], foreground=colors["editor_text"],
                    insertbackground=colors["editor_text"], selectbackground=colors["selection"],
                    selectforeground=colors["selection_fg"], highlightbackground=colors["border"],
                    highlightcolor=colors["focus"], highlightthickness=1, relief="flat", borderwidth=1,
                    font=(mono_font, 12),
                )
            elif isinstance(widget, tk.Listbox):
                widget.configure(
                    background=colors["surface"], foreground=colors["fg"],
                    selectbackground=colors["selection"], selectforeground=colors["selection_fg"],
                    highlightbackground=colors["border"], highlightcolor=colors["focus"],
                    highlightthickness=1, relief="flat", borderwidth=1,
                    font=(mono_font, 25),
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
    """Choose Windows 11 Mica when the native desktop supports it."""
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
