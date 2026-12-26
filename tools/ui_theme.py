"""Compatibility facade loading the canonical root MORA theme by file path."""
from __future__ import annotations
import importlib.util
import sys
from pathlib import Path
import sys
import tempfile
import tkinter as tk
from tkinter import ttk

MINIMUM_INTERACTIVE_TARGET_PX = 44
VISUAL_SPACING_SCALE_PX: tuple[int, ...] = (4, 8, 12, 16, 24, 32, 48)

PALETTES: dict[str, dict[str, str]] = {
    "dark": {
        "bg":"#0C1110","surface":"#151D1B","elevated":"#202B27",
        "fg":"#F3F8F5","secondary":"#CBDAD3","muted":"#91A79C",
        "blue":"#59D99E","blue_hover":"#83E8B8","on_blue":"#081C12",
        "red":"#E1736A","red_hover":"#F09188","on_red":"#21100E",
        "border":"#3C5149","focus":"#7AE8B6","selection":"#1E3C30","selection_fg":"#F3F8F5","disabled":"#91A79C",
        "success":"#59D99E","warning":"#E7B65D","error":"#E1736A","info":"#68BCE6",
        "brand":"#59D99E","brand_hover":"#83E8B8","on_brand":"#081C12",
        "heading":"#F3F8F5","editor":"#0C1110","editor_text":"#F3F8F5","mode":"dark",
    },
    "light": {
        "bg":"#F1F6F3","surface":"#FFFFFF","elevated":"#E6EFEB",
        "fg":"#16251F","secondary":"#344B40","muted":"#526B60",
        "blue":"#236D4E","blue_hover":"#195A40","on_blue":"#FFFFFF",
        "red":"#A13D38","red_hover":"#85312D","on_red":"#FFFFFF",
        "border":"#C7D6CE","focus":"#286B57","selection":"#D7EFE3","selection_fg":"#17352A","disabled":"#667B70",
        "success":"#236D4E","warning":"#80560C","error":"#A13D38","info":"#236A8A",
        "brand":"#236D4E","brand_hover":"#195A40","on_brand":"#FFFFFF",
        "heading":"#16251F","editor":"#FFFFFF","editor_text":"#16251F","mode":"light",
    },
}


def spacing_px(index: int) -> int:
    if isinstance(index, bool) or not isinstance(index, int) or index < 0:
        raise ValueError("spacing index must be a non-negative integer")
    return VISUAL_SPACING_SCALE_PX[min(index, len(VISUAL_SPACING_SCALE_PX) - 1)]


def _normalize_theme(theme: str | None) -> str:
    value = str(theme or "").strip().casefold()
    if value in {"dark", "dak", "night", "mora", "amber"}:
        return "dark"
    if value in {"light", "dawn", "sunset"}:
        return "light"
    if value == "system":
        return "dark" if sys.platform == "win32" else "light"
    raise ValueError("Theme must be MORA Light or MORA Dark")


def palette_for(theme: str) -> dict[str, str]:
    canonical = _normalize_theme(theme)
    result = dict(PALETTES[canonical])
    result["mode"] = canonical
    return result


def palette_contrast_issues(palette: dict[str, str]) -> list[str]:
    pairs = (
        ("fg", "bg", 4.5), ("secondary", "bg", 4.5), ("muted", "bg", 4.5),
        ("on_brand", "brand", 4.5), ("on_red", "red", 4.5),
        ("selection_fg", "selection", 4.5), ("focus", "bg", 3.0),
        ("success", "bg", 3.0), ("warning", "bg", 3.0),
        ("error", "bg", 3.0), ("info", "bg", 3.0),
    )
    issues: list[str] = []
    for foreground, background, threshold in pairs:
        try:
            ratio = contrast_ratio(palette[foreground], palette[background])
        except (KeyError, ValueError):
            issues.append(f"missing/invalid {foreground} or {background}")
            continue
        if ratio < threshold:
            issues.append(f"{foreground}/{background} {ratio:.2f}:1 < {threshold:.1f}:1")
    return issues


def native_backdrop_policy(platform_name: str | None = None) -> str:
    return "mica" if (platform_name or sys.platform) == "win32" else "opaque"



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


