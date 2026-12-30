#!/usr/bin/env python3
"""Validate UI source colors against the Duck Sovereign / Technical Atlas canon."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ALLOWED = {
    "#070707",
    "#111315",
    "#1A1C20",
    "#332A00",
    "#292B2F",
    "#34373D",
    "#151515",
    "#242424",
    "#3A3A3A",
    "#3A3100",
    "#A6A6A6",
    "#E5E5E5",
    "#FFFFFF",
    "#FFD400",
    "#FFD700",
    "#FFE45C",
    "#2EAD68",
    "#C43A45",
    "#D64C57",
    "#FF6B72",
    "#6CA8FF",
    # Technical Atlas engineering palette (light/dark semantic tokens).
    "#081B29", "#08202C", "#102B3D", "#122D3C", "#17384B",
    "#1D1A11", "#241012", "#254A5E", "#286783", "#1F536A",
    "#3F6172", "#365666", "#526F7D", "#7EB9D1", "#8AC9A8",
    "#8CBEDC", "#875B24", "#8F3A3A", "#A23737", "#92A3AE",
    "#9ACBE0", "#A1B6C1", "#BFCDD3", "#C6D5DE", "#D8E7ED",
    "#EDF4F7", "#F0C27B", "#F3F8FA", "#FF938E", "#FF9A90",
    "#FFC0B6", "#F1F5F7", "#E4EDF1",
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
    # Technical Atlas semantic text pairs (all >= 7:1 / WCAG AAA).
    ("#EDF4F7", "#081B29"),
    ("#EDF4F7", "#102B3D"),
    ("#A1B6C1", "#081B29"),
    ("#C6D5DE", "#102B3D"),
    ("#F3F8FA", "#081B29"),
    ("#08202C", "#7EB9D1"),
    ("#FFFFFF", "#254A5E"),
    ("#FF938E", "#081B29"),
    ("#F0C27B", "#081B29"),
    ("#8AC9A8", "#081B29"),
    ("#8CBEDC", "#081B29"),
    ("#1D1A11", "#F0C27B"),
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
