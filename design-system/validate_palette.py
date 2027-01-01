#!/usr/bin/env python3
"""Validate the checked-in UTKA UI 2027 palette and semantic contrast contract."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

EXPECTED_GROUP_COUNTS = {
    "anchor-dark": 5,
    "yellow": 6,
    "light": 6,
    "technical": 5,
}
COMPOSITION = {
    "darkSurfaces": "55-65%",
    "neutralRaisedSurfaces": "27-37%",
    "signalYellowAccents": "3-8%",
}
CONTRAST_PAIRS = (
    ("text", "page"),
    ("text", "surface"),
    ("textSecondary", "surface"),
    ("textMuted", "page"),
    ("warningText", "warning"),
    ("warningText", "accent"),
)


def valid_color(value: object) -> bool:
    return isinstance(value, str) and re.fullmatch(r"#[0-9A-Fa-f]{6}", value) is not None


def luminance(value: str) -> float:
    if not valid_color(value):
        raise ValueError(f"invalid color token: {value!r}")
    channels = [int(value[index:index + 2], 16) / 255.0 for index in (1, 3, 5)]
    linear = [
        channel / 12.92 if channel <= 0.04045
        else ((channel + 0.055) / 1.055) ** 2.4
        for channel in channels
    ]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast_ratio(foreground: str, background: str) -> float:
    first, second = sorted((luminance(foreground), luminance(background)), reverse=True)
    return (first + 0.05) / (second + 0.05)


def main() -> int:
    source = Path(__file__).with_name("ivhs-color-system-v1.json")
    try:
        data = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        print(f"IVHS_COLOR_SYSTEM: FAIL: {error}", file=sys.stderr)
        return 1

    failures: list[str] = []
    if data.get("schema_version") != "1.1.0":
        failures.append("schema_version must be 1.1.0")
    if data.get("system") != "UTKA UI 2027 — Noir / Chalk / Signal Yellow":
        failures.append("system identity does not match the canonical UTKA UI 2027 palette")

    palette = data.get("palette")
    roles: dict[str, str] = {}
    if not isinstance(palette, list) or len(palette) != 22:
        failures.append("palette must contain exactly 22 entries")
    else:
        names: set[str] = set()
        groups: dict[str, int] = {}
        for index, entry in enumerate(palette, start=1):
            if not isinstance(entry, dict):
                failures.append(f"palette entry {index} must be an object")
                continue
            name, group, color, role = (
                entry.get("name"), entry.get("group"), entry.get("hex"), entry.get("role")
            )
            if entry.get("number") != index:
                failures.append(f"palette entry {index} has an invalid sequence number")
            if not isinstance(name, str) or not name.strip() or name in names:
                failures.append(f"palette entry {index} has a missing or duplicate name")
            else:
                names.add(name)
            if not valid_color(color):
                failures.append(f"palette entry {index} has an invalid hex color: {color!r}")
            if not isinstance(group, str) or group not in EXPECTED_GROUP_COUNTS:
                failures.append(f"palette entry {index} has an unknown group: {group!r}")
            else:
                groups[group] = groups.get(group, 0) + 1
            if isinstance(role, str) and role:
                if role in roles and roles[role] != color:
                    failures.append(f"palette role {role!r} maps to conflicting colors")
                roles[role] = color
        if groups != EXPECTED_GROUP_COUNTS:
            failures.append(f"palette group counts must be {EXPECTED_GROUP_COUNTS!r}, got {groups!r}")

    semantic = data.get("semantic")
    if not isinstance(semantic, dict):
        failures.append("semantic must be an object")
        semantic = {}
    for mode in ("dark", "light"):
        theme = semantic.get(mode)
        if not isinstance(theme, dict):
            failures.append(f"semantic.{mode} must be an object")
            continue
        for token, value in theme.items():
            if not valid_color(value):
                failures.append(f"{mode}.{token} is not a valid #RRGGBB token")
        for foreground, background in CONTRAST_PAIRS:
            try:
                ratio = contrast_ratio(theme[foreground], theme[background])
            except (KeyError, TypeError, ValueError) as error:
                failures.append(f"{mode} {foreground}/{background}: {error}")
                continue
            if ratio < 4.5:
                failures.append(
                    f"{mode} {foreground}/{background}: {ratio:.2f}:1 < 4.5:1"
                )

    dark = semantic.get("dark", {})
    if isinstance(dark, dict) and roles.get("warning-accent") != dark.get("warning"):
        failures.append("dark.warning must resolve to the palette's warning-accent role")

    composition = data.get("usage", {}).get("composition", {})
    if composition != COMPOSITION:
        failures.append(f"composition contract mismatch: {composition!r}")

    if failures:
        for failure in failures:
            print(f"IVHS_COLOR_SYSTEM: FAIL: {failure}", file=sys.stderr)
        return 1

    print("IVHS_COLOR_SYSTEM: PASS (22 UTKA tokens, semantic roles and WCAG AA contrast pairs)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
