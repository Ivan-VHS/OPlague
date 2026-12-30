#!/usr/bin/env python3
"""Validate UI source colors against the Duck Sovereign / Technical Atlas canon."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ALLOWED = {
    "#003366",
    "#004E98",
    "#006F68",
    "#061A30",
    "#070707",
    "#071A2D",
    "#0F2A45",
    "#10142A",
    "#122C45",
    "#151515",
    "#173A5E",
    "#191E39",
    "#1A5FDB",
    "#211F31",
    "#242424",
    "#244F82",
    "#252B4B",
    "#2B0610",
    "#2EAD68",
    "#314B66",
    "#31516F",
    "#353054",
    "#38D4B7",
    "#3A3100",
    "#3A3A3A",
    "#3B4262",
    "#49359D",
    "#4D6177",
    "#4E4B63",
    "#526347",
    "#5B43B5",
    "#66627A",
    "#6CA8FF",
    "#70A5FF",
    "#71849A",
    "#8096AC",
    "#8AB6FF",
    "#8F1A3F",
    "#9C1026",
    "#A6A6A6",
    "#A78BFA",
    "#A8ADC8",
    "#A91F49",
    "#B3C4D6",
    "#B5122D",
    "#C1AEFF",
    "#C43A45",
    "#CAD8E8",
    "#D0DCE8",
    "#D5D6EB",
    "#D64C57",
    "#D6D0E7",
    "#D9E8FF",
    "#E5E5E5",
    "#E6E0F7",
    "#E8EDF2",
    "#EAF1FA",
    "#ECE9F5",
    "#F4F8FD",
    "#F5F3FA",
    "#F5F4FF",
    "#FF6B72",
    "#FF7B86",
    "#FF8EAC",
    "#FF9AA2",
    "#FFAAC0",
    "#FFD400",
    "#FFD700",
    "#FFE45C",
    "#FFF3E2",
    "#FFFFFF",
}
HEX = re.compile(r"#[0-9A-Fa-f]{6}\b")
RGB = re.compile(r"\bRGB\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*\)", re.IGNORECASE)

AA_TEXT_PAIRS = (
    ("#FFFFFF", "#070707"),
    ("#F5F5F5", "#151515"),
    ("#A6A6A6", "#070707"),
    ("#070707", "#FFD400"),
    ("#070707", "#FFE45C"),
    ("#FFFFFF", "#3A3100"),
    ("#122C45", "#F4F8FD"),
    ("#314B66", "#F4F8FD"),
    ("#004E98", "#FFFFFF"),
    ("#E8EDF2", "#071A2D"),
    ("#D0DCE8", "#0F2A45"),
    ("#B3C4D6", "#071A2D"),
    ("#70A5FF", "#071A2D"),
    ("#211F31", "#F5F3FA"),
    ("#4E4B63", "#F5F3FA"),
    ("#FFFFFF", "#5B43B5"),
    ("#FFFFFF", "#A91F49"),
    ("#F5F4FF", "#10142A"),
    ("#D5D6EB", "#10142A"),
    ("#A8ADC8", "#10142A"),
    ("#10142A", "#C1AEFF"),
    ("#211F31", "#FF8EAC"),
    ("#10142A", "#38D4B7"),
)


def rgb_hex(red: str, green: str, blue: str) -> str:
    values = tuple(int(item) for item in (red, green, blue))
    if any(item < 0 or item > 255 for item in values):
        raise ValueError(f"RGB component outside 0..255: {values}")
    return "#" + "".join(f"{item:02X}" for item in values)


def luminance(color: str) -> float:
    channels = [int(color[index:index + 2], 16) / 255 for index in (1, 3, 5)]
    linear = [
        channel / 12.92 if channel <= 0.04045
        else ((channel + 0.055) / 1.055) ** 2.4
        for channel in channels
    ]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast_ratio(foreground: str, background: str) -> float:
    first, second = sorted((luminance(foreground), luminance(background)), reverse=True)
    return (first + 0.05) / (second + 0.05)


def inspect(path: Path) -> list[str]:
    source = path.read_text(encoding="utf-8")
    found = [value.upper() for value in HEX.findall(source)]
    for match in RGB.finditer(source):
        found.append(rgb_hex(*match.groups()))
    if not found:
        raise ValueError(f"{path}: no explicit UI color declarations found")
    invalid = sorted(set(found) - ALLOWED)
    if invalid:
        raise ValueError(f"{path}: non-canonical UI colors: {', '.join(invalid)}")
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path, help="UI theme source files to inspect")
    args = parser.parse_args()

    try:
        for path in args.files:
            colors = inspect(path)
            print(f"OK {path}: {len(colors)} canonical color declarations")
        for foreground, background in AA_TEXT_PAIRS:
            ratio = contrast_ratio(foreground, background)
            if ratio < 4.5:
                raise ValueError(
                    f"required AA text pair failed: {foreground} on {background} = {ratio:.2f}:1"
                )
        print("OK MORA Light/Dark ordinary-text pairs satisfy WCAG AA (4.5:1)")
    except (OSError, UnicodeError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
