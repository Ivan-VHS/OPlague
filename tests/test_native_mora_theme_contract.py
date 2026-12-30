from __future__ import annotations

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SLINT = (ROOT / "apps" / "desktop" / "ui" / "app.slint").read_text(encoding="utf-8")
MAIN = (ROOT / "apps" / "desktop" / "src" / "main.rs").read_text(encoding="utf-8")
THEME = (ROOT / "apps" / "desktop" / "src" / "theme_mode.rs").read_text(encoding="utf-8")
CARGO = (ROOT / "apps" / "desktop" / "Cargo.toml").read_text(encoding="utf-8")


def test_native_slint_exposes_exactly_two_mora_appearance_modes() -> None:
    assert 'label: root.dark-mode ? "MORA Dark" : "MORA Light";' in SLINT
    assert "in-out property <bool> dark-mode: true;" in SLINT
    assert "callback theme-mode-changed(dark: bool);" in SLINT
    assert "root.theme-mode-changed(root.dark-mode);" in SLINT


def test_native_main_uses_the_persisted_theme_adapter() -> None:
    assert "mod theme_mode;" in MAIN
    assert "theme_mode::load()" in MAIN
    assert "window.set_dark_mode(initial_theme.is_dark())" in MAIN
    assert "theme_mode::save(mode)" in MAIN
    assert "MORA_THEME_MODE" in THEME
    assert "OPLAGUE_UI_THEME" in THEME
    assert "ui-settings.json" in THEME


def test_native_controls_receive_theme_mode_from_the_main_window() -> None:
    for component in ("NavButton", "MetricCard", "PrimaryAction"):
        assert f"component {component} inherits" in SLINT
    assert SLINT.count("component MetricCard inherits Rectangle") == 1
    for component in ("NavButton", "MetricCard", "PrimaryAction"):
        assert re.search(
            rf"component {component} inherits [^{{]+\{{[\s\S]*?in property <bool> dark-mode: true;",
            SLINT,
        )
    assert "dark-mode: root.dark-mode;" in SLINT


def test_native_theme_serialization_uses_existing_json_dependency() -> None:
    assert 'serde_json = "1.0"' in CARGO
    assert 'serde_json::json!({ "version": 1, "mode": mode.as_str() })' in THEME
    assert "fs::rename(&temporary, &path)" in THEME


def test_duplicate_mainwindow_state_declarations_are_not_reintroduced() -> None:
    main_window = SLINT.split("export component MainWindow inherits Window {", 1)[1]
    for property_name in ("previous-page", "devices-summary", "scan-busy"):
        declarations = re.findall(
            rf"in-out property <[^>]+> {re.escape(property_name)}:",
            main_window,
        )
        assert len(declarations) == 1, (property_name, declarations)