def set_dpi_awareness() -> None:
    """Request per-monitor DPI awareness on Windows before creating Tk."""
    if os.name != "nt":
        return
    try:
        user32 = ctypes.windll.user32
        setter = getattr(user32, "SetProcessDpiAwarenessContext", None)
        if setter is not None:
            setter(ctypes.c_void_p(-4))  # PER_MONITOR_AWARE_V2
        else:
            user32.SetProcessDPIAware()
    except (AttributeError, OSError):
        return


def _settings_path(app_key: str) -> Path:
    base = os.environ.get("APPDATA")
    if base:
        return Path(base) / app_key / "ui-settings.json"
    config_home = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return config_home / app_key / "ui-settings.json"


def load_preferred_theme() -> str:
    """Resolve the MORA startup hand-off before a saved per-app preference."""
    for variable in ("MORA_THEME_MODE", "OPLAGUE_UI_THEME"):
        value = os.environ.get(variable, "").strip().casefold()
        if value in {"light", "dark"}:
            return value
    return _load_theme("oplague")


def _load_theme(app_key: str) -> str:
    for variable in ("MORA_THEME_MODE", "OPLAGUE_UI_THEME"):
        value = os.environ.get(variable, "").strip().casefold()
        if value in {"light", "dark"}:
            return value
    try:
        payload = json.loads(_settings_path(app_key).read_text(encoding="utf-8"))
        theme = payload.get("theme", payload.get("mode")) if isinstance(payload, dict) else None
        return _normalize_theme(theme or "dark")
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        return "dark"


def _save_theme(app_key: str, theme: str) -> None:
    canonical = _normalize_theme(theme)
    path = _settings_path(app_key)
    temporary: Path | None = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", prefix=f".{path.name}.",
            suffix=".tmp", dir=path.parent, delete=False,
        ) as stream:
            temporary = Path(stream.name)
            json.dump({"version": 2, "theme": canonical, "mode": canonical}, stream, indent=2)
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


def _save_preferred_theme(theme: str) -> None:
    _save_theme("oplague", theme)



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
    selected = _normalize_theme(
        theme if theme is not None else (getattr(root, "_anatidae_theme", None) or _load_theme(app_key))
    )
    palette = palette_for(selected)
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
        font=("Segoe UI Semibold", 24), padding=(0, 2),
    )
    style.configure(
        "Section.TLabel", background=palette["bg"], foreground=palette["blue"],
        font=("Segoe UI Semibold", 16), padding=(4, 5),
    )
    style.configure("Muted.TLabel", background=palette["bg"], foreground=palette["muted"])
    style.configure(
        "TButton", background=palette["surface"], foreground=palette["blue"],
        bordercolor=palette["border"], lightcolor=palette["surface"],
        darkcolor=palette["border"], borderwidth=1, relief="flat",
        focusthickness=2, focuscolor=palette["focus"], padding=(14, 15),
    )
    style.map(
        "TButton",
        background=[("disabled", palette["elevated"]), ("pressed", palette["selection"]), ("active", palette["elevated"])],
        foreground=[("disabled", palette["disabled"]), ("pressed", palette["selection_fg"]), ("active", palette["blue"])],
    )
    style.configure(
        "Primary.TButton", background=palette["blue"], foreground=palette["on_blue"],
        bordercolor=palette["blue"], lightcolor=palette["blue"],
        darkcolor=palette["blue"], padding=(14, 15),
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
        darkcolor=palette["border"], padding=(10, 10),
    )
    style.map("TEntry", fieldbackground=[("focus", palette["surface"])], bordercolor=[("focus", palette["focus"])])
    style.configure("TNotebook", background=palette["bg"], borderwidth=0, tabmargins=(0, 3, 0, 0))
    style.configure(
        "TNotebook.Tab", background=palette["elevated"], foreground=palette["secondary"],
        padding=(14, 14), borderwidth=0,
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
        font=("Segoe UI Semibold", 11), padding=(9, 9), borderwidth=0,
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
def toggle_theme(root, app_key: str = "oplague") -> str:
    del app_key
    current = getattr(root, "_oplague_theme_mode", load_preferred_theme())
    selected = "dark" if current == "light" else "light"
    apply_ui_theme(root, selected)
    return selected
__all__ = ["PALETTES", "THEME_ENV", "apply_native_backdrop", "apply_theme", "apply_ui_theme", "contrast_ratio", "load_preferred_theme", "native_backdrop_policy", "palette_contrast_issues", "palette_for", "set_dpi_awareness", "spacing_px", "toggle_theme"]
